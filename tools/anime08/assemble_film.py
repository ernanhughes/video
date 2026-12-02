"""ANIME-08: assemble the canonical film project and final MP4.

Video: canonical VideoProject (title scenes + 7 rendered shots) rendered by
the existing FFmpeg renderer. Audio: prebuilt local track muxed with FFmpeg.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.models import (  # noqa: E402
    Animation, AnimationProperty, Canvas, Easing, Layer, LayerKind, Scene,
    VideoProject)
from video_runtime.project_io import save_project  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402

MEDIA = REPO / "tools/anime08/media"
OUT = REPO / ".tools/anime08/film"
MEDIA.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

SHOTS = [
    ("shot_f02_establish", "f02", 4.0),
    ("shot_f03_book", "f03", 3.0),
    ("shot_f04_approach", "f04", 3.0),
    ("shot_f05_pickup", "f05", 5.0),
    ("shot_f06_placed", "f06", 3.0),
    ("shot_f07_settle", "f07", 4.0),
    ("shot_f08_close", "f08", 4.0),
]

clips = {}
for name, tag, dur in SHOTS:
    src = next((REPO / f".tools/anime08/{tag}").glob("*.mp4"))
    dst = MEDIA / f"{name}.mp4"
    shutil.copyfile(src, dst)
    clips[name] = f"media/{dst.name}"
    print("media", dst.name, dst.stat().st_size)

scenes = [
    Scene(id="title-open", duration=3.0,
          layers=[
              Layer(id="title-main", kind=LayerKind.TEXT, duration=2.6,
                    text="The Forgotten Book",
                    properties={"x": "center", "y": 450, "align": "center",
                                "font_size": 76, "color": "white"}),
              Layer(id="title-sub", kind=LayerKind.TEXT, start=0.8,
                    duration=2.0, text="a short film by the programmable studio",
                    properties={"x": "center", "y": 545, "align": "center",
                                "font_size": 26, "color": "0xc9d4e5"}),
          ],
          metadata={"background": "0x0b1020", "purpose": "opening title"}),
]
for name, tag, dur in SHOTS:
    scenes.append(Scene(
        id=name, duration=dur,
        layers=[Layer(id=f"{name}-video", kind=LayerKind.VIDEO, duration=dur,
                      source=clips[name])],
        metadata={"cinematic_shot_id": name, "purpose": "film shot"}))
scenes.append(Scene(
    id="title-end", duration=3.0,
    layers=[Layer(id="end-text", kind=LayerKind.TEXT, duration=2.4,
                  text="some stories wait to be found",
                  properties={"x": "center", "y": 480, "align": "center",
                              "font_size": 40, "color": "0xd8dfeb"})],
    metadata={"background": "0x0b1020", "purpose": "closing title"}))

project = VideoProject(title="The Forgotten Book",
                       canvas=Canvas(width=1280, height=720, fps=24.0),
                       scenes=scenes,
                       metadata={"film": "ANIME-08",
                                 "pipeline": "screenplay -> library -> shots -> ffmpeg",
                                 "revised_shots": ["shot_f08_close"]})
proj_path = REPO / "tools/anime08/film_project.json"
save_project(project, proj_path)
report = validate_project(project,
                          project_path=proj_path.resolve(), probe_assets=True)
print("VALIDATE:", "OK" if report.ok else "FAIL",
      [i.code for i in report.issues])

result = render_project(project, OUT / "film_visuals.mp4", renderer="ffmpeg",
                        source_root=proj_path.parent.resolve())
print("VISUALS:", result.output_path, result.duration)

audio = REPO / ".tools/anime08/audio/film_audio.wav"
final = OUT / "The_Forgotten_Book.mp4"
subprocess.run(["ffmpeg", "-y", "-i", str(result.output_path), "-i", str(audio),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "160k", "-shortest",
                str(final)], check=True, capture_output=True)
print("FINAL:", final, final.stat().st_size)
