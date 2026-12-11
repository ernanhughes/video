from __future__ import annotations

from pathlib import Path
from typing import Protocol

from pydantic import BaseModel

from .models import VideoProject


class RenderResult(BaseModel):
    output_path: Path
    renderer: str
    duration: float


class Renderer(Protocol):
    name: str

    def render(
        self,
        project: VideoProject,
        output_path: Path,
        *,
        source_root: Path = Path("."),
    ) -> RenderResult:
        """Render a validated project to a media artifact."""
        ...


class RenderError(RuntimeError):
    pass


class UnknownRenderer(RenderError):
    pass


def get_renderer(name: str = "ffmpeg") -> Renderer:
    if name == "ffmpeg":
        from .portable_ffmpeg_renderer import PortableFFmpegRenderer

        return PortableFFmpegRenderer()
    if name == "remotion":
        from .remotion_renderer import RemotionRenderer

        return RemotionRenderer()
    raise UnknownRenderer(f"unknown renderer: {name}")


def render_project(
    project: VideoProject,
    output_path: Path,
    *,
    renderer: str = "ffmpeg",
    source_root: Path = Path("."),
) -> RenderResult:
    # Guard every execution path (CLI or direct API) against structurally
    # invalid projects such as duplicate layer ids, which otherwise let a
    # renderer silently reuse a later layer.
    from .validation import validate_project

    report = validate_project(project, probe_assets=False)
    if not report.ok:
        problems = "; ".join(
            f"{issue.code}:{issue.path}" for issue in report.issues
            if issue.severity == "error")
        raise RenderError(f"refusing to render invalid project: {problems}")
    return get_renderer(renderer).render(project, output_path, source_root=source_root)
