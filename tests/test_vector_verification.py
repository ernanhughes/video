import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from video_harness.arena import ArenaError, ArenaStore, CandidateRecord, AssessmentRecord
from video_harness.vector import sha256_text
from video_harness.vector_verification import (
    VisualQuestion, VisualAnswer, compare_questions, image_metrics,
    question_report, record_verification, verify_vector,
)

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32"><rect width="32" height="32" fill="#ffffff"/></svg>'


def png(color):
    data = io.BytesIO()
    Image.new("RGBA", (32, 32), color).save(data, format="PNG")
    return data.getvalue()


class VectorVerificationTests(unittest.TestCase):
    def test_pixel_metrics(self):
        white = png("white")
        perfect = image_metrics(white, png((0, 0, 0, 0)), size=32)
        self.assertTrue(perfect["perfect_match"])
        self.assertIsNone(perfect["psnr_db"])
        bad = image_metrics(white, png("black"), size=32)
        self.assertEqual(bad["mae_0_255"], 255)
        self.assertEqual(bad["psnr_db"], 0)

    def test_protected_regression_and_unknown(self):
        questions = [VisualQuestion(id="logo", dimension="attribute", question="Logo intact?", protected=True),
                     VisualQuestion(id="desk", dimension="layout", question="Desk centered?")]
        before = question_report(questions, [
            VisualAnswer(question_id="logo", verdict="PASS", evidence="frame 0"),
            VisualAnswer(question_id="desk", verdict="FAIL", evidence="frame 0")], evaluator="reviewer")
        after = question_report(questions, [
            VisualAnswer(question_id="desk", verdict="PASS", evidence="frame 0")], evaluator="reviewer")
        result = compare_questions(before, after)
        self.assertEqual(result["improvements"], ["desk"])
        self.assertEqual(result["protected_regressions"], ["logo"])
        self.assertFalse(result["protected_checks_pass"])
        self.assertEqual(after["by_dimension"]["attribute"]["UNKNOWN"], 1)
        with self.assertRaises(ValueError):
            compare_questions(before, question_report(questions, [], evaluator="other"))
        with self.assertRaises(ValueError):
            question_report(questions, [VisualAnswer(question_id="other", verdict="PASS", evidence="x")], evaluator="r")

    def test_invalid_is_never_rendered(self):
        with tempfile.TemporaryDirectory() as d:
            src, ref = Path(d)/"candidate.svg", Path(d)/"ref.png"
            src.write_text('<svg xmlns="http://www.w3.org/2000/svg"><script/></svg>')
            ref.write_bytes(png("white"))
            with patch("video_harness.vector_verification.render_svg") as render:
                result = verify_vector(src, ref)
                render.assert_not_called()
            self.assertFalse(result["technical_valid"])
            self.assertIsNone(result["metrics"])

    def test_store_preserves_assessment_and_rejects_stale_candidate(self):
        with tempfile.TemporaryDirectory() as d:
            src, ref = Path(d)/"candidate.svg", Path(d)/"ref.png"
            src.write_text(SVG)
            ref.write_bytes(png("white"))
            def fake_renderer(source, output, **kwargs):
                output.write_bytes(png("white"))
                return output
            with patch("video_harness.vector_verification.render_svg", side_effect=fake_renderer):
                report = verify_vector(src, ref)
            self.assertTrue(report["technical_valid"])
            self.assertTrue(report["metrics"]["perfect_match"])
            store = ArenaStore(Path(d)/"arena")
            candidate_set = store.create("case", {})
            candidate_set.candidates.append(CandidateRecord(
                id="c", representation="vector", artifact_path=str(src),
                artifact_digest=sha256_text(SVG), technical_valid=True))
            candidate_set.assessments["c"] = AssessmentRecord(candidate_id="c", pass_rate=.5)
            store.update(candidate_set, candidate_set.revision)
            record_verification(store, "case", "c", report)
            loaded = store.load("case")
            self.assertEqual(loaded.assessments["c"].pass_rate, .5)
            self.assertIsNone(loaded.production_admission)
            self.assertEqual(loaded.assessments["c"].observation["vector_verification"], [report])
            record_verification(store, "case", "c", report)
            self.assertEqual(store.load("case").revision, loaded.revision)
            src.write_text(SVG + " ")
            with self.assertRaises(ArenaError):
                record_verification(store, "case", "c", report)


if __name__ == "__main__":
    unittest.main()
