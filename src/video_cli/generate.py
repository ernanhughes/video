"""VIDEO-HARNESS VH-02: generation and run-inspection CLI.

- `video generate image|dense` executes through the registry + GuardedProvider.
  Real inference needs BOTH `--authorize` and `VIDEO_ALLOW_GENERATIVE=1`.
- `video runs list|inspect` reads the receipt store. No inference anywhere here.
- Exit codes: 0 ok; 1 registry/usage/adapter errors; 2 refused/failed/timeout.
"""

from __future__ import annotations

import json
import os
import shutil
import uuid
from pathlib import Path
from typing import Annotated

import typer

from video_harness.discovery import DEFAULT_HF_HUB_ROOT
from video_harness.registry import RegistryError, default_registry_path, load_registry
from video_models.jeveration import (
    ADAPTER_VERSION,
    DENSE_TASKS,
    GATE_ENV_VAR,
    I2I_TASKS,
    DensePredictionRequest,
    JeverationAdapter,
)
from video_models.receipts import ReceiptStore
from video_runtime.providers import GenerationRequest, GenerationStatus, GuardedProvider

generate_app = typer.Typer(no_args_is_help=True, help="Generate media through registered models.")
runs_app = typer.Typer(no_args_is_help=True, help="Inspect execution receipts.")

SUPPORTED_ADAPTERS = ("jeveration",)


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _resolve(p: str | None, default: Path) -> Path:
    return Path(p) if p else default


def _find_checkpoint_file(name: str, roots: list[Path]) -> Path | None:
    for root in roots:
        if not root.is_dir():
            continue
        found = next(root.rglob(name), None)
        if found is not None:
            return found
    return None


def _build_adapter(model_id: str, registry: str | None, hub_root: str,
                   runs_root: str | None) -> tuple[JeverationAdapter, object]:
    reg_path = Path(registry) if registry else default_registry_path(_repo_root())
    try:
        entry = load_registry(reg_path).get(model_id)
    except RegistryError as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if entry.adapter not in SUPPORTED_ADAPTERS:
        typer.echo(f"error: {model_id} has no executable adapter "
                   f"(adapter={entry.adapter or 'none'}); VH-02 supports: {list(SUPPORTED_ADAPTERS)}")
        raise typer.Exit(code=1)
    installation = Path(entry.installation) if entry.installation else None
    if installation is None or not installation.is_dir():
        typer.echo(f"error: installation not found: {entry.installation or 'unknown'}")
        raise typer.Exit(code=1)
    python = Path(entry.execution.python) if entry.execution.python else None
    if python is None:
        python = installation / ".venv" / "Scripts" / "python.exe"
    if not python.is_file():
        typer.echo(f"error: adapter interpreter not found: {python}")
        raise typer.Exit(code=1)
    search_roots = [installation, Path(hub_root)]
    resolved: dict[str, Path] = {}
    for name in entry.checkpoint.files or []:
        found = _find_checkpoint_file(name, search_roots)
        if found is None:
            typer.echo(f"error: checkpoint file not found: {name}")
            raise typer.Exit(code=1)
        resolved[name] = found

    def pick(*names: str) -> Path:
        for name in names:
            if name in resolved:
                return resolved[name]
        raise typer.Exit(code=1)

    try:
        weights = pick("jeveration.pt")
        decoder = pick("decoder512.pt")
        source_decoder = pick("source_decoder512.pt")
    except typer.Exit:
        typer.echo("error: expected checkpoint files jeveration.pt / decoder512.pt / source_decoder512.pt")
        raise
    receipts = ReceiptStore(_resolve(runs_root, _repo_root() / "runs"))
    adapter = JeverationAdapter(
        installation=installation, python=python,
        weights=weights, decoder=decoder, source_decoder=source_decoder,
        receipts=receipts, model_id=entry.id,
        checkpoint_repo=entry.checkpoint.repo,
        checkpoint_revision=entry.checkpoint.revision,
        checkpoint_digests=dict(entry.checkpoint.digests))
    return adapter, entry


