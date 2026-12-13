"""VS-08 findings, benchmark, correction and protected-information tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_runtime.models import VideoProject

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "awakening-hybrid-v2"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def test_actual_findings_have_evidence_and_components() -> None:
    findings = _json("diagnostics/findings.json")["findings"]
    assert len(findings) >= 3
    assert {"F-01", "F-02", "F-03"} <= {item["id"] for item in findings}
    for item in findings:
        assert item["component"]
        assert item["symptom"]
        for evidence in item["evidence"]:
            assert (PROD / evidence).exists()


def test_benchmark_includes_clean_controls_and_metrics() -> None:
    benchmark = _json("diagnostics/benchmark.json")
    results = _json("diagnostics/results.json")
    assert len(benchmark["development_ids"]) == 8
    assert len(benchmark["heldout_ids"]) >= 8
    assert results["heldout"]["precision"] == 1.0
    assert results["heldout"]["recall"] == 1.0
    assert results["heldout"]["confusion"]["tn"] >= 4
    assert results["negative_correction"]["verdict"] == "REJECTED"


def test_corrections_applied_and_rejected_are_explicit() -> None:
    corrections = _json("corrections.json")["corrections"]
    assert corrections["A"]["status"] == "REJECTED"
    assert corrections["B"]["status"] == "APPLIED"
    assert corrections["C"]["status"] == "APPLIED"
    assert "shoulder" in _json("corrections.json")["rejected_attempts"][0][
        "operation"]


def test_corrected_film_and_project_validate() -> None:
    manifest = _json("corrections.json")
    film = PROD / manifest["film"]["path"]
    assert film.exists()
    assert hashlib.sha256(film.read_bytes()).hexdigest() == \
        manifest["film"]["sha256"]
    project = VideoProject.model_validate_json(
        (PROD / "project.json").read_text(encoding="utf-8"))
    assert len(project.scenes) == 7
    for scene in project.scenes:
        for layer in scene.layers:
            if layer.source:
                assert (PROD / layer.source).exists(), layer.source


def test_protected_information_checks_pass() -> None:
    checks = _json("protected-checks.json")
    assert checks["actor_assets_unchanged"] is True
    assert checks["maya_emblem_present"] is True
    assert checks["dialogue_audio_identical"] is True
    assert checks["hand_contact_region_safe"]["clearance_px"] > 0
    assert checks["rejected_correction"] == "shoulder caps not applied"


def test_model_diagnosis_is_reported_strictly() -> None:
    report = _json("model-diagnosis/result.json")
    assert report["status"] in {"PARTIAL", "ACCEPTED"}
    assert report["model_execution"]["model"]
    assert report["component_accuracy"] in {"1/3", "2/3", "3/3"}
    diagnoses = {item["id"]: item for item in report["diagnoses"]}
    assert diagnoses["S3"]["correct"] is True
    assert "compositing" in diagnoses["S1"]["alternatives"]
    assert "rig" in diagnoses["S2"]["alternatives"]


def test_blind_package_and_report_exist() -> None:
    blind = _json("review/blind-map.json")
    assert len(blind["mapping"]) == 2
    assert (PROD / "reports" / "report.html").exists()
    assert (PROD / "reports" / "comparison-h4-vs-corrected.mp4").exists()


def test_original_and_corrected_films_are_distinct() -> None:
    original = REPO / "productions" / "awakening-hybrid-v1" / "film.mp4"
    corrected = PROD / "film-corrected.mp4"
    assert hashlib.sha256(original.read_bytes()).hexdigest() != \
        hashlib.sha256(corrected.read_bytes()).hexdigest()
