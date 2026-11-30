"""ANIME-06: propose + materialize a focused revision of the flagged S2 crop.

Keeps the original manifest untouched; writes a candidate manifest and a
human-readable proposal with the expected property change.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, "src")
from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest

SRC = Path("tools/anime05/manifests/shot_b1_w2.json")
OUT = Path("tools/anime06/manifests")
OUT.mkdir(parents=True, exist_ok=True)

original = load_manifest(SRC)
d = json.loads(original.model_dump_json())
d["id"] = "shot-b1rev-w2-framing"
d["camera"]["position"] = [0.1, -4.9, 1.75]
d["camera"]["look_at"] = [0, -0.35, 0.92]
d["output"]["passes"] = ["mask"]
d["metadata"]["revision"] = {
    "issue": "character head cropped on a full-body-intent shot",
    "proposed_change": "camera pulled back 1.1 m and raised 0.15 m; lens unchanged",
    "expected_effect": "framing margin >= 0.01 on all sides for >=90% frames",
    "attempt": 1,
}
m = ShotManifest.model_validate(d)
save_manifest(m, OUT / "shot_b1rev_w2_framing.json")
print("revision manifest written:", OUT / "shot_b1rev_w2_framing.json")
print("original manifest untouched:", SRC)
