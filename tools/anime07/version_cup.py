"""ANIME-07: asset versioning demo (cup@v1 untouched, cup@v2 preview).

Adds cup@v2 (blue ceramic fixture) to the catalogue, builds a v2 scene from
the existing interaction structure, and verifies v1 remains valid.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest  # noqa: E402
from video_runtime.library import (  # noqa: E402
    AssetEntry, AssetKind, Catalogue, load_catalogue, save_catalogue)

CAT = REPO / "tools/anime07/library/catalogue.json"
cat = load_catalogue(CAT)
if not any(e.id == "cup" and e.version == "v2" for e in cat.entries):
    cat.entries.append(AssetEntry(
        id="cup", version="v2", kind=AssetKind.PROP,
        inline={"fixture": "fixture:cup_blue"},
        tags=["ceramic", "grasp", "blue"], provenance={
            "source": "owned fixture variant", "license": "owned"},
        notes="ANIME-07 versioning demo; v1 still points at fixture:cup"))
    save_catalogue(cat, CAT)
print("catalogue cup versions:",
      sorted(e.version for e in cat.entries if e.id == "cup"))

base = json.loads((REPO / "tools/anime05/manifests/shot_b1_w2.json").read_text())
d = copy.deepcopy(base)
d["id"] = "shot-b1w2-cupv2"
d["output"].update({"width": 640, "height": 360, "frames": 48, "samples": 8})
for p in d["world"]["props"]:
    if p["id"] == "cup":
        p["version"] = "v2"
        p["fixture"] = "fixture:cup_blue"
for inst in d["world"]["environment"]["instances"]:
    if inst["instance_id"] == "cup-1":
        inst["prop_ref"] = "cup@v2"
m = ShotManifest.model_validate(d)
out = REPO / "tools/anime07/manifests/shot_cupv2.json"
save_manifest(m, out)
print("v2 manifest:", out)

v1 = load_manifest(REPO / "tools/anime05/manifests/shot_b1_w2.json")
print("v1 still validates:", v1.world.environment.ref,
      [p.ref for p in v1.world.props if p.id == "cup"])
