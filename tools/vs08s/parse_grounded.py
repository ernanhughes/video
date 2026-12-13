"""Parse the grounded diagnosis response with a documented syntax repair."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "productions" / "awakening-synthesis-v1" / "grounded-diagnosis"


def classify(text: str) -> str:
    lower = text.lower()
    if "compositing" in lower or "shadow" in lower:
        return "compositing"
    if "root transform" in lower or "root translation" in lower:
        return "motion"
    if "pivot" in lower or "layer ordering" in lower or "rigid" in lower:
        return "rig"
    return "unknown"


def main() -> int:
    report = json.loads((OUT / "result.json").read_text(encoding="utf-8"))
    raw = report["raw_output"]
    # The model emitted an extra closing brace between diagnosis objects.
    repaired = raw.replace('"}},{"id"', '"},{"id"')
    repaired = repaired.replace('"}}]}', '"}]}')
    payload = json.loads(repaired)
    expected = {"S1": "compositing", "S2": "rig", "S3": "motion"}
    rows = []
    for item in payload["diagnoses"]:
        primary = classify(item.get("likely_component", ""))
        correction = (item.get("supported_correction", "") + " " +
                      item.get("verification", "")).lower()
        unsupported = [term for term in ("uv", "normal map", "skin weight",
                                         "texture padding", "albedo", "mesh")
                       if term in correction]
        rows.append({**item, "classified_component": primary,
                     "expected_component": expected.get(item["id"]),
                     "correct": primary == expected.get(item["id"]),
                     "unsupported_in_proposed_correction": unsupported})
    correct = sum(1 for row in rows if row["correct"])
    result = {
        "schema_version": "vs-08s-grounded-diagnosis-parsed/0.1",
        "raw_was_valid_json": False,
        "syntax_repair": "replaced inter-object '\"}},\"' with '\"},' and "
                         "removed the extra closing brace",
        "model_execution": report.get("model_execution"),
        "elapsed_s": report.get("elapsed_s"),
        "diagnoses": rows,
        "strict_accuracy": f"{correct}/{len(expected)}",
        "unsupported_mechanism_count": sum(
            len(row["unsupported_in_proposed_correction"]) for row in rows),
        "coordinates_used": {"S1": [930.742, 943.544], "S2": "s4", "S3": "s6"},
        "note": "content is retained; only JSON delimiters were repaired",
    }
    (OUT / "result-parsed.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
