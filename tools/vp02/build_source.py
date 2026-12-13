"""VP-02 source freeze: Latent, the kitchen 'One Good Day' scene."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
SOURCE = PROD / "source"
CLONE = Path(r"C:\Users\ernan\AppData\Local\Temp\opencode\fiction\latent")
BOOK = CLONE / "latent.md"

DIALOGUE = [
    ("d01", "sheila", "You’re up early.", "You're up early."),
    ("d02", "patrick", "I didn’t sleep.", "I didn't sleep."),
    ("d03", "sheila", "You never sleep.", "You never sleep."),
    ("d04", "patrick", "Less than usual.", "Less than usual."),
    ("d05", "sheila", "That sentence is trying too hard to be normal.",
     "That sentence is trying too hard to be normal."),
    ("d06", "sheila", "What are you doing?", "What are you doing?"),
    ("d07", "patrick", "I want one day.", "I want one day."),
    ("d08", "patrick", "You, me, the dogs. Food. Rain. Bad coffee. Something stupid.",
     "You, me, the dogs. Food. Rain. Bad coffee. Something stupid."),
    ("d09", "patrick", "One day where I stay in the day.",
     "One day where I stay in the day."),
    ("d10", "patrick", "I’m not promising tomorrow. I can’t. I’m asking for today.",
     "I'm not promising tomorrow. I can't. I'm asking for today."),
    ("d11", "patrick", "That seems unfair.", "That seems unfair."),
    ("d12", "sheila", "It’s my envelope.", "It's my envelope."),
    ("d13", "sheila", "Wash. You’re not having your one good day smelling like a haunted router.",
     "Wash. You're not having your one good day smelling like a haunted router."),
]

OMITTED = [
    "Patrick's interior monologue about the cold mark",
    "dog business and detailed room inventory",
    "walk along the canal after the kitchen scene",
    "later argument and Northstar plot",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    SOURCE.mkdir(parents=True, exist_ok=True)
    text = BOOK.read_text(encoding="utf-8")
    start = text.index("Patrick sat at the kitchen table in the dark")
    end = text.index("For the first hour it nearly worked")
    excerpt = text[start:end].rstrip() + "\n"
    (SOURCE / "latent-kitchen.md").write_text(excerpt, encoding="utf-8")
    commit = subprocess.run(["git", "-C", str(CLONE), "rev-parse", "HEAD"],
                            check=True, capture_output=True,
                            text=True).stdout.strip()
    record = {
        "schema_version": "vp-02-source/0.1",
        "book": "LATENT",
        "author": "Ernan Hughes",
        "source_repository": "https://github.com/ernanhughes/latent.git",
        "commit": commit,
        "book_sha256": sha(BOOK),
        "excerpt_sha256": sha(SOURCE / "latent-kitchen.md"),
        "passage": "kitchen / 'One Good Day' scene",
        "selected_lines": [
            {"id": did, "speaker": speaker, "source_text": source,
             "performance_text": spoken}
            for did, speaker, source, spoken in DIALOGUE
        ],
        "omitted": OMITTED,
        "adaptation": "selected dialogue retained; performance spelling "
                      "normalised for SAPI; interior monologue omitted; "
                      "the pen handoff is a cinematic adaptation of Sheila "
                      "writing and fixing the envelope to the fridge",
    }
    (SOURCE / "source.json").write_text(json.dumps(record, indent=2) + "\n",
                                        encoding="utf-8")
    beats = [
        {"id": "a01", "kind": "action", "hold_s": 5.0,
         "summary": "Patrick sits alone at the dark kitchen table",
         "emotional_intent": "dread held under ordinary routine",
         "action": {"kind": "look", "actor": "patrick",
                    "target_actor": "patrick", "label": "looks at the table"}},
        {"id": "a02", "kind": "action", "hold_s": 4.0,
         "summary": "Sheila enters with two leads and a paper bag",
         "emotional_intent": "the outside world arriving",
         "action": {"kind": "walk", "actor": "sheila", "distance": 0.18,
                    "label": "enters the kitchen"}},
    ]
    dialogue = {did: (speaker, spoken) for did, speaker, _source, spoken
                in DIALOGUE}
    for did in ("d01", "d02", "d03", "d04", "d05"):
        speaker, spoken = dialogue[did]
        beats.append({"id": did, "kind": "dialogue",
                      "dialogue": {"speaker": speaker, "text": spoken},
                      "emotional_intent": "source-grounded kitchen exchange"})
    beats.append(
        {"id": "a03", "kind": "action", "hold_s": 3.0,
         "summary": "Sheila puts the bag down and unwinds the leads",
         "emotional_intent": "settling into the room",
         "action": {"kind": "release", "actor": "sheila",
                    "object_id": "paper-bag", "surface": "counter",
                    "position": [0.66, 0.0, 0.9],
                    "label": "puts the bag on the counter"}})
    for did in ("d06", "d07", "d08", "d09", "d10"):
        speaker, spoken = dialogue[did]
        beats.append({"id": did, "kind": "dialogue",
                      "dialogue": {"speaker": speaker, "text": spoken},
                      "emotional_intent": "source-grounded kitchen exchange"})
    beats += [
        {"id": "a04a", "kind": "action", "hold_s": 2.0,
         "summary": "Sheila takes the envelope from the counter",
         "emotional_intent": "taking charge of the ordinary object",
         "action": {"kind": "pickup", "actor": "sheila",
                    "object_id": "envelope", "label": "picks up the envelope"}},
        {"id": "a04b", "kind": "action", "hold_s": 3.0,
         "summary": "Sheila hands Patrick the pen",
         "emotional_intent": "inviting him into the ritual",
         "action": {"kind": "transfer", "actor": "sheila",
                    "target_actor": "patrick", "object_id": "pen",
                    "label": "hands Patrick the pen"}},
        {"id": "a04c", "kind": "action", "hold_s": 3.0,
         "summary": "Sheila fixes the envelope to the fridge",
         "emotional_intent": "a fence against the sea",
         "action": {"kind": "release", "actor": "sheila",
                    "object_id": "envelope", "surface": "fridge",
                    "position": [0.78, 0.0, 0.85],
                    "label": "fixes the envelope to the fridge"}},
        {"id": "a04d", "kind": "action", "hold_s": 2.0,
         "summary": "Patrick returns the pen",
         "emotional_intent": "the ritual is shared",
         "action": {"kind": "transfer", "actor": "patrick",
                    "target_actor": "sheila", "object_id": "pen",
                    "label": "returns the pen"}},
    ]
    for did in ("d11", "d12", "d13"):
        speaker, spoken = dialogue[did]
        beats.append({"id": did, "kind": "dialogue",
                      "dialogue": {"speaker": speaker, "text": spoken},
                      "emotional_intent": "source-grounded kitchen exchange"})
    beats += [
        {"id": "a05", "kind": "action", "hold_s": 3.0,
         "summary": "Patrick laughs once; Sheila looks away",
         "emotional_intent": "relief that must not be frightened off",
         "action": {"kind": "reaction", "actor": "patrick",
                    "label": "laughs once"}},
        {"id": "a06", "kind": "action", "hold_s": 4.0,
         "summary": "The envelope stays on the fridge under the sheep magnet",
         "emotional_intent": "one ordinary day made visible",
         "action": {"kind": "look", "actor": "sheila",
                    "object_id": "envelope", "label": "looks at the envelope"}},
    ]
    narrative = {
        "schema_version": "0.2",
        "production_id": "vp-02-one-good-day",
        "title": "One Good Day",
        "characters": [
            {"id": "patrick", "name": "Patrick Callaghan",
             "voice": "Microsoft David Desktop", "rate": 0,
             "color": "#5a6470"},
            {"id": "sheila", "name": "Sheila Murphy",
             "voice": "Microsoft Zira Desktop", "rate": 1,
             "color": "#8a5a4a"},
        ],
        "scenes": [{
            "id": "kitchen",
            "location": "Patrick's kitchen, pre-dawn rain",
            "time_of_day": "pre-dawn",
            "mood": "tired hope under dread",
            "props": [
                {"id": "envelope", "label": "old bill envelope",
                 "color": "#d8c89a", "initial_surface": "counter"},
                {"id": "pen", "label": "pen", "color": "#2f3a44",
                 "initial_holder": "sheila"},
                {"id": "paper-bag", "label": "paper bag",
                 "color": "#b38b5a", "initial_holder": "sheila"},
            ],
            "beats": beats,
        }],
    }
    (PROD / "narrative.json").write_text(json.dumps(narrative, indent=2) +
                                         "\n", encoding="utf-8")
    print(json.dumps({"commit": commit, "book": record["book_sha256"],
                      "excerpt": record["excerpt_sha256"],
                      "lines": len(DIALOGUE)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
