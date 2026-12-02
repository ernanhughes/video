"""VIDEO-INFOGRAPHIC-01: build and validate the editable VideoProject."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject  # noqa: E402
from video_runtime.project_io import save_project  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402

EX = REPO / "examples/infographics/irish-war-losses"

for tag, cfg in (("a", "config-a-published.json"), ("b", "config-b-published.json")):
    mp4 = EX / f"irish-war-losses-{tag}.mp4"
    project = VideoProject(
        title=f"Infographic ({tag}): Irish war losses",
        canvas=Canvas(width=1280, height=720, fps=24.0),
        scenes=[Scene(
            id="infographic",
            duration=30.0,
            layers=[Layer(id=f"viz-{tag}", kind=LayerKind.VIDEO,
                          duration=30.0, source=mp4.name, fit="contain")],
            metadata={"type": "infographic-viz",
                      "config": cfg,
                      "representation_scale": 10,
                      "renderer": "remotion/Infographic",
                      "note": "edit the config and re-render via render-infographic"}),
        ],
        metadata={"programme": "VIDEO-INFOGRAPHIC-01"})
    path = EX / f"video_project_{tag}.json"
    save_project(project, path)
    report = validate_project(project, project_path=path.resolve(),
                              probe_assets=True)
    print(tag, "validate:", "OK" if report.ok else
          [i.code for i in report.issues])

# Prove the canonical FFmpeg path accepts the project (re-encode test).
p_a = EX / "video_project_a.json"
from video_runtime.project_io import load_project  # noqa: E402
res = render_project(load_project(p_a), EX / "video_project_a_render.mp4",
                     renderer="ffmpeg", source_root=EX)
print("ffmpeg integration render:", res.output_path, res.duration)
