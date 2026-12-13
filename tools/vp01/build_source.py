"""VP-01 source freeze: Techno Prophet chapter 8 corridor excerpt.

The canonical Writer project root (C:\\books\\techno-prophet) is absent on this
machine, so the public book repository is cloned at a pinned commit and the
selected chapter is retained verbatim.  The production uses only the selected
corridor excerpt; omissions are recorded rather than hidden.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
SOURCE = PROD / "source"
CLONE = Path(r"C:\Users\ernan\AppData\Local\Temp\opencode\techno-prophet")
CHAPTER = CLONE / "chapters" / "08-the-lecture.md"

DIALOGUE = [
    ("d01", "volker", "If he is right, what is the limiting factor?", 171),
    ("d02", "julia", "To demonstrate the loop? Almost nothing. A laptop. A small model. A toy environment.", 181),
    ("d03", "volker", "To make it matter?", 183),
    ("d04", "julia", "Compute helps. But compute is not the dangerous part.", 187),
    ("d05", "volker", "What is?", 191),
    ("d06", "julia", "Contact.", 193),
    ("d07", "julia", "Feedback from real systems. Real failures. Real consequences. Without that, it remains a loop on a board. With it, the system can adapt to the world.", 197),
    ("d08", "julia", "It has to touch the world.", 203),
    ("d09", "volker", "Sultan is not the threat. He is a transmission point.", 263),
    ("d10", "volker", "We deny contact.", 289),
    ("d11", "julia", "What about Sultan?", 307),
    ("d12", "volker", "Do not touch the man directly. Make the work unsafe to stand beside.", 313),
    ("d13", "julia", "His students?", 333),
    ("d14", "volker", "They will learn what serious institutions reward.", 337),
    ("d15", "volker", "Your role is not advocacy. It is interpretation.", 351),
]

SOURCE_RANGES = {
    "d09": [263, 271],
    "d12": [313, 319],
}

OMITTED = [
    "hardware-scale exchange (lines 213-241)",
    "update-path exchange (lines 251-255)",
    "academic-containment exchange (lines 277-287)",
    "Julia's interior policy catalogue (lines 291-305)",
    "Julia's interpretation of the cage (lines 321-347)",
    "carriage scene (lines 355-359)",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    SOURCE.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "-C", str(CLONE), "rev-parse", "HEAD"],
                            check=True, capture_output=True, text=True).stdout.strip()
    text = CHAPTER.read_text(encoding="utf-8")
    start = text.index("In the corridor")
    end = text.index("The drive back")
    section = text[start:end].rstrip() + "\n"
    (SOURCE / "techno-prophet-ch08-corridor.md").write_text(section,
                                                             encoding="utf-8")
    (SOURCE / "techno-prophet-ch08-full.md").write_text(text, encoding="utf-8")
    source_record = {
        "schema_version": "vp-01-source/0.1",
        "book": "Techno Prophet",
        "author": "Ernan Hughes",
        "chapter": "08-the-lecture",
        "chapter_title": "The Lecture",
        "repository": "https://github.com/ernanhughes/techno-prophet.git",
        "commit": commit,
        "chapter_sha256": sha(CHAPTER),
        "corridor_sha256": sha(SOURCE / "techno-prophet-ch08-corridor.md"),
        "selected_lines": [{"id": did, "speaker": speaker, "text": quote,
                            "source_line": line,
                            "source_lines": SOURCE_RANGES.get(did, [line]),
                            "combined": did in SOURCE_RANGES}
                           for did, speaker, quote, line in DIALOGUE],
        "omitted": OMITTED,
        "provenance_note": "canonical local Writer project path was absent; "
                           "the public repository at the pinned commit is the "
                           "authoritative available source",
        "adaptation": "selected dialogue retained verbatim; intervening "
                      "technical exchange omitted; no new dialogue invented",
    }
    (SOURCE / "source.json").write_text(json.dumps(source_record, indent=2) +
                                        "\n", encoding="utf-8")

    beats = [
        {"id": "a01", "kind": "action", "hold_s": 4.0,
         "summary": "Volker and Julia enter the corridor and cross toward the window",
         "emotional_intent": "professional composure after public performance",
         "action": {"kind": "walk", "actor": "volker", "distance": 0.24,
                    "label": "crosses the corridor"}},
        {"id": "a02", "kind": "action", "hold_s": 2.5,
         "summary": "Volker stops at the window; Julia stops a half-step behind",
         "emotional_intent": "the room is no longer public",
         "action": {"kind": "turn", "actor": "volker",
                    "label": "turns from the lecture hall"}},
    ]
    for did, speaker, quote, _line in DIALOGUE:
        beats.append({"id": did, "kind": "dialogue",
                      "dialogue": {"speaker": speaker, "text": quote},
                      "emotional_intent": "source-grounded exchange"})
    beats += [
        {"id": "a03", "kind": "action", "hold_s": 3.0,
         "summary": "Julia remains at the window as Volker walks away",
         "emotional_intent": "complicity understood too late",
         "action": {"kind": "reaction", "actor": "julia",
                    "label": "does not follow"}},
    ]
    narrative = {
        "schema_version": "0.2",
        "production_id": "vp-01-corridor",
        "title": "The Corridor",
        "characters": [
            {"id": "julia", "name": "Julia Chen",
             "voice": "Microsoft Zira Desktop", "rate": 1,
             "color": "#8c5a4a"},
            {"id": "volker", "name": "Victor Volker",
             "voice": "Microsoft David Desktop", "rate": 0,
             "color": "#4d5866"},
        ],
        "scenes": [{
            "id": "corridor",
            "location": "University corridor outside the lecture hall",
            "time_of_day": "late afternoon",
            "mood": "controlled unease",
            "props": [{"id": "notebook", "label": "Julia's notebook",
                       "color": "#b89a6a", "initial_holder": "julia"}],
            "beats": beats,
        }],
    }
    (PROD / "narrative.json").write_text(json.dumps(narrative, indent=2) +
                                         "\n", encoding="utf-8")
    print(json.dumps({"commit": commit, "chapter": sha(CHAPTER),
                      "corridor": sha(SOURCE / "techno-prophet-ch08-corridor.md"),
                      "dialogue_lines": len(DIALOGUE)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
