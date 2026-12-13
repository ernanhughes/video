"""VM-01: expose qualified views and direction actions to the director seam."""

from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from video_harness.compiler import ActionDirective
from video_harness.director import (DirectorProposal, SUPPORTED_VIEWS,
                                    validate_director_proposal)
from video_harness.compiler import NarrativeExport

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"


def main() -> int:
    views = json.loads((VM / "views.json").read_text(encoding="utf-8"))
    available = {}
    for view in views["views"]:
        actor = view["view_id"].split("-", 1)[0]
        available.setdefault(actor, []).append(view["view_id"])
    capabilities = {
        "schema_version": "vm-01-director-capabilities/0.1",
        "actors": {
            "volker": {"views": ["volker-front", "volker-three-quarter",
                                 "volker-rear-three-quarter", "volker-rear"],
                       "expressions": ["neutral", "concerned", "surprised",
                                       "speaking", "tense"],
                       "motions": ["idle", "walk", "step_back", "turn"]},
            "julia": {"views": ["julia-front", "julia-three-quarter",
                                "julia-rear-three-quarter", "julia-rear"],
                      "expressions": ["neutral", "concerned", "surprised",
                                      "speaking", "tense"],
                      "motions": ["idle", "walk", "step_back", "turn"]},
            "maya": {"views": ["maya-front"], "motions": ["idle", "walk",
                                                           "step_back"]},
        },
        "compositions": {
            "over_shoulder": {
                "foreground_view": "julia-rear",
                "background_view": "volker-front",
                "status": "qualified",
                "evidence": "clips/corridor-ots.mp4",
            },
            "wide_two_shot": {
                "status": "qualified",
                "evidence": "clips/corridor-restaged-s8.mp4",
                "note": "cut-based restaging; no true lateral step",
            },
        },
        "action_kinds": ["walk", "turn", "look", "reach", "pickup", "release",
                         "transfer", "reaction", "step_back", "restage_cut",
                         "set_view"],
        "unsupported_action_kinds": ["step_lateral"],
        "views_supported": sorted(SUPPORTED_VIEWS),
        "available_views": available,
        "unsupported": [
            "continuous 3D rotation",
            "true lateral stepping / hip abduction",
            "step_lateral as physical movement",
            "profile view (not qualified)",
            "face expression on rear views",
            "physical collision",
        ],
    }
    # Valid director instructions.
    valid = [
        {"kind": "set_view", "actor": "julia", "view": "rear",
         "resolved": "julia-rear", "execution": "corridor-ots foreground"},
        {"kind": "set_view", "actor": "volker", "view": "front",
         "resolved": "volker-front", "execution": "corridor-ots background"},
        {"kind": "step_back", "actor": "maya", "distance": 0.05,
         "resolved": "simulate_walk(direction=-1)", "execution": "retreat clip"},
        {"kind": "restage_cut", "actor": "julia",
         "position": [0.566, 0.0, 0.9],
         "resolved": "cut-based restaging", "execution": "restaged s8"},
    ]
    invalid = [
        {"kind": "set_view", "actor": "julia", "view": "profile",
         "reason": "view not qualified"},
        {"kind": "set_view", "actor": "maya", "view": "rear",
         "reason": "actor has no rear view"},
        {"kind": "step_lateral", "actor": "julia", "distance": 0.04,
         "reason": "true lateral stepping is unsupported; use restage_cut"},
        {"kind": "reverse_walk", "actor": "julia",
         "reason": "unsupported action kind; use step_back"},
    ]

    def resolve(item: dict) -> tuple[bool, str]:
        try:
            directive = ActionDirective.model_validate(
                {key: value for key, value in item.items()
                 if key not in ("reason", "resolved", "execution")})
        except ValidationError as exc:
            return False, f"schema: {exc.errors()[0]['msg']}"
        actor = directive.actor
        if directive.kind == "set_view":
            allowed = available.get(actor, [])
            if actor == "maya":
                allowed = ["maya-front"]
            view_id = f"{actor}-{directive.view}"
            if view_id not in allowed:
                return False, f"view {directive.view!r} unavailable for {actor}"
        if directive.kind == "step_lateral":
            return False, "true lateral stepping unsupported; use restage_cut"
        return True, "resolved"

    validations = []
    for item in valid:
        accepted, reason = resolve(item)
        validations.append({"instruction": item, "accepted": accepted,
                            "reason": reason})
    for item in invalid:
        accepted, reason = resolve(item)
        validations.append({"instruction": item, "accepted": accepted,
                            "reason": reason})
    # Director proposal view validation.
    narrative = NarrativeExport.model_validate({
        "schema_version": "0.2", "production_id": "vm01-director",
        "title": "VM-01 director seam",
        "characters": [{"id": "julia", "name": "Julia"},
                       {"id": "volker", "name": "Volker"}],
        "scenes": [{"id": "corridor", "beats": [
            {"id": "d1", "kind": "action", "hold_s": 1.0,
             "summary": "select rear view",
             "action": {"kind": "set_view", "actor": "julia",
                        "view": "rear"}},
            {"id": "d2", "kind": "action", "hold_s": 1.0,
             "summary": "step back",
             "action": {"kind": "step_back", "actor": "volker",
                        "distance": 0.04}},
        ]}],
    })
    proposal = DirectorProposal.model_validate({
        "version": "0.1", "shot_groups": [["d1"], ["d2"]],
        "camera_by_beat": {"d1": "static", "d2": "static"},
        "motion_by_beat": {"d1": "set_view", "d2": "step_back"},
        "view_by_beat": {"d1": "rear"},
    })
    proposal_validation = validate_director_proposal(narrative, proposal)
    record = {
        **capabilities,
        "valid_instructions": valid,
        "invalid_instructions": invalid,
        "validation": validations,
        "director_proposal": proposal_validation.model_dump(),
        "status": "PASS" if proposal_validation.accepted else "PARTIAL",
    }
    (VM / "director-capabilities.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": record["status"],
                      "valid": len(valid), "invalid": len(invalid),
                      "proposal_accepted": proposal_validation.accepted},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
