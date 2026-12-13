"""VS-08 deterministic defect benchmark and component attribution.

Fixtures are frozen synthetic cases with clean controls. Detectors operate on
explicit measurements/contracts; labels are never passed to the detector.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v2"
OUT = PROD / "diagnostics"
COMPONENTS = {"artwork", "rig", "motion", "interaction", "camera", "world",
              "compositing", "dialogue", "performance", "director",
              "synthesis", "production"}


def ground(data):
    delta = abs(data["actor_foot_y"] - data["ground_y"])
    return {"defect": delta > 2.0, "component": "motion",
            "measured": {"delta_px": round(delta, 3)},
            "evidence": "actor foot y vs ground line"}


def shadow(data):
    delta = abs(data["shadow_center_x"] - data["foot_center_x"])
    return {"defect": delta > 8.0, "component": "compositing",
            "measured": {"offset_px": round(delta, 3)},
            "evidence": "shadow center vs foot center"}


def emblem(data):
    return {"defect": not data["has_emblem"], "component": "artwork",
            "measured": {"emblem_present": data["has_emblem"]},
            "evidence": "protected component presence"}


def terminal_text(data):
    ok = data["screen_text"] == data["expected_text"]
    return {"defect": not ok, "component": "production",
            "measured": {"screen_text": data["screen_text"],
                         "expected": data["expected_text"]},
            "evidence": "terminal text content"}


def speaker_mouth(data):
    ok = data["mouth_actor"] == data["speaker"]
    return {"defect": not ok, "component": "performance",
            "measured": {"mouth_actor": data["mouth_actor"],
                         "speaker": data["speaker"]},
            "evidence": "speaker-exclusive mouth activity"}


def layer_order(data):
    order = data["order"]
    ok = order.index("actors") < order.index("door_mask")
    return {"defect": not ok, "component": "compositing",
            "measured": {"order": order},
            "evidence": "door mask must follow actors"}


def ik_reach(data):
    over = data["target_distance"] - data["max_reach"]
    return {"defect": over > 0, "component": "interaction",
            "measured": {"over_reach_px": round(over, 3)},
            "evidence": "IK target distance vs maximum reach"}


def camera(data):
    ok = data["camera"] in {"static", "push_in"}
    return {"defect": not ok, "component": "director",
            "measured": {"camera": data["camera"]},
            "evidence": "supported camera inventory"}


DETECTORS = {"ground": ground, "shadow": shadow, "emblem": emblem,
             "terminal_text": terminal_text, "speaker_mouth": speaker_mouth,
             "layer_order": layer_order, "ik_reach": ik_reach,
             "camera": camera}


def fixture(fid, split, detector, expected, data, description):
    return {"id": fid, "split": split, "detector": detector,
            "expected": expected, "data": data, "description": description}


def fixtures():
    cases = [
        fixture("D-01", "dev", "ground", None,
                {"actor_foot_y": 562, "ground_y": 562}, "clean ground"),
        fixture("D-02", "dev", "ground", "ground",
                {"actor_foot_y": 522, "ground_y": 562}, "actor raised 40 px"),
        fixture("D-03", "dev", "shadow", None,
                {"shadow_center_x": 930, "foot_center_x": 930}, "clean shadow"),
        fixture("D-04", "dev", "shadow", "compositing",
                {"shadow_center_x": 900, "foot_center_x": 930}, "shadow shifted 30 px"),
        fixture("D-05", "dev", "emblem", None,
                {"has_emblem": True}, "emblem present"),
        fixture("D-06", "dev", "emblem", "artwork",
                {"has_emblem": False}, "emblem missing"),
        fixture("D-07", "dev", "terminal_text", None,
                {"screen_text": "PATTERN B", "expected_text": "PATTERN B"}, "clean terminal text"),
        fixture("D-08", "dev", "terminal_text", "production",
                {"screen_text": "OK", "expected_text": "PATTERN B"}, "terminal text changed"),
        fixture("H-01", "heldout", "speaker_mouth", None,
                {"mouth_actor": "maya", "speaker": "maya"}, "clean speaker"),
        fixture("H-02", "heldout", "speaker_mouth", "performance",
                {"mouth_actor": "theo", "speaker": "maya"}, "wrong actor mouth"),
        fixture("H-03", "heldout", "layer_order", None,
                {"order": ["background", "actors", "door_mask", "terminal"]}, "clean layer order"),
        fixture("H-04", "heldout", "layer_order", "compositing",
                {"order": ["background", "door_mask", "actors", "terminal"]}, "door before actors"),
        fixture("H-05", "heldout", "ik_reach", None,
                {"target_distance": 120, "max_reach": 130}, "reachable target"),
        fixture("H-06", "heldout", "ik_reach", "interaction",
                {"target_distance": 155, "max_reach": 130}, "target out of reach"),
        fixture("H-07", "heldout", "camera", None,
                {"camera": "push_in"}, "supported camera"),
        fixture("H-08", "heldout", "camera", "director",
                {"camera": "orbit"}, "unsupported camera"),
        fixture("H-09", "heldout", "ground", "motion",
                {"actor_foot_y": 522, "ground_y": 562,
                 "shadow_center_x": 900, "foot_center_x": 930},
                "combined ground + shadow defect"),
    ]
    return cases


def evaluate(cases):
    rows = []
    tp = fp = fn = tn = 0
    attributed = 0
    for case in cases:
        result = DETECTORS[case["detector"]](case["data"])
        expected_defect = case["expected"] is not None
        actual_defect = result["defect"]
        if expected_defect and actual_defect:
            tp += 1
            if result["component"] == case["expected"]:
                attributed += 1
        elif expected_defect and not actual_defect:
            fn += 1
        elif not expected_defect and actual_defect:
            fp += 1
        else:
            tn += 1
        rows.append({**case, "result": result,
                     "correct": expected_defect == actual_defect,
                     "component_correct": (not expected_defect and not actual_defect)
                     or result["component"] == case["expected"]})
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "rows": rows,
        "confusion": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "precision": round(precision, 4), "recall": round(recall, 4),
        "component_attribution": f"{attributed}/{tp}" if tp else "0/0",
        "abstentions": 0,
        "note": "synthetic fixtures; small sample; labels authored",
    }


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    cases = fixtures()
    dev = evaluate([c for c in cases if c["split"] == "dev"])
    held = evaluate([c for c in cases if c["split"] == "heldout"])
    (OUT / "benchmark.json").write_text(json.dumps({
        "schema_version": "vs-08-benchmark/0.1",
        "fixtures": cases,
        "development_ids": [c["id"] for c in cases if c["split"] == "dev"],
        "heldout_ids": [c["id"] for c in cases if c["split"] == "heldout"],
        "note": "detectors were authored before held-out evaluation; the same "
                "agent authored both, so independence is limited",
    }, indent=2) + "\n", encoding="utf-8")
    (OUT / "results.json").write_text(json.dumps({
        "schema_version": "vs-08-diagnostic-results/0.1",
        "development": dev, "heldout": held,
        "negative_correction": {
            "fixture": "H-09", "proposal": "shift the whole frame upward 40 px",
            "target_improvement": "ground delta 40→0",
            "protected_damage": "terminal text and actor anchor move; layer mask "
                                "misaligns",
            "verdict": "REJECTED",
        },
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"dev": dev["confusion"], "heldout": held["confusion"],
                      "heldout_precision": held["precision"],
                      "heldout_recall": held["recall"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
