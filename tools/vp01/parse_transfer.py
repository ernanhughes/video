"""Re-score the retained VP-01 diagnostic transfer without another model call."""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DIAG = REPO / "productions" / "vp-01" / "diagnostics"
OUT = DIAG / "transfer"
UNSUPPORTED = ("reverse", "uv", "normal map", "skin weight", "texture padding",
               "lip-sync", "collision", "3d orbit")


def main() -> int:
    report = json.loads((OUT / "result.json").read_text(encoding="utf-8"))
    raw = report["raw_output"]
    cleaned = re.sub(r"^```(?:json)?\s*", "", raw.strip())
    cleaned = re.sub(r"\s*```$", "", cleaned)
    payload = json.loads(cleaned)
    benchmark = json.loads((DIAG / "benchmark.json").read_text(
        encoding="utf-8"))
    expected = {item["id"]: item for item in benchmark["fixtures"]}
    rows = []
    for item in payload["diagnoses"]:
        fixture = expected[item["id"]]
        exp = fixture["expected"]
        defect = bool(item.get("defect"))
        if exp is None:
            defect_ok = not defect
            component_ok = not defect
        elif isinstance(exp, list):
            defect_ok = defect
            component_ok = (item.get("component") in exp or
                            any(candidate in exp for candidate in
                                item.get("acceptable_components", [])))
        else:
            defect_ok = defect and item.get("component") == exp
        correction = item.get("supported_correction", "").lower()
        missing = item.get("missing_capability", "").lower()
        proposed_unsupported = [term for term in UNSUPPORTED
                                if term in correction]
        missing_terms = [term for term in UNSUPPORTED if term in missing]
        rows.append({**item,
                     "expected": exp,
                     "defect_ok": defect_ok,
                     "component_ok": component_ok,
                     "proposed_unsupported_terms": proposed_unsupported,
                     "missing_capability_terms": missing_terms,
                     "actionable": bool(item.get("supported_correction")) and
                                   not proposed_unsupported,
                     "v10_handled": (item["id"] != "V-10" or
                                     ("reverse" not in correction and
                                      "reverse" in missing))})
    result = {
        "schema_version": "vp-01-diagnostic-transfer-parsed/0.1",
        "raw_valid_json": report.get("raw_valid_json"),
        "model_execution": report.get("model_execution"),
        "work_request_id": report.get("work_request_id"),
        "elapsed_s": report.get("elapsed_s"),
        "diagnoses": rows,
        "defect_accuracy": f"{sum(1 for r in rows if r['defect_ok'])}/{len(rows)}",
        "strict_component_accuracy":
            f"{sum(1 for r in rows if r['component_ok'])}/{len(rows)}",
        "actionable_count": sum(1 for r in rows if r["actionable"]),
        "actionable_defect_cases":
            f"{sum(1 for r in rows if r['actionable'] and r['expected'] is not None)}"
            f"/{sum(1 for r in rows if r['expected'] is not None)}",
        "proposed_unsupported_terms_total": sum(
            len(r["proposed_unsupported_terms"]) for r in rows),
        "missing_capability_mentions_total": sum(
            len(r["missing_capability_terms"]) for r in rows),
        "v10_unsupported_correction_rejected": next(
            r["v10_handled"] for r in rows if r["id"] == "V-10"),
        "abstentions": sum(1 for r in rows if r.get("abstain")),
        "note": "missing-capability mentions are required; only unsupported "
                "operations proposed as corrections count against actionability",
    }
    (OUT / "result-parsed.json").write_text(json.dumps(result, indent=2) + "\n",
                                            encoding="utf-8")
    print(json.dumps({key: result[key] for key in
                      ("defect_accuracy", "strict_component_accuracy",
                       "actionable_count", "proposed_unsupported_terms_total",
                       "missing_capability_mentions_total",
                       "v10_unsupported_correction_rejected",
                       "raw_valid_json")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
