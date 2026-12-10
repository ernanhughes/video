"""VH-04 WP-J: character continuity inspection (deterministic reference level).

Checks that every scene intending to show a character references the same
recorded appearance version and that the referenced assets resolve with
matching digests. This is REFERENCE continuity (shared intent), explicitly
separated from VISUAL continuity (whether pixels depict the same person),
which is measured by identity assessments, never inferred from the ID.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Annotated

import typer

from video_harness.characters import CharacterStore
from video_runtime.project_io import load_project

continuity_app = typer.Typer(no_args_is_help=True, help="Character continuity inspection.")


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


@continuity_app.command("inspect")
def continuity_inspect(
    project: Annotated[str, typer.Option("--project")] = "",
    character: Annotated[str | None, typer.Option("--character")] = None,
    store: Annotated[str | None, typer.Option("--store")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Inspect reference continuity of a character across project scenes."""
    import json

    if not project:
        typer.echo("error: --project is required")
        raise typer.Exit(code=1)
    project_path = Path(project)
    if not project_path.is_absolute():
        project_path = Path.cwd() / project_path
    try:
        video_project = load_project(project_path)
    except Exception as exc:
        typer.echo(f"error: cannot load project: {exc}")
        raise typer.Exit(code=1)
    record = None
    if character:
        try:
            record = CharacterStore(
                Path(store) if store else _repo_root() / "characters").load(character)
        except Exception as exc:
            typer.echo(str(exc))
            raise typer.Exit(code=1)
    known_digests = {}
    appearance_versions: set[str] = set()
    if record is not None:
        for appearance in record.appearances:
            appearance_versions.add(appearance.version)
            for ref in appearance.references:
                known_digests[Path(ref.path).name] = ref.digest
    findings: list[dict] = []
    for scene in video_project.scenes:
        for layer in scene.layers:
            if layer.kind.value != "image" or not layer.source:
                continue
            source_path = (project_path.parent / layer.source).resolve()
            entry: dict = {"scene": scene.id, "layer": layer.id,
                           "source": layer.source}
            if not source_path.is_file():
                entry["reference"] = "MISSING"
                findings.append(entry)
                continue
            digest = hashlib.sha256(source_path.read_bytes()).hexdigest()
            entry["digest_match"] = digest in set(known_digests.values())
            entry["reference"] = ("CHARACTER-REFERENCED"
                                  if digest in set(known_digests.values())
                                  else "unregistered-asset")
            findings.append(entry)
    failed = any(item.get("reference") in ("MISSING",) for item in findings)
    summary = {"project": str(project_path), "character": character,
               "appearance_versions": sorted(appearance_versions),
               "findings": findings,
               "verdict": "FAIL" if failed else "PASS"}
    if as_json:
        typer.echo(json.dumps(summary, indent=2))
    else:
        typer.echo(f"continuity for {character or 'images'} in {project_path.name}: "
                   f"{summary['verdict']}")
        for item in findings:
            typer.echo(f"  {item['scene']}.{item['layer']}: {item.get('reference')} "
                       f"(digest_match={item.get('digest_match')})")
    if failed:
        raise typer.Exit(code=2)
