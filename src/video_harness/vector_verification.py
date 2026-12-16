"""Experimental render-verification evidence for the existing Vector Arena.

Inspired by arXiv:2612.24780 and arXiv:2612.11844. This is NOT a
reproduction of Unlimited SVG Bench or a production admission mechanism.
"""
from __future__ import annotations

import hashlib
import io
import json
import math
import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from video_harness.arena import ArenaError, ArenaStore
from video_harness.vector import render_svg, sha256_text, validate_svg_text

Dimension = Literal["attribute", "action", "layout", "scene", "relation"]
Verdict = Literal["PASS", "FAIL", "UNKNOWN"]
SCHEMA = "vector-verification/0.1"


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class VisualQuestion(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str = Field(min_length=1)
    dimension: Dimension
    question: str = Field(min_length=1)
    protected: bool = False


class VisualAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    question_id: str = Field(min_length=1)
    verdict: Verdict
    evidence: str = Field(min_length=1)


def question_report(questions: list[VisualQuestion],
                    answers: list[VisualAnswer], *, evaluator: str) -> dict:
    """Summarize externally observed answers; missing answers stay UNKNOWN."""
    if not questions or not evaluator.strip():
        raise ValueError("nonempty frozen questions and evaluator required")
    ids = {q.id for q in questions}
    by_id = {a.question_id: a for a in answers}
    if len(ids) != len(questions) or len(by_id) != len(answers):
        raise ValueError("duplicate question or answer")
    if set(by_id) - ids:
        raise ValueError("answer outside frozen question set")
    manifest = [q.model_dump(mode="json") for q in sorted(questions, key=lambda q: q.id)]
    rows = []
    for q in manifest:
        a = by_id.get(q["id"])
        rows.append({**q, "verdict": a.verdict if a else "UNKNOWN",
                     "evidence": a.evidence if a else "not evaluated"})
    counts = {d: {v: sum(r["dimension"] == d and r["verdict"] == v for r in rows)
                  for v in ("PASS", "FAIL", "UNKNOWN")}
              for d in sorted({r["dimension"] for r in rows})}
    return {"question_set_sha256": _digest(json.dumps(manifest, sort_keys=True).encode()),
            "evaluator": evaluator, "questions": rows, "by_dimension": counts}


def compare_questions(before: dict, after: dict) -> dict:
    """Compare like-for-like checks; a lost protected pass blocks recommendation."""
    if (before["question_set_sha256"] != after["question_set_sha256"]
            or before["evaluator"] != after["evaluator"]):
        raise ValueError("comparison requires same frozen questions and evaluator")
    old = {r["id"]: r for r in before["questions"]}
    new = {r["id"]: r for r in after["questions"]}
    if old.keys() != new.keys():
        raise ValueError("comparison requires identical question IDs")
    regressions = [i for i in sorted(old) if old[i]["verdict"] == "PASS"
                   and new[i]["verdict"] != "PASS"]
    protected = [i for i in regressions if old[i]["protected"]]
    unresolved = [i for i in sorted(new) if new[i]["protected"]
                  and new[i]["verdict"] != "PASS"]
    improvements = [i for i in sorted(old) if old[i]["verdict"] == "FAIL"
                    and new[i]["verdict"] == "PASS"]
    return {"regressions": regressions, "protected_regressions": protected,
            "protected_unresolved": unresolved, "improvements": improvements,
            "protected_checks_pass": not unresolved}


def image_metrics(reference: bytes, rendered: bytes, *, size: int = 512) -> dict:
    """White-composite and aspect-preserving pad both images; compare RGB.

    This explicitly local protocol uses normalized MAE and PSNR (dB), not
    the official benchmark's normalized scoring/LPIPS. Identical images
    return null PSNR with an explicit perfect_match flag (no JSON infinity).
    """
    from PIL import Image, ImageOps

    if not 16 <= size <= 2048:
        raise ValueError("comparison size must be 16..2048")

    def normalized(data: bytes) -> bytes:
        with Image.open(io.BytesIO(data)) as original:
            if original.width * original.height > 16_777_216:
                raise ValueError("image exceeds 16 megapixel evaluation limit")
            rgba = ImageOps.exif_transpose(original).convert("RGBA")
            white = Image.new("RGBA", rgba.size, "white")
            white.alpha_composite(rgba)
            return ImageOps.pad(white.convert("RGB"), (size, size),
                                method=Image.Resampling.LANCZOS,
                                color="white").tobytes()

    a, b = normalized(reference), normalized(rendered)
    abs_sum = sq_sum = 0
    for x, y in zip(a, b, strict=True):
        diff = abs(x - y)
        abs_sum += diff
        sq_sum += diff * diff
    mse = sq_sum / len(a)
    return {"protocol": "white-pad-rgb-lanczos/v1", "size": size,
            "mae_0_255": abs_sum / len(a), "mse_0_65025": mse,
            "psnr_db": 10 * math.log10(65025 / mse) if mse else None,
            "perfect_match": mse == 0}


def verify_vector(svg_path: Path, reference_path: Path, *, size: int = 512,
                  rsvg: str | None = None, preview_path: Path | None = None,
                  questions: list[VisualQuestion] | None = None,
                  answers: list[VisualAnswer] | None = None,
                  evaluator: str = "") -> dict:
    """Validate a snapshot before rendering and bind evidence to exact inputs."""
    svg = Path(svg_path).read_text(encoding="utf-8")
    reference = Path(reference_path).read_bytes()
    validation = validate_svg_text(svg)
    report = {"schema": SCHEMA, "svg_sha256": sha256_text(svg),
              "reference_sha256": _digest(reference),
              "technical_valid": validation.ok,
              "diagnostics": validation.errors, "rendered_sha256": None,
              "metrics": None}
    if questions is None and (answers is not None or evaluator):
        raise ValueError("answers/evaluator require frozen questions")
    if questions is not None:
        report["visual_questions"] = question_report(questions, answers or [], evaluator=evaluator)
    if not validation.ok:
        if answers:
            raise ValueError("invalid SVG cannot have rendered visual answers")
        return report
    with tempfile.TemporaryDirectory() as directory:
        snapshot = Path(directory) / "candidate.svg"
        snapshot.write_text(svg, encoding="utf-8")
        preview = render_svg(snapshot, Path(directory) / "preview.png",
                             rsvg=rsvg).read_bytes()
        report["rendered_sha256"] = _digest(preview)
        report["metrics"] = image_metrics(reference, preview, size=size)
        if preview_path is not None:
            # Never overwrite retained evidence or an existing candidate.
            with Path(preview_path).open("xb") as output:
                output.write(preview)
            report["preview_path"] = str(preview_path)
    return report


def record_verification(store: ArenaStore, set_id: str, candidate_id: str,
                        report: dict) -> None:
    """Attach research evidence, without changing pass rate or admission."""
    candidate_set = store.load(set_id)
    matches = [c for c in candidate_set.candidates if c.id == candidate_id]
    assessment = candidate_set.assessments.get(candidate_id)
    if len(matches) != 1 or assessment is None:
        raise ArenaError("existing unique assessed candidate required")
    candidate = matches[0]
    if (candidate.representation != "vector" or report.get("schema") != SCHEMA
            or report.get("svg_sha256") != candidate.artifact_digest):
        raise ArenaError("verification not bound to this vector candidate")
    actual_sha = sha256_text(Path(candidate.artifact_path).read_text(encoding="utf-8"))
    if actual_sha != candidate.artifact_digest:
        raise ArenaError("vector candidate artifact changed")
    if report.get("technical_valid") is not candidate.technical_valid:
        raise ArenaError("technical validity disagrees with arena record")
    if not candidate.technical_valid and (report.get("metrics") is not None
                                          or report.get("rendered_sha256") is not None):
        raise ArenaError("invalid SVG cannot have render evidence")
    revision = candidate_set.revision
    history = assessment.observation.setdefault("vector_verification", [])
    if report not in history:
        history.append(report)
        store.update(candidate_set, expected_revision=revision)
