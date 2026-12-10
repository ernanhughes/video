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

import hashlib
import importlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

import typer
from pydantic import BaseModel

from video_harness.capabilities import describe, vocabulary
from video_harness.discovery import (
    DEFAULT_HF_HUB_ROOT,
    DEFAULT_JEVERATION_ROOT,
    discover_all,
)
from video_harness.registry import (
    CapabilityQualification,
    ModelRegistry,
    QualificationStatus,
    RegistryError,
    default_registry_path,
    entry_identity_fingerprint,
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
    typer.echo(f"  adapter:       {entry.adapter or 'none (declared capabilities only)'}"
               + (f" (version {entry.adapter_version})" if entry.adapter_version else ""))
    typer.echo(f"  installation:  {entry.installation or 'unknown'}")
    typer.echo(f"  checkpoint:    repo={entry.checkpoint.repo or 'unknown'} "
               f"revision={entry.checkpoint.revision or 'unknown'}")
    if entry.checkpoint.digests:
        typer.echo(f"  digests:       {len(entry.checkpoint.digests)} recorded "
                   f"(verified {entry.checkpoint.verified_at or 'unknown'})")
    else:
        typer.echo("  digests:       none recorded (run `video models verify`)")
    typer.echo(f"  availability:  {entry.availability.value}")
    qual_line = f"  qualification: {entry.qualification.value}"
    if entry.qualification_stale:
        qual_line += f" (STALE: {entry.qualification_stale_reason})"
    typer.echo(qual_line)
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


class Dimension(BaseModel):
    """One readiness dimension: ready True/False, or None when the
    dimension is informational rather than gating."""

    ready: bool | None
    detail: str = ""


def _adapter_available(adapter: str | None) -> Dimension:
    if not adapter:
        return Dimension(
            ready=False,
            detail="none (declared capabilities only; no executable adapter)",
        )
    module_name = f"video_models.{adapter}"
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        return Dimension(ready=False, detail=f"unimportable {module_name}: {exc}")
    version = getattr(module, "ADAPTER_VERSION", "unversioned")
    return Dimension(ready=True, detail=f"{module_name} (adapter version {version})")


def _readiness(entry, hub_roots: list[Path] | None = None) -> dict[str, Dimension]:
    """Filesystem-only readiness probe. Never loads weights or runs inference.

    `inference` is ready only when installation, checkpoint AND adapter are
    all ready. A model with no adapter is therefore never inference-ready,
    however healthy its installation looks.
    """
    dims: dict[str, Dimension] = {}
    installation = Path(entry.installation) if entry.installation else None
    install_ok = installation is not None and installation.is_dir()
    python = entry.execution.python
    python_ok = python is None or Path(python).is_file()
    dims["installation"] = Dimension(
        ready=bool(install_ok and python_ok),
        detail=(
            str(installation)
            if install_ok and python_ok
            else "; ".join(
                part for part, ok in (
                    (f"installation not found: {entry.installation or 'unknown'}", install_ok),
                    (f"missing interpreter dependency: {python}", python_ok),
                ) if not ok
            )
        ),
    )
    checkpoint_files = entry.checkpoint.files or []
    if not install_ok:
        dims["checkpoint"] = Dimension(ready=False, detail="skipped (no installation)")
    elif not checkpoint_files:
        dims["checkpoint"] = Dimension(ready=None, detail="no checkpoint files declared")
    else:
        search_roots = [installation] + list(hub_roots or [DEFAULT_HF_HUB_ROOT])
        missing = []
        for name in checkpoint_files:
            found = any(
                root.is_dir() and next(root.rglob(name), None) is not None
                for root in search_roots
            )
            if not found:
                missing.append(name)
        dims["checkpoint"] = (
            Dimension(ready=True, detail=f"{len(checkpoint_files)} files present")
            if not missing
            else Dimension(ready=False, detail=f"missing: {sorted(missing)}")
        )
    adapter_dim = _adapter_available(entry.adapter)
    dims["adapter"] = adapter_dim
    gated = [dims["installation"], dims["checkpoint"], adapter_dim]
    dims["inference"] = Dimension(
        ready=all(dim.ready for dim in gated),
        detail=(
            "installation + checkpoint + adapter all ready"
            if all(dim.ready for dim in gated)
            else "blocked: " + ", ".join(
                name for name, dim in
                (("installation", dims["installation"]),
                 ("checkpoint", dims["checkpoint"]),
                 ("adapter", adapter_dim))
                if not dim.ready
            )
        ),
    )
    gate_open = os.environ.get("VIDEO_ALLOW_GENERATIVE") == "1"
    dims["authorization"] = Dimension(
        ready=gate_open,
        detail=("gate open (VIDEO_ALLOW_GENERATIVE=1)"
                if gate_open else "gate closed (set VIDEO_ALLOW_GENERATIVE=1 to authorize)"),
    )
    qual = entry.qualification.value + (" (STALE: " + entry.qualification_stale_reason + ")"
                                        if entry.qualification_stale else "")
    dims["qualification"] = Dimension(ready=None, detail=qual)
    dims["production"] = Dimension(
        ready=bool(entry.qualification == QualificationStatus.PRODUCTION_APPROVED),
        detail=("approved" if entry.qualification == QualificationStatus.PRODUCTION_APPROVED
                else "not approved"),
    )
    return dims


@models_app.command("check")
def models_check(
    model_id: str,
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Check readiness dimension by dimension (no inference performed).

    Exit 0 only when the model is fully inference-ready (installation +
    checkpoint + executable adapter). Anything less exits 2 with the
    blocking dimensions named. An installation being present never implies
    the harness can execute the model.
    """
    path = _resolve_registry(registry)
    try:
        entry = load_registry(path).get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    dims = _readiness(entry, [Path(hub_root)])
    inference_ready = bool(dims["inference"].ready)
    if as_json:
        typer.echo(json.dumps(
            {"id": model_id, "inference_ready": inference_ready,
             "dimensions": {name: dim.model_dump() for name, dim in dims.items()}},
            indent=2))
    else:
        state = "READY FOR INFERENCE" if inference_ready else "NOT READY FOR INFERENCE"
        typer.echo(f"{model_id}: {state}")
        for name, dim in dims.items():
            flag = "ready" if dim.ready else ("n/a" if dim.ready is None else "NOT READY")
            typer.echo(f"  {name:14s} [{flag}] {dim.detail}")
    if not inference_ready:
        raise typer.Exit(code=NOT_READY_EXIT)


def _digest_cache_path(registry_path: Path, explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    return registry_path.parent / "checkpoint-digests.json"


def _load_digest_cache(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_digest_cache(path: Path, cache: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cache, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@models_app.command("verify")
def models_verify(
    model_id: str,
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    digest_cache: Annotated[str | None, typer.Option("--digest-cache")] = None,
    refresh: Annotated[bool, typer.Option("--refresh", help="Rehash even when the cache is fresh.")] = False,
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Verify checkpoint identity (explicit digest operation, cached).

    Hashes only the declared checkpoint files — never whole directories —
    and caches by (size, mtime) so routine use stays cheap. Findings are
    persisted into the registry entry (digests + verified_at); if the
    identity moved under an existing qualification, the entry is marked
    stale. Exit 0 verified / 2 problems / 1 registry error.
    """
    path = _resolve_registry(registry)
    try:
        reg = load_registry(path)
        entry = reg.get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    search_roots = [Path(entry.installation)] if entry.installation else []
    search_roots.append(Path(hub_root))
    cache_path = _digest_cache_path(path, digest_cache)
    cache = _load_digest_cache(cache_path)
    results: dict[str, dict] = {}
    previous = dict(entry.checkpoint.digests)
    for name in entry.checkpoint.files or []:
        target = next(
            (cand for root in search_roots if root.is_dir() for cand in [next(root.rglob(name), None)] if cand),
            None,
        )
        if target is None:
            results[name] = {"status": "missing", "detail": "not found under installation or hub root"}
            continue
        try:
            stat = target.stat()
        except OSError as exc:
            results[name] = {"status": "error", "detail": str(exc)}
            continue
        cached = cache.get(str(target))
        if (not refresh and cached and cached.get("size") == stat.st_size
                and cached.get("mtime") == stat.st_mtime):
            digest = cached["sha256"]
            results[name] = {"status": "cached", "sha256": digest,
                             "resolved": str(target)}
        else:
            digest = _hash_file(target)
            cache[str(target)] = {"size": stat.st_size, "mtime": stat.st_mtime, "sha256": digest}
            status = "ok" if previous.get(name) in (None, digest) else "changed"
            results[name] = {"status": status, "sha256": digest,
                             "resolved": str(target),
                             **({"previous": previous[name]} if status == "changed" else {})}
    entry.checkpoint.digests = {
        name: info["sha256"] for name, info in results.items() if "sha256" in info
    }
    entry.checkpoint.verified_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    became_stale = entry.mark_stale_if_identity_changed()
    _save_digest_cache(cache_path, cache)
    save_registry(reg, path)
    problems = {name: info for name, info in results.items() if info["status"] in ("missing", "error", "changed")}
    if as_json:
        typer.echo(json.dumps({"id": model_id, "verified_at": entry.checkpoint.verified_at,
                               "stale": entry.qualification_stale, "files": results}, indent=2))
    else:
        typer.echo(f"{model_id}: checkpoint verification ({len(results)} declared files)")
        for name, info in results.items():
            extra = f" sha256={info['sha256'][:16]}…" if "sha256" in info else ""
            typer.echo(f"  {name}: {info['status'].upper()}{extra}")
            if info["status"] in ("missing", "error"):
                typer.echo(f"    {info.get('detail', '')}")
        if became_stale:
            typer.echo(f"  STALE: {entry.qualification_stale_reason}")
    if problems:
        raise typer.Exit(code=NOT_READY_EXIT)


@models_app.command("qualify")
def models_qualify(
    model_id: str,
    status: Annotated[QualificationStatus, typer.Option("--status", help="Qualification status to record.")] = QualificationStatus.OWNER_DEMONSTRATED,
    evidence: Annotated[list[str] | None, typer.Option("--evidence", help="Evidence reference (repeatable).")] = None,
    capability: Annotated[list[str] | None, typer.Option("--capability", help="Capability to qualify (repeatable; default: whole model).")] = None,
    note: Annotated[str, typer.Option("--note")] = "",
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
) -> None:
    """Record qualification bound to the current identity.

    Evidence is required for anything above unqualified; refs that look
    like paths must exist. The current identity snapshot is bound at
    record time — later identity moves mark the entry stale instead of
    silently inheriting the verdict.
    """
    path = _resolve_registry(registry)
    try:
        reg = load_registry(path)
        entry = reg.get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    refs = list(evidence or [])
    if status != QualificationStatus.UNQUALIFIED and not refs:
        typer.echo(f"error: --evidence is required for status {status.value}")
        raise typer.Exit(code=1)
    for ref in refs:
        looks_like_path = any(sep in ref for sep in ("/", "\\")) or "." in ref.rsplit("\\", 1)[-1].rsplit("/", 1)[-1]
        if looks_like_path and not Path(ref).exists():
            typer.echo(f"error: evidence path does not exist: {ref}")
            raise typer.Exit(code=1)
    fingerprint = entry_identity_fingerprint(entry)
    if capability:
        declared = {str(item.value) for item in entry.capabilities}
        for cap in capability:
            if cap not in declared:
                typer.echo(f"error: {cap!r} is not a declared capability of {model_id}")
                raise typer.Exit(code=1)
            entry.capability_qualification[cap] = CapabilityQualification(
                status=status, identity_fingerprint=fingerprint, evidence_refs=refs)
        typer.echo(f"{model_id}: qualified {sorted(capability)} -> {status.value}")
    else:
        entry.qualification = status
        entry.evidence_refs = refs
        if note:
            entry.notes = (entry.notes + "\n" if entry.notes else "") + note
        typer.echo(f"{model_id}: qualification -> {status.value}")
    entry.qualified_identity = entry.current_identity()
    entry.qualification_stale = False
    entry.qualification_stale_reason = ""
    save_registry(reg, path)
    typer.echo(f"bound to identity {fingerprint} (registry saved)")


@models_app.command("leases")
def models_leases(
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
) -> None:
    """Show GPU lease state and free memory (read-only)."""
    from video_harness import leases as lease_mod

    root = (Path(runs_root) / ".leases"
            if runs_root else _repo_root() / "runs" / ".leases")
    lease = lease_mod.read_lease(root)
    free = lease_mod.gpu_free_mb()
    if lease is None:
        typer.echo("GPU lease: free")
    else:
        typer.echo(f"GPU lease: held by {lease.owner} (model {lease.model_id}, "
                   f"heartbeat {lease.heartbeat_at})")
    typer.echo(f"GPU free: {free:.0f} MiB" if free is not None else "GPU free: unknown")


@models_app.command("benchmark")
def models_benchmark(
    model_id: str,
    case: Annotated[list[str] | None, typer.Option("--case", help="Benchmark case id (repeatable).")] = None,
    all_cases: Annotated[bool, typer.Option("--all", help="Run every benchmark case.")] = False,
    seed: Annotated[int, typer.Option("--seed")] = 7,
    authorize: Annotated[bool, typer.Option("--authorize", help="Confirm real inference.")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry", help="Registry JSON path.")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    benchmarks_root: Annotated[str | None, typer.Option("--benchmarks-root")] = None,
    as_json: Annotated[bool, typer.Option("--json", help="Emit machine-readable JSON.")] = False,
) -> None:
    """Run visual benchmark cases through a registered model (real inference).

    Outputs land in benchmarks/visual/v0.1/outputs/<model>/; receipts in runs/.
    Requires --authorize AND VIDEO_ALLOW_GENERATIVE=1.
    """
    import shutil
    import uuid

    from video_cli.generate import _build_adapter, _require_authorization
    from video_runtime.providers import GenerationRequest, GenerationStatus, ResourceBudget

    _require_authorization(authorize)
    bench_root = Path(benchmarks_root) if benchmarks_root else _repo_root() / "benchmarks" / "visual" / "v0.1"
    cases_path = bench_root / "cases.json"
    if not cases_path.is_file():
        typer.echo(f"error: benchmark corpus not found: {cases_path}")
        raise typer.Exit(code=1)
    try:
        corpus = json.loads(cases_path.read_text(encoding="utf-8"))
    except ValueError as exc:
        typer.echo(f"error: invalid benchmark corpus: {exc}")
        raise typer.Exit(code=1)
    cases = corpus.get("cases", [])
    wanted = set(case or [])
    if all_cases or not wanted:
        selected = cases
    else:
        selected = [item for item in cases if item["id"] in wanted]
        unknown = wanted - {item["id"] for item in cases}
        if unknown:
            typer.echo(f"error: unknown benchmark cases: {sorted(unknown)}")
            raise typer.Exit(code=1)
    if not selected:
        typer.echo("error: no benchmark cases selected")
        raise typer.Exit(code=1)
    adapter, _entry = _build_adapter(model_id, registry, hub_root, runs_root)
    from video_runtime.providers import GuardedProvider
    outputs_root = bench_root / "outputs" / model_id
    summary: list[dict] = []
    for item in selected:
        request = GenerationRequest(
            id=f"bench-{item['id']}-{seed}-{uuid.uuid4().hex[:6]}",
            kind="image", prompt=item["prompt"], seed=seed,
            conditioning={"jeveration_task": "text_to_image",
                          "benchmark_case": item["id"],
                          "benchmark_corpus": corpus.get("version", "?")},
            budget=ResourceBudget(max_wall_s=max_wall_s),
        )
        result = GuardedProvider(adapter).submit(request, allow_inference=True)
        destination: str | None = None
        if result.status == GenerationStatus.SUCCEEDED and result.outputs:
            outputs_root.mkdir(parents=True, exist_ok=True)
            destination = str(outputs_root / f"{item['id']}.png")
            shutil.copy2(result.outputs[0], destination)
        summary.append({"case": item["id"], "status": result.status.value,
                        "output": destination, "error": result.error})
        typer.echo(f"{item['id']}: {result.status.value}"
                   + (f" -> {destination}" if destination else f" ({result.error})"))
    if as_json:
        typer.echo(json.dumps({"model": model_id, "seed": seed, "cases": summary}, indent=2))
    if any(item["status"] != GenerationStatus.SUCCEEDED.value for item in summary):
        raise typer.Exit(code=2)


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
