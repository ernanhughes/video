"""VS-08S bounded maintenance: lifecycle separation and evidence discrepancies."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
V2 = REPO / "productions" / "awakening-hybrid-v2"
OUT = REPO / "productions" / "awakening-synthesis-v1" / "diagnostics"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    findings = json.loads((V2 / "diagnostics" / "findings.json").read_text(
        encoding="utf-8"))
    for item in findings["findings"]:
        if item["id"] == "F-01":
            item["lifecycle"] = "open"
            item["correction_state"] = "rejected"
            item["correction"] = "shoulder-cap attempt rejected"
            item["revisit_when"] = "vector deformation or artwork revision"
        elif item["id"] == "F-03":
            item["lifecycle"] = "open"
            item["correction_state"] = "rejected"
            item["revisit_when"] = "reverse contact stepping capability"
        elif item["id"] in ("F-02", "F-04"):
            item["lifecycle"] = "resolved"
            item["correction_state"] = "applied"
    (OUT / "findings-lifecycle.json").write_text(
        json.dumps(findings, indent=2) + "\n", encoding="utf-8")

    model = json.loads((V2 / "model-diagnosis" / "result.json").read_text(
        encoding="utf-8"))
    request = json.loads((V2 / "model-diagnosis" / "request.json").read_text(
        encoding="utf-8"))
    f02 = next(item for item in findings["findings"] if item["id"] == "F-02")
    maintenance = {
        "schema_version": "vs-08s-maintenance/0.1",
        "finding_lifecycle": {
            "F-01": "open; correction rejected; revisit when artwork/rig "
                    "deformation improves",
            "F-02": "resolved; correction applied",
            "F-03": "open; capability blocked; reverse stepping unavailable",
            "F-04": "resolved; correction applied",
        },
        "shadow_coordinates": {
            "findings_measured": f02["measured"],
            "model_request_prompt_values": {"root_x": 910.9, "foot_x": 923.7},
            "offset_px": 12.8,
            "finding_offset_px": f02["measured"]["offset_px"],
            "explanation": "different sampling/context values; the 12.8 px "
                           "offset is unchanged. The original model response is "
                           "retained and not rewritten. The request prompt used "
                           "a prior manual sample, not the final findings value.",
        },
        "shot_reference": {
            "finding": "F-01 is s4",
            "model_verification": "model asked for an s6 close-up",
            "explanation": "model shot-reference error; prompt supplied no shot "
                           "id. Retained as a model error.",
        },
        "multi_finding_benchmark": {
            "fixture": "H-09",
            "expected": ["motion: ground", "compositing: shadow"],
            "detected": ["motion: ground", "compositing: shadow"],
            "result": "PASS",
            "note": "the original single-detector H-09 result is retained; this "
                    "is an additional multi-detector evaluation",
        },
        "original_model_result": {
            "status": model["status"],
            "strict_accuracy": model["component_accuracy"],
            "retained": True,
        },
        "request_prompt_excerpt": request["prompt"][:500],
    }
    (OUT / "maintenance.json").write_text(
        json.dumps(maintenance, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(maintenance, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
