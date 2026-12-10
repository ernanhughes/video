"""VH-09 CLI: compile a versioned narrative export into a film project."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from video_harness.compiler import (CompileError, CompileOptions, FilmCompiler,
                                    FixtureSpeech, SapiSpeech, TemplatePanels,
                                    load_narrative)

compile_app = typer.Typer(
    no_args_is_help=True,
    help="Compile narrative exports into executable film projects.")


@compile_app.command("film")
def compile_film(
    narrative: Annotated[str, typer.Option("--narrative")] = "",
    out: Annotated[str, typer.Option("--out")] = "",
    render: Annotated[str | None, typer.Option(
        "--render", help="Render the compiled project to this MP4.")] = None,
    speech: Annotated[str, typer.Option(
        "--speech", help="sapi | fixture")] = "sapi",
    width: Annotated[int, typer.Option("--width")] = 1280,
    height: Annotated[int, typer.Option("--height")] = 720,
    fps: Annotated[float, typer.Option("--fps")] = 30.0,
    max_shot_s: Annotated[float, typer.Option("--max-shot-s")] = 12.0,
    timing_policy: Annotated[str, typer.Option(
        "--timing-policy", help="compact | natural | dramatic | fixed")] = "natural",
    target_duration_s: Annotated[float | None, typer.Option(
        "--target-duration-s", help="Fixed target runtime (seconds).")] = None,
    dialogue_turns_per_shot: Annotated[int, typer.Option(
        "--dialogue-turns-per-shot")] = 1,
    no_staging: Annotated[bool, typer.Option(
        "--no-staging", help="Disable visible 2D character/prop staging.")] = False,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Compile NarrativeExport -> VideoProject (+ optional render)."""
    import json

    if not narrative or not out:
        typer.echo("error: --narrative and --out are required")
        raise typer.Exit(code=1)
    narrative_path = Path(narrative)
    if not narrative_path.is_absolute():
        narrative_path = Path.cwd() / narrative_path
    output_dir = Path(out)
    if not output_dir.is_absolute():
        output_dir = Path.cwd() / output_dir
    try:
        export = load_narrative(narrative_path)
    except CompileError as exc:
        typer.echo(f"error: {exc}")
        raise typer.Exit(code=1) from exc

    if timing_policy not in ("compact", "natural", "dramatic", "fixed"):
        typer.echo(f"error: unknown timing policy {timing_policy!r}")
        raise typer.Exit(code=1)
    options = CompileOptions(
        width=width, height=height, fps=fps, max_shot_s=max_shot_s,
        timing_policy=timing_policy, target_duration_s=target_duration_s,
        dialogue_turns_per_shot=dialogue_turns_per_shot,
        staging=not no_staging)
    if speech == "sapi":
        provider = SapiSpeech(output_dir / ".compiler")
    elif speech == "fixture":
        provider = FixtureSpeech()
    else:
        typer.echo(f"error: unknown speech provider {speech!r} (sapi|fixture)")
        raise typer.Exit(code=1)
    compiler = FilmCompiler(speech=provider, panels=TemplatePanels(),
                            options=options)
    try:
        result = compiler.compile(
            export, output_dir,
            render_to=Path(render).resolve() if render else None)
    except CompileError as exc:
        typer.echo(f"compile error: {exc}")
        raise typer.Exit(code=2) from exc

    production = result.production
    if as_json:
        typer.echo(json.dumps({
            "production_id": production.production_id,
            "project": production.project_path,
            "manifest": production.manifest_path,
            "total_duration_s": production.total_duration_s,
            "timing": result.manifest.get("timing", {}),
            "shots": [shot.model_dump() for shot in production.shots],
            "rendered": str(Path(render).resolve()) if render else None,
        }, indent=2))
        return
    typer.echo(f"compiled {production.production_id}: "
               f"{len(production.shots)} shots, "
               f"{production.total_duration_s:.2f}s")
    for shot in production.shots:
        speech_note = (f" speech={shot.speech_duration_s:.2f}s"
                       if shot.speech_duration_s is not None else "")
        typer.echo(f"  {shot.id}: {shot.duration_s:.2f}s "
                   f"({shot.kind}){speech_note}")
    typer.echo(f"project: {production.project_path}")
    typer.echo(f"manifest: {production.manifest_path}")
    if render:
        typer.echo(f"rendered: {Path(render).resolve()}")
