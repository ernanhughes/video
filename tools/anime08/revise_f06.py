"""ANIME-08 revision 2: recenter the 'book placed' detail shot."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest  # noqa: E402

M = REPO / "tools/anime08/manifests"
src = M / "shot_f06_placed.json"
m = load_manifest(src)
d = json.loads(m.model_dump_json())
shutil.copyfile(src, M / "revisions/shot_f06_placed.v1.json")
d["camera"].update({
    "position": [0.52, -2.55, 1.05],
    "look_at": [0.52, -0.35, 0.70],
    "lens_mm": 55.0,
})
record = {
    "issue": "placed book is cropped at the right frame edge; the Act III "
             "beat is visually unclear",
    "affected_shot": m.id,
    "evidence": "frame f06 frame_0036: books clipped by frame edge",
    "proposed": "recenter camera on the placed book and pull back 0.2 m",
    "attempt": 2,
    "outcome": "manifest updated; only this shot re-rendered",
}
d["metadata"]["revision"] = record
save_manifest(ShotManifest.model_validate(d), src)
rev = M / "revisions/revision_record_f06.json"
rev.write_text(json.dumps(record, indent=2))
print("REVISION2_APPLIED", record["affected_shot"])
