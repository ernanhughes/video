"""ANIME-07: build the production library (assets, recipes, knowledge).

Promotes durable assets into assets/ (anim JSON, rig, thumbnails), records
third-party GLBs by path+sha (not copied), and writes the catalogue.
Deterministic; re-runnable.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.library import (  # noqa: E402
    AssetEntry,
    AssetKind,
    Catalogue,
    KnowledgeEntry,
    Recipe,
    save_catalogue,
)

ASSETS = REPO / "assets"
cat_path = REPO / "tools/anime07/library/catalogue.json"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def promote(src: Path, rel: str) -> tuple[str, str]:
    rel = "assets/" + rel
    dst = REPO / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or sha(src) != sha(dst):
        shutil.copyfile(src, dst)
    return rel, sha(dst)


B1W1 = json.loads((REPO / "tools/anime05/manifests/shot_b1_w1.json").read_text())
B1W2 = json.loads((REPO / "tools/anime05/manifests/shot_b1_w2.json").read_text())
W4 = json.loads((REPO / "tools/anime04/manifests/shot_w4_book.json").read_text())

anim_rel, anim_sha = promote(REPO / ".tools/anime03/walk-sands/anim_aria_72f.json",
                             "animation/walk-sands.v1.json")
rest_rel, rest_sha = promote(REPO / "tools/anime03/aria_rest.json",
                             "rigs/aria.v1.json")
thumbs = []
for src, rel in [
        (REPO / ".tools/anime05/b1mw1/shot_b1m_w1_contact.png", "thumbnails/cafe-walk.png"),
        (REPO / ".tools/anime05/b1mw2/shot_b1m_w2_contact.png", "thumbnails/cafe-interaction.png"),
        (REPO / ".tools/anime06/rev-w2/shot-b1rev-w2-framing_contact.png", "thumbnails/cafe-interaction-fixed.png"),
]:
    if src.exists():
        r, s = promote(src, rel)
        thumbs.append({"path": r, "sha256": s})

kenney = REPO / ".tools/anime04/assets-thirdparty/kenney"
glb_entries = []
for name, kind in [("desk.glb", "table"), ("chairModernCushion.glb", "chair"),
                   ("books.glb", "book"), ("wallWindow.glb", "wall"),
                   ("rugSquare.glb", "rug")]:
    p = kenney / name
    if p.exists():
        glb_entries.append((name, kind, sha(p)))

character = dict(B1W1["character"])
motion = dict(B1W1["motion"])
cafe_world = {"environment": B1W2["world"]["environment"],
              "props": B1W2["world"]["props"],
              "state": B1W2["world"]["state"]}
dusk_world = json.loads(json.dumps(cafe_world))
dusk_world["environment"]["id"] = "cafe-dusk"
dusk_world["environment"]["lighting"] = {
    "preset": "street-dusk", "sun_energy": 1.6, "fill_energy": 60.0,
    "world_color": [0.34, 0.31, 0.44]}
book_world = json.loads(json.dumps(cafe_world))
book_world["state"]["objects"]["book-1"]["position"] = [0.24, -0.41, 0.691]
book_world["state"]["objects"]["book-1"]["surface"] = "desk-1"

placed_world = json.loads(json.dumps(dusk_world))
placed_world["environment"]["id"] = "cafe-placed-dusk"
placed_world["state"]["objects"]["book-1"]["position"] = [0.55, -0.35, 0.691]
placed_world["state"]["objects"]["book-1"]["surface"] = "desk-1"
placed_world["environment"]["instances"] = [
    {**i, "position": [0.55, -0.35, 0.691]}
    if i["instance_id"] == "book-1" else i
    for i in placed_world["environment"]["instances"]]

cam_knowledge = {"position": [0.1, -4.9, 1.75], "look_at": [0, -0.35, 0.92],
                 "lens_mm": 50.0}

entries = [
    AssetEntry(id="aria", version="v1", kind=AssetKind.CHARACTER,
               inline={"character": character},
               tags=["protagonist", "anime", "female"],
               provenance={"source": "procedural", "license": "owned"},
               notes="persistent puppet, ANIME-02 identity"),
    AssetEntry(id="aria-rig", version="v1", kind=AssetKind.RIG, path=rest_rel,
               sha256=rest_sha, tags=["humanoid-12"],
               provenance={"source": "blender matrix_local dump", "license": "owned"}),
    AssetEntry(id="walk-sands", version="v1", kind=AssetKind.MOTION,
               path=anim_rel, sha256=anim_sha,
               inline={"motion": motion},
               tags=["walk", "locomotion", "stroll"],
               provenance={"source": "ANIME-03 retarget", "license": "derived, CC BY 3.0 subject"}),
    AssetEntry(id="casual", version="v1", kind=AssetKind.COSTUME,
               inline={"costume": "casual"}, tags=["day", "default"],
               provenance={"source": "puppet materials", "license": "owned"}),
    AssetEntry(id="winter", version="v1", kind=AssetKind.COSTUME,
               inline={"costume": "winter"}, tags=["cold", "variant"],
               provenance={"source": "puppet materials", "license": "owned"}),
    AssetEntry(id="cafe", version="v1", kind=AssetKind.ENVIRONMENT,
               inline={"environment": cafe_world["environment"],
                       "world": cafe_world},
               tags=["interior", "day", "desk", "window"],
               provenance={"source": "ANIME-04", "license": "CC0 Kenney + owned fixtures"}),
    AssetEntry(id="cafe-dusk", version="v1", kind=AssetKind.ENVIRONMENT,
               inline={"environment": dusk_world["environment"],
                       "world": dusk_world},
               tags=["interior", "dusk", "desk", "window"],
               provenance={"source": "ANIME-04/07", "license": "CC0 Kenney + owned fixtures"}),
    AssetEntry(id="cafe-placed-dusk", version="v1", kind=AssetKind.ENVIRONMENT,
               inline={"environment": placed_world["environment"],
                       "world": placed_world},
               tags=["interior", "dusk", "desk", "window", "book-placed"],
               provenance={"source": "ANIME-08", "license": "CC0 Kenney + owned fixtures"}),
    AssetEntry(id="cup", version="v2", kind=AssetKind.PROP,
               inline={"fixture": "fixture:cup_blue"},
               tags=["ceramic", "grasp", "blue"],
               provenance={"source": "owned fixture variant", "license": "owned"}),
    AssetEntry(id="cup", version="v1", kind=AssetKind.PROP,
               inline={"fixture": "fixture:cup", "tags": ["ceramic", "grasp"]},
               tags=["ceramic", "grasp"],
               provenance={"source": "owned fixture", "license": "owned"}),
    AssetEntry(id="book", version="v1", kind=AssetKind.PROP,
               inline={"source_file": "kenney/books.glb"},
               tags=["book", "grasp"],
               provenance={"source": "Kenney Furniture Kit", "license": "CC0-1.0"}),
]
for name, kind, digest in glb_entries:
    entries.append(AssetEntry(
        id=Path(name).stem, version="v1", kind=AssetKind.PROP,
        path=None, inline={"source_file": f"kenney/{name}", "sha256": digest},
        tags=[kind, "furniture", "cc0"],
        provenance={"source": "Kenney Furniture Kit (CC0)", "license": "CC0-1.0"}))

knowledge = [
    KnowledgeEntry(id="K-CAM-001",
                   claim="Full-body cafe mid-shot: camera ~4.9 m back, 1.75 m high, look-at z 0.92, 50 mm",
                   evidence=json.dumps(cam_knowledge), tags=["camera", "full_body", "cafe"],
                   confidence=0.7, stage="ANIME-06"),
    KnowledgeEntry(id="K-CAM-002",
                   claim="Close-up shots intentionally crop; do not apply full-body framing check",
                   evidence="ANIME-06 evaluator qualification S3", tags=["camera", "closeup", "framing"],
                   confidence=0.8, stage="ANIME-06"),
    KnowledgeEntry(id="K-STEP-001",
                   claim="Interaction shots need staged reach + explicit attach/release frames",
                   evidence="ANIME-04 W2/W4; ANIME-05 C arms dropped object state",
                   tags=["interaction", "grasp"], confidence=0.9, stage="ANIME-04/05"),
    KnowledgeEntry(id="K-LIGHT-001",
                   claim="Dusk = sun 1.6, fill 60, world (0.34,0.31,0.44); day = sun 3.5, fill 150",
                   evidence=json.dumps({"sun_energy": 1.6, "fill_energy": 60.0,
                                        "world_color": [0.34, 0.31, 0.44]}),
                   tags=["lighting", "dusk", "day"], confidence=0.8, stage="ANIME-05"),
    KnowledgeEntry(id="K-PROP-001",
                   claim="Book grasp point at (0.075, 0.047, 0.104) prop-local",
                   evidence="ANIME-04 asset measurement", tags=["prop", "book", "grasp"],
                   confidence=0.9, stage="ANIME-04"),
]

recipes = [
    Recipe(id="walk-establish", kind="walk",
           matches=["walk", "establish", "cross", "enter", "dusk"],
           requires=["motion", "environment"],
           knowledge=["K-CAM-001", "K-LIGHT-001"],
           template={
               "id": "shot-{scene}",
               "scene_id": "{scene}",
               "duration": 3.0,
               "camera": {"id": "camK-full", **cam_knowledge, "movement": "static",
                          "movement_params": {}},
               "lighting": {"preset": "day-soft", "sun_energy": 3.0,
                            "world_color": [0.62, 0.68, 0.78]},
               "output": {"engine": "EEVEE", "fps": 24, "frames": 72,
                          "width": 1280, "height": 720, "samples": 16},
               "world_ref": "{environment}@v1",
               "metadata": {"recipe": "walk-establish"},
           },
           provenance={"source": "ANIME-07", "license": "owned"}),
    Recipe(id="interaction-book", kind="interaction",
           matches=["book", "pick", "carry", "place", "interaction"],
           requires=["motion", "environment"],
           knowledge=["K-STEP-001", "K-PROP-001", "K-CAM-001"],
           template={
               "id": "shot-{scene}",
               "scene_id": "{scene}",
               "duration": 4.0,
               "camera": {"id": "camK-mid", "position": [0.1, -4.2, 1.7],
                          "look_at": [0, -0.4, 0.85], "lens_mm": 50.0,
                          "movement": "static", "movement_params": {}},
               "lighting": {"preset": "warm-day", "sun_energy": 3.5,
                            "fill_energy": 150.0, "world_color": [0.70, 0.68, 0.72]},
               "output": {"engine": "EEVEE", "fps": 24, "frames": 96,
                          "width": 1280, "height": 720, "samples": 16},
               "world_ref": "{environment}@v1",
               "metadata": {"recipe": "interaction-book"},
               "attachments": [{"prop_instance": "book-1", "bone": "forearm.R",
                                "attach_frame": 40, "release_frame": 75,
                                "release_position": [0.38, -0.41, 0.691]}],
               "reach": {"arm": "R", "target": [0.24, -0.41, 0.795],
                         "start_frame": 16, "hold_frame": 40,
                         "return_frame": 90,
                         "root_override": [0.3, 0.0, 0.0],
                         "label": "STAGED-PROCEDURAL-REACH"},
           },
           provenance={"source": "ANIME-07", "license": "owned"}),
]

# ANIME-08 film recipes -------------------------------------------------------
recipes += [
    Recipe(id="book-detail", kind="detail",
           matches=["detail", "book close", "forgotten book"],
           requires=["environment"], uses_character=False,
           knowledge=["K-LIGHT-001"],
           template={
               "id": "shot-{scene}", "scene_id": "{scene}", "duration": 3.0,
               "camera": {"id": "camK-detail", "position": [0.45, -2.35, 1.05],
                          "look_at": [0.35, -0.38, 0.70], "lens_mm": 60.0,
                          "movement": "static", "movement_params": {}},
               "output": {"engine": "EEVEE", "fps": 24, "frames": 72,
                          "width": 1280, "height": 720, "samples": 20},
               "world_ref": "{environment}@v1",
               "metadata": {"recipe": "book-detail"}},
           provenance={"source": "ANIME-08", "license": "owned"}),
    Recipe(id="room-settle", kind="detail",
           matches=["settle", "closing", "evening", "window"],
           requires=["environment"], uses_character=False,
           knowledge=["K-LIGHT-001"],
           template={
               "id": "shot-{scene}", "scene_id": "{scene}", "duration": 4.0,
               "camera": {"id": "camK-settle", "position": [1.9, -2.7, 1.55],
                          "look_at": [0.25, -0.25, 0.85], "lens_mm": 40.0,
                          "movement": "static", "movement_params": {}},
               "output": {"engine": "EEVEE", "fps": 24, "frames": 96,
                          "width": 1280, "height": 720, "samples": 20},
               "world_ref": "{environment}@v1",
               "metadata": {"recipe": "room-settle"}},
           provenance={"source": "ANIME-08", "license": "owned"}),
    Recipe(id="interaction-window", kind="interaction",
           matches=["place", "window", "carry"],
           requires=["motion", "environment"],
           knowledge=["K-STEP-001", "K-PROP-001", "K-CAM-001"],
           template={
               "id": "shot-{scene}", "scene_id": "{scene}", "duration": 5.0,
               "camera": {"id": "camK-place", "position": [0.1, -4.2, 1.7],
                          "look_at": [0.15, -0.4, 0.85], "lens_mm": 48.0,
                          "movement": "static", "movement_params": {}},
               "output": {"engine": "EEVEE", "fps": 24, "frames": 120,
                          "width": 1280, "height": 720, "samples": 16},
               "world_ref": "{environment}@v1",
               "metadata": {"recipe": "interaction-window"},
               "attachments": [{"prop_instance": "book-1",
                                "bone": "forearm.R", "attach_frame": 40,
                                "release_frame": 95,
                                "release_position": [0.55, -0.35, 0.691]}],
               "reach": {"arm": "R", "target": [0.24, -0.41, 0.795],
                         "start_frame": 16, "hold_frame": 40,
                         "return_frame": 110,
                         "root_override": [0.3, 0.0, 0.0],
                         "label": "STAGED-PROCEDURAL-REACH"}},
           provenance={"source": "ANIME-08", "license": "owned"}),
]

cat = Catalogue(root="../../..", entries=entries, recipes=recipes, knowledge=knowledge)
save_catalogue(cat, cat_path)
problems = cat.verify(cat_path)
print("catalogue:", cat_path)
print("entries:", len(entries), "recipes:", len(recipes), "knowledge:", len(knowledge))
print("integrity problems:", problems or "none")
print("promoted:", anim_rel, rest_rel, "thumbnails:", len(thumbs))
