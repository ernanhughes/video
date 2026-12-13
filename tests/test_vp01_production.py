"""VP-01 independent production evidence and transfer tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.vector_actor import ActorRig, validate_rig
from video_runtime.media_probe import probe_media
from video_runtime.models import VideoProject

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "vp-01"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_source_is_pinned_and_digest_preserved() -> None:
    source = _json("source/source.json")
    assert source["book"] == "Techno Prophet"
    assert source["chapter"] == "08-the-lecture"
    assert source["commit"] == "517673a56fb956bf7c1ae5b29aee999c30c026dd"
    assert _sha(PROD / "source/techno-prophet-ch08-corridor.md") == \
        source["corridor_sha256"]
    assert len(source["selected_lines"]) == 15


def test_narrative_dialogue_is_verbatim_and_ordered() -> None:
    source = _json("source/source.json")
    narrative = _json("narrative.json")
    lines = [beat["dialogue"] for beat in narrative["scenes"][0]["beats"]
             if beat["kind"] == "dialogue"]
    assert len(lines) == 15
    for expected, actual in zip(source["selected_lines"], lines):
        assert actual["speaker"] == expected["speaker"]
        assert actual["text"] == expected["text"]
    assert [line["id"] for line in _json("timeline.json")["dialogue"]] == \
        [f"d{index:02d}" for index in range(1, 16)]


def test_actor_rigs_validate_and_are_distinct() -> None:
    assets = _json("assets/assets.json")
    assert len(assets["actors"]) == 2
    hashes = set()
    for actor in assets["actors"]:
        rig = ActorRig.model_validate_json(
            (PROD / actor["rig"]).read_text(encoding="utf-8"))
        svg = (PROD / actor["svg"]).read_text(encoding="utf-8")
        assert validate_rig(svg, rig) == []
        hashes.add(actor["sha256"])
    assert len(hashes) == 2
    assert {actor["id"] for actor in assets["actors"]} == {"julia", "volker"}


def test_environment_is_new_and_native_stage() -> None:
    assets = _json("assets/assets.json")
    assert assets["environment"]["resolution"] == [2560, 1440]
    assert assets["environment"]["ground_y"] == 1124.0
    assert _sha(PROD / "assets/corridor.svg") == \
        assets["environment"]["sha256"]
    assert (PROD / "assets/corridor.png").exists()


def test_director_proposal_is_executable_and_grounded() -> None:
    result = _json("director/result.json")
    assert result["status"] == "ACCEPTED"
    assert result["raw_valid_json"] is True
    assert result["shot_count"] == 11
    assert result["proposed_total_s"] == 82.0
    allowed = {"walk", "stop", "turn", "look", "reaction", "none"}
    assert all(shot["action"] in allowed for shot in result["proposal"]["shots"])
    resolved = _json("director/resolved.json")
    assert resolved["proposed_shots"] == 11
    assert all(row["validation"] == "supported"
               for row in resolved["resolved"])


def test_films_are_actual_complete_media() -> None:
    initial = probe_media(PROD / "film-initial.mp4")
    corrected = probe_media(PROD / "film-corrected.mp4")
    for info in (initial, corrected):
        assert info.has_video and info.has_audio
        assert info.width == 1280 and info.height == 720
        assert abs((info.duration or 0) - 82.0) < 0.1
    assert _sha(PROD / "film-initial.mp4") == _json(
        "film-initial.json")["sha256"]
    assert _sha(PROD / "film-corrected.mp4") == _json(
        "film-corrected.json")["sha256"]


def test_findings_and_corrections_are_retained() -> None:
    findings = _json("diagnostics/findings.json")["findings"]
    assert [item["id"] for item in findings] == ["F-01", "F-02", "F-03"]
    assert all(item["lifecycle"] == "corrected" for item in findings)
    for item in findings:
        for evidence in item["evidence"]:
            assert (PROD / evidence).exists()
    corrections = _json("diagnostics/corrections.json")
    assert corrections["selected"] == ["F-01", "F-02", "F-03"]


def test_protected_information_checks_pass() -> None:
    protected = _json("protected-checks.json")
    assert protected["source_digest_preserved"] is True
    assert protected["dialogue_text_and_speaker_preserved"] is True
    assert protected["narrative_order_preserved"] is True
    assert protected["runtime_in_range"] is True
    assert protected["speaker_mouth_all_correct"] is True
    assert protected["generative_model_used"] is False
    assert protected["jeveration_used"] is False


def test_diagnostic_transfer_has_clean_controls_and_unsupported_case() -> None:
    benchmark = _json("diagnostics/benchmark.json")
    assert benchmark["frozen_before_evaluation"] is True
    assert len(benchmark["fixtures"]) == 10
    splits = {fixture["split"] for fixture in benchmark["fixtures"]}
    assert {"clean", "defect", "ambiguous", "unsupported"} <= splits
    parsed = _json("diagnostics/transfer/result-parsed.json")
    assert parsed["defect_accuracy"] == "10/10"
    assert parsed["strict_component_accuracy"] == "10/10"
    assert parsed["actionable_defect_cases"] == "6/6"
    assert parsed["proposed_unsupported_terms_total"] == 0
    assert parsed["v10_unsupported_correction_rejected"] is True
    assert parsed["raw_valid_json"] is True


def test_candidates_are_not_overwritten() -> None:
    assert (PROD / "film-initial.mp4").exists()
    assert (PROD / "candidates/corrected-pass1/film.mp4").exists()
    assert _sha(PROD / "candidates/corrected-pass1/film.mp4") == \
        _json("candidates/corrected-pass1/film.json")["sha256"]
    assert _sha(PROD / "film-corrected.mp4") == _json(
        "film-corrected.json")["sha256"]


def test_unseen_narrative_compiles_without_awakening_conditionals() -> None:
    project = VideoProject.model_validate_json(
        (PROD / "compiled/project.json").read_text(encoding="utf-8"))
    assert len(project.scenes) == 17
    assert abs(project.duration - 82.0) < 0.1
    text = (PROD / "compiled/project.json").read_text(encoding="utf-8").lower()
    for forbidden in ("maya", "theo", "awakening", "terminal"):
        assert forbidden not in text


def test_awakening_regression_is_unchanged() -> None:
    corrected = REPO / "productions/awakening-hybrid-v2/film-corrected.mp4"
    assert _sha(corrected) == \
        "424654a470f5bc9a993f3299f685a3921dff55dcd1e97a2b2a5c3ecca3b0285b"
    assert _json("protected-checks.json")["awakening_regression_sha256"] == \
        _sha(corrected)


def test_reports_and_blind_package_exist() -> None:
    reports = _json("reports/reports.json")
    assert (PROD / reports["html"]["path"]).exists()
    assert (PROD / reports["blind"]["path"]).exists()
    assert reports["blind"]["status"] == "NOT_EVALUATED"
    assert reports["human_preference"] == "NOT_EVALUATED"
    assert reports["artistic_quality"] == "NOT_QUALIFIED"


def test_clean_rebuild_reproduces_selected_film() -> None:
    report = _json("clean-rebuild.json")
    assert report["status"] == "PASS"
    assert report["same_sha256"] is True
    assert report["same_bytes"] is True
    assert report["same_duration"] is True
    assert report["shots_identical"] is True
    assert report["shot_count_corrected"] == 11
    assert report["shot_count_rebuild"] == 11
    assert _sha(PROD / "film-rebuild.mp4") == \
        _json("film-corrected.json")["sha256"]


def test_transfer_ledger_reports_zero_new_general_capabilities() -> None:
    ledger = _json("reports/transfer-ledger.json")
    assert ledger["new_general_capabilities"] == 0
    assert ledger["scene_specific_implementations"] == 2
    assert ledger["counts"] == {"supported": 13, "requires_adaptation": 2,
                                "unsupported": 5}
