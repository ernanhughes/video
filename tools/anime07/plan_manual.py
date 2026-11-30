"""ANIME-07 Arm A: prepare the same scene by ordinary manifest authoring.

No catalogue, no recipes, no knowledge lookup: every value is written out
literally. This represents the pre-library workflow.
"""
from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import ShotManifest, save_manifest  # noqa: E402

NARRATIVE = ("Aria walks through the cafe at dusk, then picks up a book "
             "and places it across the desk.")
OUT = REPO / "tools/anime07/manifests"


def leaf_count(node) -> int:
    if isinstance(node, dict):
        return sum(leaf_count(v) for v in node.values())
    if isinstance(node, list):
        return sum(leaf_count(v) for v in node)
    return 1


def main() -> int:
    t0 = time.time()
    dusk = json.loads((REPO / "tools/anime04/manifests/shot_w2_pickup.json").read_text())
    cafe = json.loads((REPO / "tools/anime04/manifests/shot_w4_book.json").read_text())

    # Walk shot: hand-author every field (no recipe, no catalogue).
    w = copy.deepcopy(dusk)
    w["id"] = "shot-a-walk"
    w["scene_id"] = "cafe-dusk-walk"
    w["duration"] = 3.0
    w["camera"] = {"id": "camA-full", "position": [0.1, -4.9, 1.75],
                   "look_at": [0.0, -0.35, 0.92], "lens_mm": 50.0,
                   "movement": "static", "movement_params": {}}
    w["output"] = {"engine": "EEVEE", "fps": 24.0, "frames": 72,
                   "width": 1280, "height": 720, "samples": 16}
    w["metadata"] = {"narrative": NARRATIVE, "prepared": "manual"}
    w["world"]["environment"]["id"] = "cafe-dusk"
    w["world"]["environment"]["lighting"] = {
        "preset": "street-dusk", "sun_energy": 1.6, "fill_energy": 60.0,
        "world_color": [0.34, 0.31, 0.44]}
    w["world"]["attachments"] = []
    w["world"]["reach"] = None

    # Book shot: same, from the W4 structure.
    b = copy.deepcopy(cafe)
    b["id"] = "shot-a-book"
    b["scene_id"] = "cafe-book-carry"
    b["duration"] = 4.0
    b["camera"] = {"id": "camA-mid", "position": [0.1, -4.2, 1.7],
                   "look_at": [0.0, -0.4, 0.85], "lens_mm": 50.0,
                   "movement": "static", "movement_params": {}}
    b["output"] = {"engine": "EEVEE", "fps": 24.0, "frames": 96,
                   "width": 1280, "height": 720, "samples": 16}
    b["metadata"] = {"narrative": NARRATIVE, "prepared": "manual",
                     "sequence": "after dusk walk"}

    OUT.mkdir(parents=True, exist_ok=True)
    leaves = 0
    for name, d in (("shot_a_walk", w), ("shot_a_book", b)):
        m = ShotManifest.model_validate(d)
        save_manifest(m, OUT / f"{name}.json")
        leaves += leaf_count(json.loads(m.model_dump_json()))
        print("wrote", name, m.id)
    elapsed = time.time() - t0
    record = {
        "method": "manual",
        "narrative": NARRATIVE,
        "prep_script_s": round(elapsed, 3),
        "assets_reused": [],
        "n_assets_reused": 0,
        "manifest_leaf_fields": leaves,
        "files_authored": 1,
        "shots": ["shot_a_walk", "shot_a_book"],
        "note": "authoring proxy: 2 manifests copied and fully re-specified",
    }
    (OUT / "ab_method_a.json").write_text(json.dumps(record, indent=2))
    print("METHOD_A_DONE", json.dumps(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
