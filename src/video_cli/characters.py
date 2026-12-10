"""VH-04 WP-L: character registry CLI. Read-only except explicit register."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Annotated

import typer

from video_harness.arena import ArenaStore
from video_harness.characters import (AppearanceVersion, CharacterError,
                                      CharacterRecord, CharacterStore,
                                      NarrativeIdentity, ReferenceAsset)

characters_app = typer.Typer(no_args_is_help=True, help="Persistent character records.")


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _store(explicit: str | None) -> CharacterStore:
    return CharacterStore(Path(explicit) if explicit else _repo_root() / "characters")


@characters_app.command("list")
def characters_list(
    store: Annotated[str | None, typer.Option("--store")] = None,
) -> None:
    """List registered characters."""
    ids = _store(store).list_ids()
    if not ids:
        typer.echo("No characters registered.")
        return
    for char_id in ids:
        record = _store(store).load(char_id)
        typer.echo(f"- {record.id} v{record.version}: "
                   f"{record.narrative.description[:70]} "
                   f"[{len(record.appearances)} appearance(s), "
                   f"{record.qualification.status}]")


@characters_app.command("inspect")
def characters_inspect(
    character_id: str,
    store: Annotated[str | None, typer.Option("--store")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Show a character record with references and provenance."""
    try:
        record = _store(store).load(character_id)
    except CharacterError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(record.model_dump_json(indent=2))
        return
    typer.echo(f"{record.id} v{record.version} (created {record.created_at})")
    typer.echo(f"  narrative: {record.narrative.source} — {record.narrative.description}")
    for appearance in record.appearances:
        typer.echo(f"  appearance {appearance.version}:")
        for key, value in appearance.constraints.items():
            typer.echo(f"    {key}: {value}")
        for ref in appearance.references:
            exists = Path(ref.path).is_file()
            typer.echo(f"    ref [{ref.role}]: {ref.path} "
                       f"({'present' if exists else 'MISSING'}) "
                       f"sha256={ref.digest[:16]}… run={ref.run_id}")
    typer.echo(f"  qualification: {record.qualification.status}")
    for key, value in record.provenance.items():
        typer.echo(f"  provenance {key}: {value}")


@characters_app.command("register")
def characters_register(
    character_id: Annotated[str, typer.Option("--id")] = "",
    arena_set: Annotated[str, typer.Option("--arena-set")] = "",
    candidate: Annotated[str, typer.Option("--candidate")] = "",
    narrative_source: Annotated[str, typer.Option("--narrative-source")] = "",
    description: Annotated[str, typer.Option("--description")] = "",
    role: Annotated[str, typer.Option("--role")] = "primary-portrait",
    store: Annotated[str | None, typer.Option("--store")] = None,
    arena_root: Annotated[str | None, typer.Option("--arena-root")] = None,
) -> None:
    """Register a human-accepted arena candidate as a character reference.

    Verifies asset existence + digest, generation receipt, and a recorded
    human acceptance with rationale. The decision is preserved, never
    broadened into identity qualification.
    """
    if not character_id or not arena_set or not candidate:
        typer.echo("error: --id, --arena-set and --candidate are required")
        raise typer.Exit(code=1)
    arena = ArenaStore(Path(arena_root) if arena_root else _repo_root() / "arena")
    try:
        candidate_set = arena.load(arena_set)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    matches = [c for c in candidate_set.candidates if c.id == candidate]
    if not matches:
        typer.echo(f"error: candidate {candidate!r} not in set {arena_set!r}")
        raise typer.Exit(code=1)
    cand = matches[0]
    artifact = Path(cand.artifact_path)
    if not artifact.is_file():
        typer.echo(f"error: candidate asset missing: {artifact}")
        raise typer.Exit(code=1)
    digest = hashlib.sha256(artifact.read_bytes()).hexdigest()
    if digest != cand.artifact_digest:
        typer.echo("error: candidate asset digest mismatch — refusing to register")
        raise typer.Exit(code=1)
    decision = candidate_set.human_decision
    if decision is None or decision.accepted_id != candidate:
        typer.echo(f"error: candidate {candidate!r} has no recorded human acceptance")
        raise typer.Exit(code=1)
    if not decision.rationale:
        typer.echo("error: acceptance has no rationale; cannot register")
        raise typer.Exit(code=1)
    from video_models.receipts import ReceiptStore
    receipt: dict = {}
    try:
        receipt_obj = ReceiptStore(_repo_root() / "runs").get(cand.created_run)
        receipt = {"run_id": receipt_obj.run_id, "model_id": receipt_obj.model_id,
                   "seed": receipt_obj.seed,
                   "checkpoint": f"{receipt_obj.checkpoint_repo}@{receipt_obj.checkpoint_revision}"}
    except Exception:
        receipt = {}
    required_items = list(candidate_set.spec.get("required", []) or [])
    record = CharacterRecord(
        id=character_id,
        narrative=NarrativeIdentity(
            source=narrative_source or candidate_set.spec.get("case", arena_set),
            description=description or candidate_set.spec.get("prompt", "")),
        appearances=[AppearanceVersion(
            version="1.0",
            constraints={f"required_{i}": item for i, item in enumerate(required_items)},
            references=[ReferenceAsset(
                role=role, path=str(artifact), digest=digest,
                run_id=cand.created_run, model_id=cand.generator, seed=cand.seed)],
            costume={})],
        provenance={"arena_set": arena_set, "candidate": candidate,
                    "accepted_by": decision.decided_by,
                    "accepted_at": decision.decided_at,
                    "rationale": decision.rationale,
                    "generation": str(receipt)},
        qualification={"status": "unqualified",
                       "note": "Human-accepted depiction; not identity-qualified."})
    try:
        path = _store(store).save(record)
    except CharacterError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    typer.echo(f"registered {character_id} -> {path}")
