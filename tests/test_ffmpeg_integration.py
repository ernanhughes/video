from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from video_runtime.ffmpeg_renderer import FFmpegRenderer
from video_runtime.models import (
    Animation,
    AnimationProperty,
    Easing,
    Layer,
    LayerKind,
    Scene,
    Transition,
    TransitionKind,
    VideoProject,
)


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_ffmpeg_executes_media_transforms_and_scene_fade(tmp_path: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None

    asset = tmp_path / "asset.mp4"
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=blue:s=160x90:r=24:d=2",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            str(asset),
        ],
        check=True,
        capture_output=True,
    )

    project = VideoProject(
        title="Executable smoke test",
        scenes=[
            Scene(
                id="one",
                duration=1.2,
                transition_out=Transition(kind=TransitionKind.FADE, duration=0.2),
                layers=[
                    Layer(
                        id="clip",
                        kind=LayerKind.VIDEO,
                        source=asset.name,
                        duration=1.2,
                        properties={"width": 320, "height": 180, "x": 50, "y": 50},
                        animations=[
                            Animation(
                                property=AnimationProperty.SCALE,
                                from_value=0.9,
                                to_value=1.0,
                                duration=0.5,
                                easing=Easing.EASE_OUT,
                            ),
                            Animation(
                                property=AnimationProperty.ROTATION,
                                from_value=-2,
                                to_value=0,
                                duration=0.5,
                                easing=Easing.EASE_IN_OUT,
                            ),
                            Animation(
                                property=AnimationProperty.OPACITY,
                                from_value=0.25,
                                to_value=1.0,
                                duration=0.4,
                                easing=Easing.EASE_IN,
                            ),
                        ],
                    )
                ],
            ),
            Scene(
                id="two",
                duration=1.0,
                layers=[Layer(id="title", kind=LayerKind.TEXT, text="Done", duration=1.0)],
            ),
        ],
    )

    output = tmp_path / "output.mp4"
    result = FFmpegRenderer().render(project, output, source_root=tmp_path)

    assert result.output_path == output
    assert output.exists()
    assert output.stat().st_size > 0


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_opacity_animation_preserves_transparency(tmp_path: Path) -> None:
    """Regression: geq opacity must scale source alpha, not replace it.

    A transparent PNG faded in over a green background must show green in
    the transparent corners — never opaque black (whose RGB is 0,0,0).
    """
    import cv2
    import numpy as np

    bg = np.full((120, 160, 3), (0, 180, 0), dtype=np.uint8)
    cv2.imwrite(str(tmp_path / "bg.png"), bg)
    sprite = np.zeros((40, 40, 4), dtype=np.uint8)
    sprite[10:30, 10:30, 0:3] = (0, 0, 255)
    sprite[10:30, 10:30, 3] = 255
    cv2.imwrite(str(tmp_path / "sprite.png"), sprite)

    project = VideoProject(
        title="Transparency",
        canvas={"width": 160, "height": 120, "fps": 10.0},
        scenes=[
            Scene(
                id="main",
                duration=1.5,
                layers=[
                    Layer(id="bg", kind=LayerKind.IMAGE, source="bg.png",
                          duration=1.5),
                    Layer(
                        id="sprite", kind=LayerKind.IMAGE, source="sprite.png",
                        start=0.0, duration=1.5,
                        properties={"x": 60, "y": 40, "width": 40, "height": 40},
                        animations=[
                            Animation(property=AnimationProperty.OPACITY,
                                      from_value=0.0, to_value=1.0,
                                      start=0.0, duration=0.5,
                                      easing=Easing.LINEAR),
                        ],
                    ),
                ],
            )
        ],
    )
    output = tmp_path / "overlay.mp4"
    FFmpegRenderer().render(project, output, source_root=tmp_path)
    assert output.exists()

    probe = tmp_path / "probe.png"
    subprocess.run(
        [shutil.which("ffmpeg"), "-v", "error", "-y", "-ss", "1.0",
         "-i", str(output), "-frames:v", "1", str(probe)],
        check=True, capture_output=True)
    frame = cv2.imread(str(probe))
    # (62, 42): inside the sprite bounds but in its transparent margin.
    clear = frame[42, 62].astype(int)
    assert int(abs(clear - np.array([0, 180, 0])).max()) < 60, (
        f"transparent sprite area turned opaque (BGR={clear.tolist()}); "
        "opacity animation must preserve source alpha")
    # (80, 60): inside the sprite's red square.
    solid = frame[60, 80].astype(int)
    assert int(abs(solid - np.array([0, 0, 255])).max()) < 80, (
        f"opaque sprite content lost (BGR={solid.tolist()})")
