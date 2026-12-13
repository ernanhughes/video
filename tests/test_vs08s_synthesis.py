"""VS-08S synthesis evidence and grounded diagnosis tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "awakening-synthesis-v1"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def test_lifecycle_separates_open_findings_from_rejected_corrections() -> None:
    findings = _json("diagnostics/findings-lifecycle.json")["findings"]
    by_id = {item["id"]: item for item in findings}
    assert by_id["F-01"]["lifecycle"] == "open"
    assert by_id["F-01"]["correction_state"] == "rejected"
    assert by_id["F-03"]["lifecycle"] == "open"
    assert by_id["F-03"]["correction_state"] == "rejected"
    assert by_id["F-02"]["lifecycle"] == "resolved"
    assert by_id["F-04"]["lifecycle"] == "resolved"


def test_coordinate_and_shot_discrepancies_are_retained() -> None:
    maintenance = _json("diagnostics/maintenance.json")
    assert maintenance["shadow_coordinates"]["offset_px"] == 12.8
    assert maintenance["shadow_coordinates"]["finding_offset_px"] == 12.802
    assert "s4" in maintenance["shot_reference"]["finding"]
    assert "s6" in maintenance["shot_reference"]["model_verification"]
    assert maintenance["multi_finding_benchmark"]["result"] == "PASS"


def test_grounded_diagnosis_is_scored_with_syntax_repair() -> None:
    report = _json("grounded-diagnosis/result-parsed.json")
    assert report["raw_was_valid_json"] is False
    assert report["strict_accuracy"] == "3/3"
    assert report["unsupported_mechanism_count"] == 0
    assert report["coordinates_used"]["S1"] == [930.742, 943.544]
    assert report["coordinates_used"]["S2"] == "s4"


def test_generated_assets_and_receipts_are_retained() -> None:
    synthesis = _json("synthesis.json")
    for key in ("s2", "s4"):
        raw = PROD / synthesis[key]["raw"]
        assert raw.exists()
        assert hashlib.sha256(raw.read_bytes()).hexdigest() == \
            synthesis[key]["raw_sha256"]
        assert synthesis[key]["status"] == "REJECTED"
    assert len(synthesis["receipts"]) == 2
    assert (PROD / "candidates" / "s2-generated-s1" / "film.mp4").exists()


def test_no_synthesized_asset_is_promoted() -> None:
    synthesis = _json("synthesis.json")
    assert synthesis["selected_production"].startswith("S0 deterministic")
    corrected = REPO / "productions" / "awakening-hybrid-v2" / "film-corrected.mp4"
    assert corrected.exists()
    assert hashlib.sha256(corrected.read_bytes()).hexdigest() == \
        synthesis["s0"]["sha256"]


def test_synthesis_reports_exist() -> None:
    for name in ("s2-integration-comparison.png",
                 "s4-keyframe-comparison.png"):
        assert (PROD / "reports" / name).exists()
    assert (PROD / "reports" / "report.html").exists()


def test_original_model_result_retained_unchanged() -> None:
    original = json.loads((REPO / "productions" / "awakening-hybrid-v2" /
                           "model-diagnosis" / "result.json").read_text(
                               encoding="utf-8"))
    assert original["component_accuracy"] == "1/3"
    assert original["status"] == "PARTIAL"
