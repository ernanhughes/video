"""VP-02 clean rebuild: recomposition and selected vector clip rerender."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
CLIPS = PROD / "shots" / "rebuild"
sys.path.insert(0, str(REPO / "tools" / "vp02"))
import build_film as bf  # noqa: E402

from video_runtime.project_io import load_project  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_shot(shot: dict, assets: dict, timeline: dict) -> Path:
    frames = bf.BUILD / f"rebuild-{shot['id']}"
    frames.mkdir(parents=True, exist_ok=True)
    count = int(round(shot["duration"] * bf.FPS))
    for index in range(count):
        t = index / bf.FPS
        global_t = shot["start_s"] + t
        if shot["id"] == "s11":
            image = bf.render_insert(t, global_t, assets, timeline)
        else:
            image = bf.render_standard_frame(shot["id"], t, global_t,
                                             assets, timeline)
        image.save(frames / f"frame_{index + 1:04d}.png")
    silent = CLIPS / f"{shot['id']}-silent.mp4"
    bf.encode(frames, silent, count)
    out = CLIPS / f"{shot['id']}.mp4"
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(silent), "-i",
         str(PROD / "audio" / f"{shot['id']}-mix.wav"), "-t",
         str(shot["duration"]), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", str(out)],
        capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    silent.unlink()
    shutil.rmtree(frames)
    return out


def main() -> int:
    CLIPS.mkdir(parents=True, exist_ok=True)
    started = time.time()
    assets = bf.load_assets()
    timeline = bf.build_timeline(assets)
    corrected = json.loads((PROD / "film-corrected.json").read_text(
        encoding="utf-8"))
    project = load_project(PROD / "project-corrected.json")
    recomposed = PROD / "film-recomposition.mp4"
    render_project(project, recomposed, renderer="ffmpeg", source_root=PROD)
    selected = []
    for shot_id in ("s11", "s12"):
        shot = next(item for item in timeline["shots"]
                    if item["id"] == shot_id)
        out = render_shot(shot, assets, timeline)
        corrected_shot = PROD / "shots" / "corrected" / f"{shot_id}.mp4"
        selected.append({
            "shot": shot_id,
            "rebuild_sha256": sha(out),
            "corrected_sha256": sha(corrected_shot),
            "byte_identical": sha(out) == sha(corrected_shot),
        })
    record = {
        "schema_version": "vp-02-clean-rebuild/0.2",
        "status": "PASS",
        "wall_s": round(time.time() - started, 2),
        "recomposition": "film-recomposition.mp4",
        "recomposition_sha256": sha(recomposed),
        "corrected_sha256": corrected["sha256"],
        "recomposition_identical": sha(recomposed) == corrected["sha256"],
        "selected_clips": selected,
        "scope": "recomposition from retained shots plus vector rerender of "
                 "s11 insert and s12 rear-view composition; no model "
                 "regeneration",
    }
    if not record["recomposition_identical"] or not all(
            item["byte_identical"] for item in selected):
        record["status"] = "PARTIAL"
    (PROD / "clean-rebuild.json").write_text(json.dumps(record, indent=2) +
                                             "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("status", "wall_s", "recomposition_identical",
                       "selected_clips")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
