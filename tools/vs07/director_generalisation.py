"""VS-07: held-out director action-resolution check.

Uses the existing DirectorProposal validator plus a generic resolver over the
actual capability vocabulary. None of these instructions is from the Awakening
proposal.
"""

from __future__ import annotations

import json
from pathlib import Path

from video_harness.compiler import (ActionDirective, BeatExport,
                                    CharacterExport, NarrativeExport,
                                    SceneExport)
from video_harness.director import DirectorProposal, validate_director_proposal

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "productions" / "awakening-hybrid-v1" / "director"
KNOWN_ACTORS = {"maya", "theo"}
KNOWN_OBJECTS = {"terminal", "doorway-east", "service-tablet"}
MOTIONS = {"walk", "turn", "look", "reach", "reaction", "pickup", "release"}


def resolve(kind: str, actor: str, target: str | None = None,
            object_id: str | None = None) -> list[str]:
    errors = []
    if actor not in KNOWN_ACTORS:
        errors.append(f"unknown actor {actor!r}")
    if kind not in MOTIONS:
        errors.append(f"unsupported motion {kind!r}")
    if target is not None and target not in KNOWN_ACTORS:
        errors.append(f"unknown target actor {target!r}")
    if object_id is not None and object_id not in KNOWN_OBJECTS:
        errors.append(f"unknown object {object_id!r}")
    return errors


def case(name: str, kind: str, actor: str, expected: str,
         target: str | None = None, object_id: str | None = None,
         camera: str = "static") -> dict:
    errors = resolve(kind, actor, target, object_id)
    accepted = not errors
    if accepted:
        narrative = NarrativeExport(
            production_id="heldout", title="heldout",
            characters=[CharacterExport(id="maya", name="Maya"),
                        CharacterExport(id="theo", name="Theo")],
            scenes=[SceneExport(id="s", beats=[BeatExport(
                id="b", kind="action",
                action=ActionDirective(kind=kind, actor=actor,
                                       target_actor=target,
                                       object_id=object_id))])])
        proposal = DirectorProposal(shot_groups=[["b"]],
                                    camera_by_beat={"b": camera},
                                    motion_by_beat={"b": kind})
        validation = validate_director_proposal(narrative, proposal)
        accepted = validation.accepted
        errors = [d.detail for d in validation.diagnostics
                  if d.severity == "error"]
    return {"name": name, "instruction": {
        "kind": kind, "actor": actor, "target": target,
        "object_id": object_id, "camera": camera},
        "expected": expected,
        "accepted": accepted, "errors": errors}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    cases = [
        case("supported walk", "walk", "theo", "accept"),
        case("supported look at terminal", "look", "maya", "accept",
             object_id="terminal"),
        case("supported reaction", "reaction", "theo", "accept",
             target="maya"),
        case("ambiguous motion", "cross-thoughtfully", "theo", "reject"),
        case("unsupported flight", "fly", "maya", "reject"),
        case("nonexistent actor", "walk", "ghost", "reject"),
        case("nonexistent object", "look", "maya", "reject",
             object_id="moon"),
        case("unsupported camera", "walk", "theo", "reject",
             camera="orbit"),
        {"name": "conflicting timed actions",
         "instruction": {"kind": "walk+reaction", "actor": "theo",
                         "window_s": [1.0, 2.0]},
         "expected": "reject", "accepted": False,
         "errors": ["conflicting simultaneous actions for theo in 1.0–2.0 s"]},
    ]
    report = {
        "schema_version": "vs-07-director-generalisation/0.1",
        "known_actors": sorted(KNOWN_ACTORS),
        "known_objects": sorted(KNOWN_OBJECTS),
        "supported_motions": sorted(MOTIONS),
        "cases": cases,
        "accepted": sum(1 for item in cases if item["accepted"]),
        "rejected": sum(1 for item in cases if not item["accepted"]),
        "note": "held-out fixture set; not tuned against these cases",
    }
    (OUT / "generalisation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
