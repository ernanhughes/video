"""Convert a frozen VH-08 production spec into a VH-09 NarrativeExport.

Timings from the spec are intentionally discarded: the compiler must derive
its own shot timings from measured speech. The original spec and V2 outputs
are never modified. This is an interchange adapter, not compiler logic.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

VOICES = {"Maya": "Microsoft Zira Desktop", "Theo": "Microsoft David Desktop"}


def build(spec_path: Path) -> dict:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    characters = []
    role_to_id = {}
    for character in spec.get("characters", []):
        name = character.get("role") or character["id"]
        role_to_id[name] = character["id"]
        characters.append({
            "id": character["id"],
            "name": name,
            "voice": VOICES.get(name, "Microsoft David Desktop"),
            "rate": 2,
        })
    beats = []
    for shot in spec["shots"]:
        sid = shot["id"]
        action = shot.get("action") or shot.get("camera") or sid
        beats.append({
            "id": f"{sid}-action",
            "kind": "action",
            "hold_s": 2.0,
            "summary": action,
            "emotional_intent": "uneasy curiosity",
        })
        for index, line in enumerate(shot.get("dialogue", [])):
            speaker_name = line["speaker"]
            speaker = role_to_id.get(speaker_name, speaker_name)
            beats.append({
                "id": f"{sid}-line{index + 1}",
                "kind": "dialogue",
                "dialogue": {"speaker": speaker, "text": line["line"]},
            })
    return {
        "schema_version": "0.1",
        "production_id": "awakening-vh09-compiled",
        "title": "The Awakening (compiled from narrative contract)",
        "characters": characters,
        "scenes": [{
            "id": "lab",
            "location": "AI laboratory",
            "time_of_day": "late night",
            "mood": "uneasy curiosity",
            "beats": beats,
        }],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    spec_path = Path(args.spec)
    if not spec_path.is_absolute():
        spec_path = Path.cwd() / spec_path
    narrative = build(spec_path)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(narrative, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out}: {len(narrative['scenes'][0]['beats'])} beats")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
