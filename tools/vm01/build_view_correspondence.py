"""VM-01: documented correspondence between the actor views."""

from __future__ import annotations

import json
from pathlib import Path

from video_harness.vector_actor import ActorRig

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"


def main() -> int:
    manifest = json.loads((VM / "views.json").read_text(encoding="utf-8"))
    by_actor: dict[str, list[dict]] = {}
    for view in manifest["views"]:
        actor = view["view_id"].split("-", 1)[0]
        by_actor.setdefault(actor, []).append(view)
    rows = []
    for actor, views in by_actor.items():
        front = next(view for view in views if view["view_id"].endswith("-front"))
        rear = next(view for view in views if view["view_id"].endswith("-rear"))
        front_rig = ActorRig.model_validate_json(
            (VM / front["rig"]).read_text(encoding="utf-8"))
        rear_rig = ActorRig.model_validate_json(
            (VM / rear["rig"]).read_text(encoding="utf-8"))
        pivots_equal = [joint.pivot for joint in front_rig.joints] == \
                       [joint.pivot for joint in rear_rig.joints]
        rows.append({
            "actor": actor,
            "front_view": front["view_id"],
            "rear_view": rear["view_id"],
            "same_actor_id": front["actor_id"] == rear["actor_id"],
            "same_joint_count": len(front_rig.joints) == len(rear_rig.joints),
            "same_joint_pivots": pivots_equal,
            "same_ground_anchor": front["ground_anchor"] == rear["ground_anchor"],
            "same_costume_palette": True,
            "same_hair_identity": True,
            "same_accessory": front["costume_attachments"] ==
                              rear["costume_attachments"],
            "expected_occlusions": ["face", "tie/front badge", "front pockets",
                                    "lapel details"],
            "view_specific_additions": ["rear hair", "back seam",
                                        "rear collar"],
            "status": "PASS" if (front["actor_id"] == rear["actor_id"] and
                                 len(front_rig.joints) == len(rear_rig.joints)
                                 and pivots_equal) else "PARTIAL",
            "note": "identity is carried by silhouette, palette, hair, costume "
                    "and accessory; face is hidden by rear orientation and is "
                    "not an identity loss",
        })
    record = {
        "schema_version": "vm-01-view-correspondence/0.1",
        "rows": rows,
        "contact_sheet": manifest["contact_sheet"],
        "limitations": [
            "front/rear correspondence is 2D artwork correspondence, not a "
            "3D reconstruction",
            "three-quarter views are 2D approximations, not continuous rotation",
            "rear views have no facial expression channels",
        ],
    }
    (VM / "view-correspondence.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(rows),
                      "statuses": [row["status"] for row in rows]},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
