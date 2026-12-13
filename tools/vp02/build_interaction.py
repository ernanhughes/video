"""VP-02: visible object interaction and world-state evidence."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"


def main() -> int:
    manifest = json.loads((PROD / "compiled" / "build-manifest.json").read_text(
        encoding="utf-8"))
    staging = manifest["staging"][0]
    actions = {action["beat_id"]: action for action in staging["actions"]
               if action["kind"] in ("pickup", "release", "transfer")}
    record = {
        "schema_version": "vp-02-interaction/0.1",
        "scene": "kitchen",
        "objects": {
            "envelope": {
                "initial": staging["initial_state"]["objects"]["envelope"],
                "final": staging["final_state"]["objects"]["envelope"],
                "visible_evidence": "shots/corrected/s11.mp4, s12.mp4",
            },
            "pen": {
                "initial": staging["initial_state"]["objects"]["pen"],
                "final": staging["final_state"]["objects"]["pen"],
                "visible_evidence": "shots/corrected/s11.mp4",
            },
            "paper-bag": {
                "initial": staging["initial_state"]["objects"]["paper-bag"],
                "final": staging["final_state"]["objects"]["paper-bag"],
                "visible_evidence": "shots/corrected/s2.mp4, s5.mp4",
            },
        },
        "transitions": {
            key: actions[key] for key in
            ("a03", "a04a", "a04b", "a04c", "a04d") if key in actions
        },
        "visible_insert": {
            "clip": "shots/corrected/s11.mp4",
            "frames": ["reports/insert-corrected-3.6.png",
                       "reports/insert-corrected-4.5.png",
                       "reports/insert-corrected-5.2.png",
                       "reports/insert-corrected-6.0.png"],
            "shows": ["Sheila writes on envelope", "pen moves to Patrick",
                      "Patrick writes", "pen returns to Sheila"],
            "limitation": "stylized close-up hands and pen, not full-body IK "
                          "or physical contact simulation",
        },
        "rear_view_compositions": ["s3 over Sheila's rear shoulder",
                                   "s12 over Patrick's rear shoulder"],
        "world_state_alone_is_not_evidence": True,
        "note": "WorldState records ownership; the s11 insert records visible "
                "execution. Neither is treated as proof of physical contact.",
    }
    (PROD / "interaction.json").write_text(json.dumps(record, indent=2) +
                                           "\n", encoding="utf-8")
    print(json.dumps({"transitions": len(record["transitions"]),
                      "objects": list(record["objects"])}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
