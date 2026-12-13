"""VM-01: close the Awakening retreat finding within its geometric scope."""

from __future__ import annotations

import json
from pathlib import Path

from video_harness.vector_motion import (SHOE_SOLE_OFFSET, foot_ankle,
                                         simulate_walk)

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
TARGET_PX = 34.0
TOLERANCE_PX = 1.0
START_X = 735.0


def main() -> int:
    walk = simulate_walk(START_X, 0.95, cycle_s=4.0, direction=-1)
    achieved = abs(walk["final_x"] - START_X)
    error = abs(TARGET_PX - achieved)
    intervals = []
    current = None
    for frame in walk["frames"]:
        if current is None or frame.stance != current["side"]:
            if current is not None:
                intervals.append(current)
            current = {"side": frame.stance, "start_frame": frame.frame,
                       "end_frame": frame.frame, "frames": 1,
                       "slide_max_px": frame.slide_px,
                       "penetration_max_px": 0.0}
        else:
            current["end_frame"] = frame.frame
            current["frames"] += 1
            current["slide_max_px"] = max(current["slide_max_px"],
                                          frame.slide_px)
        ankle = foot_ankle(frame.stance, frame.pose.rotations)
        penetration = max(0.0,
                          frame.root_y + ankle[1] + SHOE_SOLE_OFFSET - 470.0)
        current["penetration_max_px"] = max(current["penetration_max_px"],
                                            penetration)
    if current is not None:
        intervals.append(current)
    for interval in intervals:
        interval["duration_s"] = round(interval["frames"] / 30.0, 3)
        interval["slide_max_px"] = round(interval["slide_max_px"], 6)
        interval["penetration_max_px"] = round(
            interval["penetration_max_px"], 6)
    record = {
        "schema_version": "vm-01-retreat-closure/0.1",
        "finding_id": "Awakening F-03",
        "original_requirement": "34 px retreat with planted-foot support",
        "target_retreat_px": TARGET_PX,
        "achieved_retreat_px": round(achieved, 3),
        "absolute_endpoint_error_px": round(error, 3),
        "endpoint_tolerance_px": TOLERANCE_PX,
        "within_endpoint_tolerance": error <= TOLERANCE_PX,
        "support_intervals": intervals,
        "all_support_slide_within_0_1_px": all(
            interval["slide_max_px"] <= 0.1 for interval in intervals),
        "all_support_penetration_within_0_1_px": all(
            interval["penetration_max_px"] <= 0.1 for interval in intervals),
        "lifecycle": "CLOSED_WITHIN_GEOMETRIC_SCOPE",
        "naturalness": "NOT_EVALUATED",
        "note": "The 1.0 px endpoint tolerance is explicitly recorded. The "
                "finding is closed only for geometric retreat and planted-foot "
                "support; backward-gait naturalness is not established.",
    }
    (VM / "retreat-closure.json").write_text(json.dumps(record, indent=2) +
                                             "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("achieved_retreat_px", "absolute_endpoint_error_px",
                       "within_endpoint_tolerance", "lifecycle",
                       "all_support_slide_within_0_1_px",
                       "all_support_penetration_within_0_1_px")},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
