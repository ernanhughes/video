"""VIDEO-HARNESS VH-01: model registry CLI.

Conventions (matching the existing ``video`` CLI):

- Human-readable tables by default, ``--json`` for machine output.
- Discovery is read-only; persisting needs explicit ``--apply``.
- Readiness (``check``) distinguishes missing installations, missing
  checkpoints and missing interpreter dependencies. It never loads a
  model and never runs inference.
- Exit codes: 0 ok / ready; 1 usage or registry errors; 2 checked model
  is not ready.
"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer

from video_harness.capabilities import describe, vocabulary
from video_harness.discovery import (
    DEFAULT_HF_HUB_ROOT,
    DEFAULT_JEVERATION_ROOT,
    discover_all,
)
from video_harness.registry import (
    ModelRegistry,
    RegistryError,
    default_registry_path,
    load_registry,
    save_registry,
)

models_app = typer.Typer(no_args_is_help=True, help="Local model capability registry.")
capabilities_app = typer.Typer(no_args_is_help=True, help="Harness capability vocabulary.")

NOT_READY_EXIT = 2


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _resolve_registry(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    return default_registry_path(_repo_root())


@models_app.command("list")
def models_list(
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """List registered models with availability and qualification."""
    path = _resolve_registry(registry)
    try:
        reg = load_registry(path)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(reg.model_dump_json(indent=2))
        return
    if not reg.models:
        typer.echo(f"Registry {path} is empty.")
        return
    typer.echo(f"Registry: {path} (schema {reg.schema_version})")
    for model in sorted(reg.models, key=lambda item: item.id):
        typer.echo(
            f"- {model.id} [{model.family}] "
            f"availability={model.availability.value} "
            f"qualification={model.qualification.value} "
            f"adapter={model.adapter or 'none'} "
            f"capabilities={len(model.capabilities)}"
        )


@models_app.command("discover")
def models_discover(
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    apply: Annotated[bool, typer.Option("--apply", help="Persist findings into the registry.")] = False,
    jeveration_root: Annotated[str, typer.Option("--jeveration-root")] = str(DEFAULT_JEVERATION_ROOT),
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Scan explicit local roots for model installations (read-only unless --apply)."""
    report = discover_all(_repo_root(), Path(jeveration_root), Path(hub_root))
    if as_json:
        typer.echo(
            ModelRegistry(
                models=report.entries,
            ).model_dump_json(indent=2)
        )
        if not apply:
            typer.echo("(not persisted: rerun with --apply)", err=True)
        return
    if report.entries:
        typer.echo("Discovered model installations:")
        for entry in report.entries:
            typer.echo(f"- {entry.id} [{entry.family}] availability={entry.availability.value}")
            for ref in entry.evidence_refs:
                typer.echo(f"    evidence: {ref}")
    else:
        typer.echo("No model installations discovered.")
    if report.hub_models:
        typer.echo("Hugging Face cache:")
        for hub in report.hub_models:
            revisions = ", ".join(hub.revisions) if hub.revisions else "no snapshots"
            typer.echo(f"- {hub.repo_id} ({revisions})")
    for note in report.notes:
        typer.echo(f"note: {note}")
    if not apply:
        typer.echo("Read-only: no registry changes written (use --apply to persist).")
        return
    path = _resolve_registry(registry)
    try:
        reg = load_registry(path)
    except RegistryError:
        reg = ModelRegistry()
    for entry in report.entries:
        reg.upsert(entry)
    save_registry(reg, path)
    typer.echo(f"Registry updated: {path}")


@models_app.command("inspect")
def models_inspect(
    model_id: str,
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Show the full registry entry for one model."""
    path = _resolve_registry(registry)
    try:
        entry = load_registry(path).get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(entry.model_dump_json(indent=2))
        return
    typer.echo(f"{entry.id} — {entry.name}")
    typer.echo(f"  family:        {entry.family}")
    typer.echo(f"  adapter:       {entry.adapter or 'none (declared capabilities only)'}")
    typer.echo(f"  installation:  {entry.installation or 'unknown'}")
    typer.echo(f"  checkpoint:    repo={entry.checkpoint.repo or 'unknown'} "
               f"revision={entry.checkpoint.revision or 'unknown'}")
    typer.echo(f"  availability:  {entry.availability.value}")
    typer.echo(f"  qualification: {entry.qualification.value}")
    typer.echo("  capabilities:")
    for cap in entry.capabilities:
        typer.echo(f"    - {cap.value}: {describe(cap.value)}")
    typer.echo(f"  dimensions:    {entry.supported_dimensions or 'unknown'}")
    typer.echo(f"  resources:     measured={entry.resources.measured} "
               f"vram_gb={entry.resources.vram_gb} ram_gb={entry.resources.ram_gb}")
    if entry.resources.notes:
        typer.echo(f"                   {entry.resources.notes}")
    if entry.evidence_refs:
        typer.echo("  evidence:")
        for ref in entry.evidence_refs:
            typer.echo(f"    - {ref}")


def _readiness(entry, hub_roots: list[Path] | None = None) -> tuple[bool, list[str]]:
    """Filesystem-only readiness probe. Never loads weights or runs inference."""
    reasons: list[str] = []
    installation = Path(entry.installation) if entry.installation else None
    if installation is None or not installation.is_dir():
        reasons.append(f"installation not found: {entry.installation or 'unknown'}")
        return False, reasons
    missing_scripts = [
        name for name in ("generate.py", "image_to_image.py", "dense_predict.py")
        if entry.id == "jeveration-local" and not (installation / name).is_file()
    ]
    if missing_scripts:
        reasons.append(f"missing interface scripts: {sorted(missing_scripts)}")
    python = entry.execution.python
    if python is not None and not Path(python).is_file():
        reasons.append(f"missing interpreter dependency: {python}")
    checkpoint_files = entry.checkpoint.files or []
    if checkpoint_files:
        search_roots = [installation] + list(hub_roots or [DEFAULT_HF_HUB_ROOT])
        missing_ckpts = []
        for name in checkpoint_files:
            found = any(
                root.is_dir() and next(root.rglob(name), None) is not None
                for root in search_roots
            )
            if not found:
                missing_ckpts.append(name)
        if missing_ckpts:
            reasons.append(f"missing checkpoint files: {sorted(missing_ckpts)}")
    return (not reasons), reasons


@models_app.command("check")
def models_check(
    model_id: str,
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Check whether a registered model is ready (no inference performed)."""
    path = _resolve_registry(registry)
    try:
        entry = load_registry(path).get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    ready, reasons = _readiness(entry, [Path(hub_root)])
    if as_json:
        import json

        typer.echo(json.dumps({"id": model_id, "ready": ready, "reasons": reasons}, indent=2))
    elif ready:
        typer.echo(f"{model_id}: READY (availability={entry.availability.value}, "
                   f"qualification={entry.qualification.value})")
    else:
        typer.echo(f"{model_id}: NOT READY")
        for reason in reasons:
            typer.echo(f"  - {reason}")
    if not ready:
        raise typer.Exit(code=NOT_READY_EXIT)


@capabilities_app.command("list")
def capabilities_list(
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """List the registered capability vocabulary."""
    if as_json:
        import json

        typer.echo(json.dumps(
            [{"capability": cap, "description": describe(cap)} for cap in vocabulary()],
            indent=2,
        ))
        return
    for cap in vocabulary():
        typer.echo(f"- {cap}: {describe(cap)}")
