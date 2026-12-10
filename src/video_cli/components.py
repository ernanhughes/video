"""VH-06 WP-A: visual component registry CLI. Read-only except register."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Annotated

import typer

from video_harness.components import (ComponentAnchor, ComponentStore,
                                      SourceAsset, VisualComponent,
                                      ComponentError)

components_app = typer.Typer(no_args_is_help=True, help="Persistent visual components.")


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _store(explicit: str | None) -> ComponentStore:
    return ComponentStore(Path(explicit) if explicit else _repo_root() / "characters" / "components")


@components_app.command("list")
def components_list(
    store: Annotated[str | None, typer.Option("--store")] = None,
) -> None:
    """List registered components."""
    ids = _store(store).list_ids()
    if not ids:
        typer.echo("No components registered.")
        return
    for component_id in ids:
        component = _store(store).load(component_id)
        typer.echo(f"- {component.id} v{component.version} [{component.category}] "
                   f"character={component.character_ref or 'none'}")


@components_app.command("inspect")
def components_inspect(
    component_id: str,
    store: Annotated[str | None, typer.Option("--store")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Show a component with source identity and constraints."""
    try:
        component = _store(store).load(component_id)
    except ComponentError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(component.model_dump_json(indent=2))
        return
    typer.echo(f"{component.id} v{component.version} [{component.category}]")
    typer.echo(f"  character: {component.character_ref or 'none'}")
    if component.source:
        present = Path(component.source.path).is_file()
        typer.echo(f"  source: {component.source.path} "
                   f"({'present' if present else 'MISSING'}) "
                   f"sha256={component.source.digest[:16]}… ({component.source.kind})")
    for anchor in component.anchors:
        typer.echo(f"  anchor {anchor.id}: ({anchor.fx}, {anchor.fy}) {anchor.meaning}")
    for key, value in component.provenance.items():
        typer.echo(f"  provenance {key}: {value}")


@components_app.command("register")
def components_register(
    component_id: Annotated[str, typer.Option("--id")] = "",
    category: Annotated[str, typer.Option("--category")] = "",
    character: Annotated[str | None, typer.Option("--character")] = None,
    asset: Annotated[str, typer.Option("--asset")] = "",
    kind: Annotated[str, typer.Option("--kind")] = "photographic-crop",
    anchor: Annotated[list[str] | None, typer.Option(
        "--anchor", help="id,fx,fy,meaning (repeatable)")] = None,
    store: Annotated[str | None, typer.Option("--store")] = None,
) -> None:
    """Register a canonical component asset (digest-verified, no duplication)."""
    if not component_id or not category or not asset:
        typer.echo("error: --id, --category and --asset are required")
        raise typer.Exit(code=1)
    asset_path = Path(asset)
    if not asset_path.is_file():
        typer.echo(f"error: asset not found: {asset}")
        raise typer.Exit(code=1)
    digest = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    anchors = []
    for spec in anchor or []:
        try:
            anchor_id, fx, fy, *rest = spec.split(",")
            anchors.append(ComponentAnchor(
                id=anchor_id, fx=float(fx), fy=float(fy),
                meaning=rest[0] if rest else ""))
        except ValueError:
            typer.echo(f"error: bad --anchor {spec!r}, want id,fx,fy[,meaning]")
            raise typer.Exit(code=1)
    record = VisualComponent(
        id=component_id, category=category, character_ref=character,
        source=SourceAsset(path=str(asset_path), digest=digest, kind=kind),
        anchors=anchors,
        provenance={"registered_by": "operator",
                    "basis": "canonical source asset, digest-bound"})
    try:
        path = _store(store).save(record)
    except ComponentError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1)
    typer.echo(f"registered {component_id} -> {path}")
