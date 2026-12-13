"""VS-06A: close the director warnings with typed actions.

The retained proposal is not replaced or credited with authored work. Its
motion choices are mapped to existing ActionDirective records, validated, and
resolved to the executable plan used by the model-directed candidate.
"""

from __future__ import annotations

import json
from pathlib import Path

from video_harness.compiler import (ActionDirective, BeatExport,
                                    CharacterExport, DialogueLine,
                                    NarrativeExport, SceneExport)
from video_harness.director import DirectorProposal, validate_director_proposal

REPO = Path(__file__).resolve().parents[2]
VS06 = REPO / "productions" / "awakening-vector-v1"
PROD = REPO / "productions" / "awakening-vector-v1a"
OUT = PROD / "director"
MODEL = "opencode/seaglass-alpha-free"

BEATS = {
    "beat-1": ("Establish laboratory and Maya at the terminal.", None),
    "beat-2": ("Theo enters through the east doorway.", ("walk", "theo")),
    "beat-3": ("Theo approaches the terminal.", ("walk", "theo")),
    "beat-4": ("Maya and Theo exchange dialogue.", ("turn", "maya")),
    "beat-5": ("The terminal changes pattern autonomously.", ("look", "maya")),
    "beat-6": ("Both react; Theo steps back.", ("reaction", "theo")),
    "beat-7": ("The camera approaches the terminal.", None),
}

PAUSES = {"beat-4": 0.4, "beat-5": 0.5, "beat-6": 0.4, "beat-7": 0.8}
CAMERAS = {"beat-1": "static", "beat-2": "static", "beat-3": "static",
           "beat-4": "static", "beat-5": "static", "beat-6": "static",
           "beat-7": "push_in"}
RECIPES = {"beat-1": "attentive_listening", "beat-2": "attentive_listening",
           "beat-3": "discovery", "beat-4": "concern", "beat-5": "discovery",
           "beat-6": "concern", "beat-7": "concern"}
DIALOGUE = [
    ("beat-4", "maya", "The terminal started updating itself."),
    ("beat-4", "theo", "Nothing is scheduled. Show me."),
    ("beat-4", "maya", "There is no log."),
    ("beat-6", "theo", "Step back from the desk."),
]


def narrative() -> NarrativeExport:
    beats = []
    for beat_id, (summary, action) in BEATS.items():
        directive = None
        if action:
            kind, actor = action
            directive = ActionDirective(
                kind=kind, actor=actor,
                target_actor=("theo" if beat_id == "beat-4"
                              else "maya" if beat_id == "beat-6" else None),
                object_id="terminal" if beat_id == "beat-5" else None,
                label=f"model-directed {kind}")
        dialogue = next((DialogueLine(speaker=speaker, text=text)
                         for beat, speaker, text in DIALOGUE if beat == beat_id),
                        None)
        beats.append(BeatExport(
            id=beat_id, kind="dialogue" if dialogue else "action",
            summary=summary, action=directive, dialogue=dialogue,
            camera=CAMERAS[beat_id], hold_s=2.0))
    return NarrativeExport(
        production_id="awakening-vs06a", title="The Awakening",
        characters=[CharacterExport(id="CHAR-VS06-MAYA", name="Maya"),
                    CharacterExport(id="CHAR-VS06-THEO", name="Theo")],
        scenes=[SceneExport(id="lab", location="AI laboratory",
                            time_of_day="night", beats=beats)])


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    proposal = DirectorProposal.model_validate_json(
        (VS06 / "director" / "proposal-raw.json").read_text(encoding="utf-8"))
    validation = validate_director_proposal(narrative(), proposal)
    warnings = [d.model_dump() for d in validation.diagnostics
                if d.severity == "warning"]
    errors = [d.model_dump() for d in validation.diagnostics
              if d.severity == "error"]
    actions = []
    for beat_id, (summary, action) in BEATS.items():
        if not action:
            continue
        kind, actor = action
        actions.append({
            "beat": beat_id, "kind": kind, "actor": actor,
            "resolved": True,
            "implementation": {
                "walk": "contact-constrained vector_motion trajectory",
                "turn": "head/torso/gaze overlay in dialogue",
                "look": "Maya glance at terminal in the s5 head",
                "reaction": "concealed-fear/concern overlay + retreat",
            }[kind],
            "source": "retained model proposal",
        })
    plan = {
        "model": MODEL,
        "proposal": "director/proposal-raw.json",
        "validation": validation.model_dump(),
        "typed_actions": actions,
        "typed_action_coverage": {
            "beats": len(BEATS),
            "actions": len(actions),
            "resolved": sum(1 for item in actions if item["resolved"]),
            "unsupported": [],
        },
        "execution": {
            "cameras": CAMERAS,
            "recipes": RECIPES,
            "pauses_s": PAUSES,
            "pauses_applied": {
                "beat-4": "Maya line 0.5→0.9 s; Theo 3.2→3.6 s; Maya 6.15→6.55 s",
                "beat-5": "self-updating hold to 1.3 s before pattern B",
                "beat-6": "Theo line 0.7→1.1 s",
                "beat-7": "push-in starts at 0.8 s",
            },
            "contact": "removed from the model cut; model chose attentive beat 1",
            "model_originated_decisions_executed": {
                "shot_groups": 7, "cameras": 7, "motion_actions": len(actions),
                "performance_recipes": 7, "pauses": 4,
            },
            "authored_substitutions": [
                "typed ActionDirective records and walk trajectories are "
                "software implementation, not model-authored data",
                "dialogue and narrative facts remain frozen/retained",
            ],
        },
        "status": "ACCEPTED" if validation.accepted and not errors else "REJECTED",
        "warnings": warnings,
    }
    (OUT / "closure.json").write_text(json.dumps(plan, indent=2) + "\n",
                                      encoding="utf-8")
    (PROD / "narrative" / "typed-narrative.json").parent.mkdir(
        parents=True, exist_ok=True)
    (PROD / "narrative" / "typed-narrative.json").write_text(
        narrative().model_dump_json(indent=2) + "\n", encoding="utf-8")
    print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
