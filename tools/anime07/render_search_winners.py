"""ANIME-07: render both search winners and verify with framing checks."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest
from video_runtime.evaluators import Status, evaluate

data = json.loads((REPO / ".tools/anime07/search_guided.json").read_text())
base = load_manifest(REPO / "tools/anime05/manifests/shot_b1_w1.json")
out = {}
for arm in ("random", "knowledge"):
    cam = dict(data[arm]["best"]["camera"])
    cam["id"] = f"cam-{arm}"
    d = json.loads(base.model_dump_json())
    d["id"] = f"shot-{arm}cand"
    d["camera"] = cam
    d["output"].update({"width": 640, "height": 360, "frames": 48,
                        "samples": 8, "passes": ["mask"]})
    d["metadata"]["search"] = {"arm": arm,
                               "score": data[arm]["best"]["score"]}
    m = ShotManifest.model_validate(d)
    mp = REPO / f"tools/anime07/manifests/shot_{arm}cand.json"
    save_manifest(m, mp)
    work = REPO / f".tools/anime07/search-{arm}"
    r = subprocess.run([sys.executable, str(REPO / "tools/anime02/run_shot.py"),
                        "--manifest", str(mp), "--work", str(work),
                        "--anim-json",
                        str(REPO / ".tools/anime03/walk-sands/anim_aria_72f.json"),
                        "--assets-root",
                        str(REPO / ".tools/anime04/assets-thirdparty")],
                       capture_output=True, text=True, cwd=REPO)
    if r.returncode != 0:
        out[arm] = {"error": (r.stdout + r.stderr)[-500:]}
        continue
    rr = json.loads((work / "run_report.json").read_text())
    checks = evaluate(Path(rr["mp4"]), matte_dir=work / "frames",
                      framing_mode="full_body")
    out[arm] = {"camera": cam, "score": data[arm]["best"]["score"],
                "render_s": rr["blender_wall_s"],
                "failures": [c.check for c in checks if c.status == Status.FAIL],
                "framing": next(c.value for c in checks
                                if c.check == "character_framing")}
(REPO / ".tools/anime07/search_winners.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
