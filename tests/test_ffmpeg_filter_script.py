"""VM-01 compiler repair: cut-only scene batching for long commands."""

from __future__ import annotations

import json
from pathlib import Path

from video_runtime.ffmpeg_renderer import FFmpegRenderer
from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject


def _project(scenes: int) -> VideoProject:
    return VideoProject(
        title="batch test",
        canvas=Canvas(width=320, height=180, fps=30),
        scenes=[
            Scene(
                id=f"s{index}",
                duration=0.2,
                layers=[
                    Layer(id=f"s{index}-v", kind=LayerKind.VIDEO,
                          duration=0.2, source="missing.mp4"),
                    Layer(id=f"s{index}-a", kind=LayerKind.AUDIO,
                          duration=0.2, source="missing.wav"),
                ],
            )
            for index in range(scenes)
        ],
    )


def test_cut_only_projects_can_batch() -> None:
    assert FFmpegRenderer._can_batch(_project(3)) is True


def test_batched_render_writes_manifest(tmp_path: Path,
                                        monkeypatch) -> None:
    renderer = FFmpegRenderer()
    project = _project(3)
    calls: list[list[str]] = []

    def fake_run(command, **kwargs):
        calls.append(command)
        if "-f" in command and "concat" in command:
            Path(command[-1]).write_bytes(b"concat")
        else:
            Path(command[-1]).write_bytes(b"scene")
        return type("Completed", (), {"returncode": 0, "stderr": "",
                                      "stdout": ""})()

    monkeypatch.setattr("subprocess.run", fake_run)
    out = tmp_path / "film.mp4"
    result = renderer._render_batched(project, out, executable="ffmpeg",
                                      source_root=tmp_path)
    assert result.output_path == out
    assert out.read_bytes() == b"concat"
    manifest = json.loads((tmp_path / "film.batches.json").read_text(
        encoding="utf-8"))
    assert len(manifest["scenes"]) == 3
    assert manifest["scenes"][0]["scene"] == "s0"
    assert manifest["concat"][-1] == out.as_posix()
    assert any("-f" in call and "concat" in call for call in calls)
