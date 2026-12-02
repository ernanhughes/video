"""VIDEO-INFOGRAPHIC-03: derivatives + VideoProject from the 4K masters.

Inputs: irish-war-losses-{a,b}-v3-4k.mp4 (3840x2160, 24fps, 38s).
Outputs per tag: -1080p.mp4, -720p.mp4, .webm (1080p), .gif (640w),
  -final.png (4K last frame), video_project_{a,b}_v3.json.
Proves the canonical FFmpeg path accepts the v3 project (re-encode test).
"""
from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject  # noqa: E402
from video_runtime.project_io import load_project, save_project  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402

EX = REPO / "examples/infographics/irish-war-losses"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        raise SystemExit(f"ffmpeg failed: {cmd[2:5]}")


def derivatives(tag: str) -> None:
    master = EX / f"irish-war-losses-{tag}-v3-4k.mp4"
    assert master.exists(), f"missing master {master}"
    p1080 = EX / f"irish-war-losses-{tag}-v3-1080p.mp4"
    p720 = EX / f"irish-war-losses-{tag}-v3-720p.mp4"
    run(["ffmpeg", "-y", "-i", str(master), "-vf", "scale=1920:1080",
         "-c:v", "libx264", "-crf", "20", "-preset", "slow",
         "-pix_fmt", "yuv420p", "-an", str(p1080)])
    run(["ffmpeg", "-y", "-i", str(master), "-vf", "scale=1280:720",
         "-c:v", "libx264", "-crf", "21", "-preset", "slow",
         "-pix_fmt", "yuv420p", "-an", str(p720)])
    run(["ffmpeg", "-y", "-i", str(master), "-vf", "scale=1920:1080",
         "-c:v", "libvpx-vp9", "-crf", "38", "-b:v", "0", "-row-mt", "1",
         "-an", str(EX / f"irish-war-losses-{tag}-v3.webm")])
    run(["ffmpeg", "-y", "-i", str(master),
         "-vf", ("fps=12,scale=640:360:flags=lanczos,"
                 "split[s0][s1];[s0]palettegen=max_colors=128:"
                 "stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:"
                 "bayer_scale=5:diff_mode=rectangle"),
         "-loop", "0", str(EX / f"irish-war-losses-{tag}-v3.gif")])
    run(["ffmpeg", "-y", "-sseof", "-1", "-i", str(master),
         "-frames:v", "1", str(EX / f"irish-war-losses-{tag}-v3-final.png")])


def project(tag: str, cfg: str, caption_note: str) -> None:
    mp4 = EX / f"irish-war-losses-{tag}-v3-1080p.mp4"
    p = VideoProject(
        title=f"Infographic v3 ({tag}): Irish war losses, 1:1",
        canvas=Canvas(width=1920, height=1080, fps=24.0),
        scenes=[Scene(
            id="infographic",
            duration=38.0,
            layers=[Layer(id=f"viz-{tag}-v3", kind=LayerKind.VIDEO,
                          duration=38.0, source=mp4.name, fit="contain")],
            metadata={"type": "infographic-viz",
                      "config": cfg,
                      "representation_scale": 1,
                      "renderer": "remotion/Infographic",
                      "sprite_set": "final",
                      "note": "edit the config and re-render via render-infographic"})],
        metadata={"programme": "VIDEO-INFOGRAPHIC-03",
                  "caption_note": caption_note})
    path = EX / f"video_project_{tag}_v3.json"
    save_project(p, path)
    report = validate_project(p, project_path=path.resolve(), probe_assets=True)
    print(tag, "validate:", "OK" if report.ok else
          [i.code for i in report.issues])


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for tag in ("a", "b"):
        if only and tag != only:
            continue
        cfg = json.loads((EX / f"config-{tag}-v3.json").read_text())
        if (EX / f"irish-war-losses-{tag}-v3-4k.mp4").exists():
            derivatives(tag)
        project(tag, f"config-{tag}-v3.json",
                "A: article figures. B: illustrative scenario, not the toll.")
    p_a = EX / "video_project_a_v3.json"
    if p_a.exists():
        res = render_project(load_project(p_a), EX / "video_project_a_v3_render.mp4",
                             renderer="ffmpeg", source_root=EX)
        print("ffmpeg integration render:", res.output_path, res.duration)
