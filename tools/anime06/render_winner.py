"""ANIME-06: render the search winner as a cheap preview (bounded, 640x360)."""
import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest

ap = argparse.ArgumentParser()
ap.add_argument("--search", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--work", required=True)
args = ap.parse_args()

report = json.loads(Path(args.search).read_text())
cam = dict(report["best"]["camera"])
cam["id"] = "cand-winner"

base = load_manifest(REPO / "tools/anime05/manifests/shot_b1_w1.json")
d = json.loads(base.model_dump_json())
d["id"] = "shot-w1cand"
d["camera"] = cam
d["output"].update({"width": 640, "height": 360, "frames": 48,
                    "samples": 8, "passes": ["mask"]})
d["metadata"]["search"] = {"budget": report["budget"],
                           "score": report["top_score"]}
m = ShotManifest.model_validate(d)
Path(args.out).parent.mkdir(parents=True, exist_ok=True)
save_manifest(m, Path(args.out))
print("candidate manifest:", args.out)