def _require_authorization(authorize: bool) -> None:
    if not authorize or os.environ.get(GATE_ENV_VAR) != "1":
        typer.echo(
            f"refused: real inference needs --authorize AND {GATE_ENV_VAR}=1 "
            f"(env is {'set' if os.environ.get(GATE_ENV_VAR) == '1' else 'NOT set'})")
        raise typer.Exit(code=2)


def _run_receipt(adapter, result) -> tuple[str | None, Path | None]:
    """Locate the receipt for a result via provenance, falling back to the
    store index. Returns (None, None) when nothing was recorded — e.g. the
    policy gate refused before the adapter ran."""
    run_id = None
    try:
        run_id = (result.provenance.params or {}).get("run_id")
    except AttributeError:
        run_id = None
    if not run_id:
        ids = adapter.receipts.list_ids()
        run_id = ids[-1] if ids else None
    if run_id is None:
        return None, None
    return run_id, adapter.receipts.root / run_id / "receipt.json"


@generate_app.command("image")
def generate_image(
    model: Annotated[str, typer.Option("--model")],
    prompt: Annotated[str, typer.Option("--prompt")],
    task: Annotated[str, typer.Option("--task")] = "text_to_image",
    input: Annotated[str | None, typer.Option("--input", help="Source image for structural tasks.")] = None,
    seed: Annotated[int, typer.Option("--seed")] = 0,
    out: Annotated[str | None, typer.Option("--out", help="Copy the output image here.")] = None,
    from_photo: Annotated[bool, typer.Option("--from-photo", help="hed/depth: compute the map from a photo first.")] = False,
    authorize: Annotated[bool, typer.Option("--authorize", help="Confirm real inference.")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Generate an image. Tasks: text_to_image, hed, depth, colorize, anime, ghibli, watercolor."""
    _require_authorization(authorize)
    allowed = ["text_to_image", *I2I_TASKS]
    if task not in allowed:
        typer.echo(f"error: unknown task {task!r}; supported: {allowed}")
        raise typer.Exit(code=1)
    adapter, _entry = _build_adapter(model, registry, hub_root, runs_root)
    from video_runtime.providers import ResourceBudget
    source_media: str | None = None
    if input is not None:
        resolved = Path(input)
        if not resolved.is_absolute():
            resolved = Path.cwd() / resolved
        if not resolved.is_file():
            typer.echo(f"error: input image not found: {input}")
            raise typer.Exit(code=1)
        source_media = str(resolved)
    request = GenerationRequest(
        id=f"gen-{uuid.uuid4().hex[:8]}", kind="image", prompt=prompt,
        source_media=source_media, seed=seed,
        conditioning={"jeveration_task": task, "from_photo": from_photo},
        budget=ResourceBudget(max_wall_s=max_wall_s),
    )
    result = GuardedProvider(adapter).submit(request, allow_inference=True)
    receipt_id, receipt_path = _run_receipt(adapter, result)
    if as_json:
        typer.echo(json.dumps({
            "status": result.status.value, "outputs": result.outputs,
            "error": result.error, "wall_s": result.cost.wall_s,
            "run_id": receipt_id,
            "receipt": str(receipt_path) if receipt_path else None}, indent=2))
    else:
        typer.echo(f"status: {result.status.value}")
        for output in result.outputs:
            typer.echo(f"output: {output}")
        if result.error:
            typer.echo(f"error: {result.error}")
        if receipt_path is not None:
            typer.echo(f"receipt: {receipt_path} (run {receipt_id})")
        else:
            typer.echo("receipt: none recorded (refused before adapter execution)")
    if out and result.status == GenerationStatus.SUCCEEDED and result.outputs:
        destination = Path(out)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(result.outputs[0], destination)
        typer.echo(f"copied: {destination}")
    if result.status != GenerationStatus.SUCCEEDED:
        raise typer.Exit(code=2)


@generate_app.command("dense")
def generate_dense(
    model: Annotated[str, typer.Option("--model")],
    image: Annotated[str, typer.Option("--image")],
    tasks: Annotated[str, typer.Option("--tasks", help="Comma list of seg,depth,normal.")] = "seg,depth,normal",
    authorize: Annotated[bool, typer.Option("--authorize")] = False,
    max_wall_s: Annotated[float, typer.Option("--max-wall-s")] = 1800.0,
    registry: Annotated[str | None, typer.Option("--registry")] = None,
    hub_root: Annotated[str, typer.Option("--hub-root")] = str(DEFAULT_HF_HUB_ROOT),
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Dense prediction (segmentation / depth / normals; indoor-scene scope)."""
    _require_authorization(authorize)
    wanted = [task.strip() for task in tasks.split(",") if task.strip()]
    unknown = [task for task in wanted if task not in DENSE_TASKS]
    if unknown:
        typer.echo(f"error: unknown dense tasks {unknown}; supported: {list(DENSE_TASKS)}")
        raise typer.Exit(code=1)
    adapter, _entry = _build_adapter(model, registry, hub_root, runs_root)
    resolved_image = Path(image)
    if not resolved_image.is_absolute():
        resolved_image = Path.cwd() / resolved_image
    result = adapter.predict_dense(
        DensePredictionRequest(id=f"dense-{uuid.uuid4().hex[:8]}", image=str(resolved_image),
                               tasks=wanted, budget_s=max_wall_s),
        allow_inference=True)
    receipt_id, receipt_path = _run_receipt(adapter, result)
    if as_json:
        typer.echo(json.dumps({
            "status": result.status.value, "outputs": result.outputs,
            "error": result.error, "wall_s": result.cost.wall_s,
            "run_id": receipt_id,
            "receipt": str(receipt_path) if receipt_path else None}, indent=2))
    else:
        typer.echo(f"status: {result.status.value}")
        for task, paths in result.outputs.items():
            for path in paths:
                typer.echo(f"output [{task}]: {path}")
        if result.error:
            typer.echo(f"error: {result.error}")
        if receipt_path is not None:
            typer.echo(f"receipt: {receipt_path} (run {receipt_id})")
        else:
            typer.echo("receipt: none recorded (refused before adapter execution)")
    if result.status != GenerationStatus.SUCCEEDED:
        raise typer.Exit(code=2)


@runs_app.command("list")
def runs_list(
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """List execution runs (newest last)."""
    store = ReceiptStore(_resolve(runs_root, _repo_root() / "runs"))
    ids = store.list_ids()
    if as_json:
        typer.echo(json.dumps(ids, indent=2))
        return
    if not ids:
        typer.echo("No runs recorded.")
        return
    for run_id in ids:
        try:
            receipt = store.get(run_id)
            typer.echo(f"- {run_id}: {receipt.exit_status} "
                       f"capability={receipt.capability or '?'} "
                       f"wall_s={receipt.wall_s if receipt.wall_s is not None else '?'}")
        except Exception:
            typer.echo(f"- {run_id}: (unreadable receipt)")


@runs_app.command("assess")
def runs_assess(
    run_id: str,
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Measurable technical checks on a run's outputs. Never semantic scores.

    Checks per file: exists, digest matches the receipt, decodable image
    (PNG/JPG), dimensions vs requested, channel count, non-blank; NumPy
    arrays: loadable, no NaN, sane shape. Anything unmeasurable is reported
    as NOT_EVALUATED, never guessed. Exit 0 all pass / 2 any failure.
    """
    import numpy as np

    try:
        import cv2
    except ImportError:
        cv2 = None
    store = ReceiptStore(_resolve(runs_root, _repo_root() / "runs"))
    try:
        receipt = store.get(run_id)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    from video_models.receipts import sha256_file

    findings: list[dict] = []
    for path_str in receipt.output_paths:
        path = Path(path_str)
        entry: dict = {"file": path.name, "checks": {}}
        if not path.is_file():
            entry["checks"]["exists"] = "FAIL"
            findings.append(entry)
            continue
        entry["checks"]["exists"] = "PASS"
        expected = receipt.output_digests.get(path.name)
        if expected is None:
            entry["checks"]["digest_match"] = "NOT_EVALUATED"
        else:
            try:
                entry["checks"]["digest_match"] = (
                    "PASS" if sha256_file(path) == expected else "FAIL")
            except OSError:
                entry["checks"]["digest_match"] = "FAIL"
        suffix = path.suffix.lower()
        if suffix in (".png", ".jpg", ".jpeg", ".webp"):
            if cv2 is None:
                entry["checks"]["decodable"] = "NOT_EVALUATED"
            else:
                image = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
                if image is None:
                    entry["checks"]["decodable"] = "FAIL"
                else:
                    entry["checks"]["decodable"] = "PASS"
                    height, width = image.shape[0], image.shape[1]
                    channels = 1 if image.ndim == 2 else image.shape[2]
                    entry["dimensions"] = [width, height, channels]
                    if receipt.requested_dimensions and len(receipt.requested_dimensions) == 2:
                        want_w, want_h = receipt.requested_dimensions
                        entry["checks"]["dimensions_match"] = (
                            "PASS" if (width, height) == (want_w, want_h) else "FAIL")
                    entry["checks"]["channels_sane"] = (
                        "PASS" if channels in (1, 3, 4) else "FAIL")
                    entry["checks"]["non_blank"] = (
                        "PASS" if float(image.std()) >= 2.0 else "FAIL")
        elif suffix == ".npy":
            try:
                array = np.load(str(path))
            except (OSError, ValueError):
                entry["checks"]["loadable"] = "FAIL"
            else:
                entry["checks"]["loadable"] = "PASS"
                entry["shape"] = list(array.shape)
                entry["dtype"] = str(array.dtype)
                if np.issubdtype(array.dtype, np.floating):
                    nan_frac = float(np.isnan(array).mean()) if array.size else 0.0
                    entry["checks"]["no_nan"] = "PASS" if nan_frac == 0.0 else "FAIL"
                else:
                    entry["checks"]["no_nan"] = "NOT_EVALUATED"
        else:
            entry["checks"]["format_supported"] = "NOT_EVALUATED"
        findings.append(entry)
    failed = any("FAIL" in item["checks"].values() for item in findings)
    if as_json:
        typer.echo(json.dumps({"run_id": run_id, "findings": findings,
                               "verdict": "FAIL" if failed else "PASS"}, indent=2))
    else:
        typer.echo(f"assessment for {run_id}: {'FAIL' if failed else 'PASS'}")
        for item in findings:
            typer.echo(f"  {item['file']}: " + ", ".join(
                f"{name}={state}" for name, state in item["checks"].items()))
    if failed:
        raise typer.Exit(code=2)


@runs_app.command("inspect")
def runs_inspect(    run_id: str,
    runs_root: Annotated[str | None, typer.Option("--runs-root")] = None,
    as_json: Annotated[bool, typer.Option("--json")] = False,
) -> None:
    """Show one execution receipt."""
    store = ReceiptStore(_resolve(runs_root, _repo_root() / "runs"))
    try:
        receipt = store.get(run_id)
    except Exception as exc:
        typer.echo(str(exc))
        raise typer.Exit(code=1) from exc
    if as_json:
        typer.echo(receipt.model_dump_json(indent=2))
        return
    typer.echo(f"run: {receipt.run_id} [{receipt.evidence_kind}]")
    typer.echo(f"  request:   {receipt.request_id} (fingerprint {receipt.request_fingerprint})")
    typer.echo(f"  model:     {receipt.model_id} via {receipt.adapter} {receipt.adapter_version}")
    typer.echo(f"  checkpoint: {receipt.checkpoint_repo or '?'} rev={receipt.checkpoint_revision or '?'}")
    typer.echo(f"  capability: {receipt.capability}")
    typer.echo(f"  seed: {receipt.seed}  wall_s: {receipt.wall_s}  "
               f"peak_gpu_mb={receipt.peak_gpu_mem_mb} "
               f"(total peak {receipt.peak_total_gpu_mem_mb} "
               f"from baseline {receipt.baseline_total_gpu_mem_mb})")
    typer.echo(f"  status: {receipt.exit_status} (exit {receipt.exit_code})")
    if receipt.error:
        typer.echo(f"  error: {receipt.error}")
    for path in receipt.output_paths:
        typer.echo(f"  output: {path}")
    if receipt.output_digests:
        for name, digest in receipt.output_digests.items():
            typer.echo(f"    digest {name}: {digest[:16]}…")
    typer.echo(f"  cleanup: {'verified' if receipt.cleanup_verified else 'UNVERIFIED'} "
               f"({receipt.cleanup_note})")
    typer.echo(f"  authorized: {receipt.authorized_by}")
