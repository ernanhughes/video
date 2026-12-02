"""ANIME-08 revision: fix closing-shot book state; preserve original."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest  # noqa: E402

M = REPO / "tools/anime08/manifests"
REV = M / "revisions"
REV.mkdir(exist_ok=True)
src = M / "shot_f08_close.json"
m = load_manifest(src)
d = json.loads(m.model_dump_json())

# 1. preserve original
shutil.copyfile(src, REV / "shot_f08_close.v1.json")

record = {
    "issue": "closing shot reset the book to its Act I position (continuity)",
    "affected_shot": m.id,
    "evidence": "tools/anime08/continuity.py issue: book at [0.24,-0.41] "
                "expected [0.55,-0.35]",
    "proposed": "use the placed-book environment version for the closing shot; "
                "no camera or motion changes",
    "attempt": 1,
}

# 2. apply focused change
d["world"]["environment"] = json.loads(
    (REPO / "tools/anime07/library/catalogue.json").read_text()
)["entries"]
# resolve env from catalogue programmatically instead of string surgery
sys.path.insert(0, str(REPO / "src"))
from video_runtime.library import AssetKind, load_catalogue  # noqa: E402
cat = load_catalogue(REPO / "tools/anime07/library/catalogue.json")
place = cat.get(AssetKind.ENVIRONMENT, "cafe-placed-dusk")
d["world"] = json.loads(json.dumps(place.inline["world"]))
d["world"]["attachments"] = []
d["world"]["reach"] = None
d["metadata"]["revision"] = record
revised = ShotManifest.model_validate(d)
save_manifest(revised, src)
record["outcome"] = "manifest updated; only this shot re-rendered"
(REV / "revision_record.json").write_text(json.dumps(record, indent=2))
print("REVISION_APPLIED", record["affected_shot"])
