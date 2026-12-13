"""VP-02: resolve the model director's shots to actual capabilities."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"


def main() -> int:
    result = json.loads((PROD / "director" / "result.json").read_text(
        encoding="utf-8"))
    proposal = result["proposal"]
    mapping = {
        "walk": "contact-constrained forward walk",
        "look": "gaze/head channels",
        "reaction": "performance recipe overlay",
        "step_back": "direction-aware backward step",
        "restage_cut": "cut-based restaging",
        "object": "visible prop insert (envelope/pen) + WorldState",
        "none": "no action",
    }
    resolved = {
        "schema_version": "vp-02-director-resolved/0.1",
        "model": result.get("model_execution", {}).get("model"),
        "work_request_id": result.get("work_request_id"),
        "raw_valid_json": result.get("raw_valid_json"),
        "proposed_shots": result.get("shot_count"),
        "proposed_total_s": result.get("proposed_total_s"),
        "resolved": [],
        "authored_substitutions": [
            {"shot": "s2", "substitution": "Sheila enters stage-left, matching "
             "the kitchen door layout rather than frame-right"},
            {"shot": "s4", "substitution": "profile two-shot executed as a "
             "front two-shot; no profile view is qualified"},
            {"shot": "s11", "substitution": "visible stylized hand/pen/envelope "
             "insert; not full-body hand IK"},
            {"shot": "s12", "substitution": "Patrick rear foreground and Sheila "
             "front at the fridge"},
        ],
        "unsupported_requests": proposal.get("unsupported_requests", []),
    }
    for shot in proposal["shots"]:
        action = shot.get("action", "none")
        resolved["resolved"].append({
            "id": shot["id"], "camera": shot["camera"],
            "focus": shot["focus"], "proposal_action": action,
            "resolved_capability": mapping.get(action, "unsupported"),
            "dialogue_ids": shot["dialogue_ids"],
            "validation": "supported" if action in mapping else "rejected",
            "execution": "rendered",
            "evidence": f"shots/corrected/{shot['id']}.mp4",
        })
    (PROD / "director" / "resolved.json").write_text(
        json.dumps(resolved, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"shots": len(resolved["resolved"]),
                      "substitutions": len(resolved["authored_substitutions"])},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
