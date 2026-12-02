"""ANIME-08: build the film's shot manifests from the library (editable)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import save_manifest  # noqa: E402
from video_runtime.library import load_catalogue, materialize  # noqa: E402

CAT = REPO / "tools/anime07/library/catalogue.json"
OUT = REPO / "tools/anime08/manifests"
OUT.mkdir(parents=True, exist_ok=True)
cat = load_catalogue(CAT)
problems = cat.verify(CAT)
if problems:
    print("LIBRARY_PROBLEMS", problems)
    raise SystemExit(2)

SHOTS = [
    # (file, recipe, scene, duration, env, note)
    ("shot_f02_establish", "walk-establish", "arrival", 4.0, "cafe-dusk",
     "Act I: Aria crosses the evening cafe"),
    ("shot_f03_book", "book-detail", "book-detail", 3.0, "cafe-dusk",
     "Act I: the forgotten book on the desk"),
    ("shot_f04_approach", "walk-establish", "approach", 3.0, "cafe-dusk",
     "Act II: Aria approaches the table"),
    ("shot_f05_pickup", "interaction-window", "pickup", 5.0, "cafe-dusk",
     "Act II: she lifts the book and places it by the window"),
    ("shot_f06_placed", "book-detail", "book-placed", 3.0, "cafe-placed-dusk",
     "Act III: the book beside the window light"),
    ("shot_f07_settle", "room-settle", "settle", 4.0, "cafe-placed-dusk",
     "Act III: evening settles over the room"),
    ("shot_f08_close", "walk-establish", "closing-walk", 4.0, "cafe-dusk",
     "Act III: Aria leaves; the room holds"),
]

spec = {"title": "The Forgotten Book", "fps": 24, "resolution": [1280, 720],
        "shots": []}
for name, recipe, scene, dur, env, note in SHOTS:
    slots = {"motion": "walk-sands", "environment": env, "costume": "casual"}
    m = materialize(cat, recipe, scene_id=scene, slots=slots)
    d = json.loads(m.model_dump_json())
    d["id"] = name
    d["scene_id"] = scene
    d["duration"] = dur
    d["output"]["frames"] = int(round(dur * 24))
    if name in {"shot_f02_establish", "shot_f05_pickup"}:
        d["output"]["passes"] = ["mask"]  # enable matte-based checks
    d["metadata"].update({
        "film": "The Forgotten Book",
        "act": note.split(":")[0],
        "purpose": note.split(": ", 1)[-1],
    })
    from video_runtime.cinematic import ShotManifest
    m = ShotManifest.model_validate(d)
    save_manifest(m, OUT / f"{name}.json")
    spec["shots"].append({"id": name, "recipe": recipe, "scene": scene,
                          "duration_s": dur, "frames": m.output.frames,
                          "environment": env, "purpose": note,
                          "character": m.character is not None})
    print(name, recipe, m.output.frames, "f", env,
          "character" if m.character else "no-character")
(OUT / "film_spec.json").write_text(json.dumps(spec, indent=2))
print("FILM_SPEC_DONE", len(SHOTS), "shots", sum(s["duration_s"] for s in spec["shots"]), "s")
