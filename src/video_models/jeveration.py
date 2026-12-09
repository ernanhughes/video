"""VIDEO-HARNESS VH-02: Jeveration model adapter (isolated subprocess).

The adapter is a `Provider`: it accepts `GenerationRequest` and returns
`GenerationResult`, reusing the existing generation contracts. Execution
goes through `execution.run_isolated` — one forward pass per image via the
shipped Jeveration CLIs in the model's private venv. No torch, no
Jeveration imports, no provider SDK in this process.

Capability mapping (verified against C:/tools/Jeveration source):

- text_to_image            -> generate.py
- edge_to_image (hed)      -> image_to_image.py --task hed
- depth_to_image (depth)   -> image_to_image.py --task depth
- colorize                 -> image_to_image.py --task colorize
- style_transfer           -> image_to_image.py --task anime|ghibli|watercolor
- vision.segmentation/depth/surface_normals -> dense_predict.py (separate
  narrow contract: DensePredictionRequest/Result, never misrepresented
  as ordinary artwork)
"""

from __future__ import annotations

import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from video_runtime.providers import (
    GenerationRequest,
    GenerationResult,
    GenerationStatus,
    Provenance,
    Cost,
)

from .execution import (
    ExecutionError,
    publish_outputs,
    run_isolated,
)
from .receipts import ExecutionReceipt, ReceiptStore, sha256_file

ADAPTER_VERSION = "0.1"

CAPABILITY_TASK = {
    "image.text_to_image": "text_to_image",
    "image.edge_to_image": "hed",
    "image.depth_to_image": "depth",
    "image.colorize": "colorize",
    "image.style_transfer": None,  # style chosen per request (anime|ghibli|watercolor)
}
STYLE_TASKS = ("anime", "ghibli", "watercolor")
I2I_TASKS = ("hed", "depth", "colorize", *STYLE_TASKS)
DENSE_TASKS = ("seg", "depth", "normal")

GATE_ENV_VAR = "VIDEO_ALLOW_GENERATIVE"


class AdapterError(RuntimeError):
    pass


class DensePredictionRequest(BaseModel):
    id: str = Field(min_length=1)
    image: str = Field(min_length=1)
    tasks: list[str] = Field(min_length=1)
    budget_s: float = Field(default=600.0, gt=0)


class DensePredictionResult(BaseModel):
    request_id: str
    status: GenerationStatus
    outputs: dict[str, list[str]] = Field(default_factory=dict)
    provenance: Provenance = Field(default_factory=lambda: Provenance(provider="jeveration"))
    cost: Cost = Field(default_factory=Cost)
    error: str | None = None


class JeverationAdapter:
    """Isolated-subprocess adapter. Construct from a registry entry."""

    name = "jeveration"

    def __init__(
        self,
        *,
        installation: Path,
        python: Path,
        weights: Path,
        decoder: Path,
        source_decoder: Path,
        receipts: ReceiptStore,
        model_id: str = "jeveration-local",
        checkpoint_repo: str | None = None,
        checkpoint_revision: str | None = None,
        checkpoint_digests: dict[str, str] | None = None,
        evidence_kind: str = "real",
    ):
        self.installation = installation
        self.python = python
        self.weights = weights
        self.decoder = decoder
        self.source_decoder = source_decoder
        self.receipts = receipts
        self.model_id = model_id
        self.checkpoint_repo = checkpoint_repo
        self.checkpoint_revision = checkpoint_revision
        self.checkpoint_digests = dict(checkpoint_digests or {})
        self.evidence_kind = evidence_kind
        missing = [label for label, path in (
            ("installation", installation),
            ("python", python),
            ("weights", weights),
            ("decoder", decoder),
            ("source_decoder", source_decoder),
        ) if not path.exists()]
        if missing:
            raise AdapterError(f"jeveration adapter paths missing: {missing}")

    def _prov(self, run_id: str, seed: int | None = None, **params: object) -> Provenance:
        """Provenance that always carries the run id, so callers can locate
        the receipt without relying on store ordering."""
        return Provenance(provider=self.name, seed=seed,
                          params={"run_id": run_id, **params})

    def capabilities(self) -> dict[str, Any]:
        return {
            "image": ["text_to_image"] + list(I2I_TASKS),
            "vision": [{"task": task, "scope": "indoor scenes (NYUv2-style)"} for task in DENSE_TASKS],
            "adapter_version": ADAPTER_VERSION,
        }

    # -- Provider protocol -------------------------------------------------
    def submit(self, request: GenerationRequest, *, allow_inference: bool = False) -> GenerationResult:
        run_id = ExecutionReceipt.new_id()
        run_dir = self.receipts.run_dir(run_id)
        base_receipt = {
            "run_id": run_id,
            "request_id": request.id,
            "request_fingerprint": request.fingerprint,
            "model_id": self.model_id,
            "adapter": self.name,
            "adapter_version": ADAPTER_VERSION,
            "checkpoint_repo": self.checkpoint_repo,
            "checkpoint_revision": self.checkpoint_revision,
            "checkpoint_digests": dict(self.checkpoint_digests),
            "prompt": request.prompt,
            "conditioning": dict(request.conditioning),
            "seed": request.seed,
            "execution_environment": {
                "mode": "isolated_process",
                "device": "cuda",
                "python": str(self.python),
                "installation": str(self.installation),
            },
            "evidence_kind": self.evidence_kind,
        }
        if not allow_inference or os.environ.get(GATE_ENV_VAR) != "1":
            receipt = ExecutionReceipt(
                **base_receipt,
                authorized_by="refused",
                exit_status="refused",
                error=(f"generative inference not authorized: pass allow_inference=True "
                       f"and set {GATE_ENV_VAR}=1"),
            )
            self.receipts.save(receipt)
            from video_runtime.providers import GenerationResult as GR
            return GR(request_id=request.id, status=GenerationStatus.REFUSED,
                      outputs=[], provenance=self._prov(run_id),
                      error=receipt.error)
        try:
            task, argv, expected, seed, dims = self._plan_generation(request, run_dir)
        except AdapterError as exc:
            receipt = ExecutionReceipt(
                **base_receipt,
                authorized_by=f"{GATE_ENV_VAR}=1 + allow_inference=True",
                exit_status="failed", error=str(exc),
            )
            self.receipts.save(receipt)
            return GenerationResult(request_id=request.id, status=GenerationStatus.FAILED,
                                    outputs=[], provenance=self._prov(run_id),
                                    error=str(exc))
        receipt_extra = {"capability": task, "requested_dimensions": dims,
                         "authorized_by": f"{GATE_ENV_VAR}=1 + allow_inference=True"}
        started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            outcome = run_isolated(argv=argv, run_dir=run_dir,
                                   timeout_s=request.budget.max_wall_s,
                                   cooldown_adapter=self.name)
        except ExecutionError as exc:
            receipt = ExecutionReceipt(**base_receipt, **receipt_extra, started_at=started,
                                       ended_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                       exit_status="refused", error=str(exc))
            self.receipts.save(receipt)
            return GenerationResult(request_id=request.id, status=GenerationStatus.REFUSED,
                                    outputs=[], provenance=self._prov(run_id),
                                    error=str(exc))
        ended = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if outcome.timed_out:
            receipt = ExecutionReceipt(
                **base_receipt, **receipt_extra, started_at=started, ended_at=ended,
                **_outcome_measurements(outcome),
                exit_status="timeout", exit_code=outcome.exit_code,
                error=f"generation timed out after {request.budget.max_wall_s:g}s",
                cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
            self.receipts.save(receipt)
            return GenerationResult(request_id=request.id, status=GenerationStatus.TIMEOUT,
                                    outputs=[], provenance=self._prov(run_id),
                                    cost=Cost(wall_s=outcome.wall_s),
                                    error=receipt.error)
        if outcome.exit_code != 0:
            stderr_tail = _tail(outcome.stderr_path)
            receipt = ExecutionReceipt(
                **base_receipt, **receipt_extra, started_at=started, ended_at=ended,
                **_outcome_measurements(outcome),
                exit_status="failed", exit_code=outcome.exit_code,
                error=f"jeveration exited {outcome.exit_code}: {stderr_tail}",
                cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
            self.receipts.save(receipt)
            return GenerationResult(request_id=request.id, status=GenerationStatus.FAILED,
                                    outputs=[], provenance=self._prov(run_id),
                                    cost=Cost(wall_s=outcome.wall_s),
                                    error=receipt.error)
        staging = run_dir / "staging"
        try:
            published = publish_outputs(staging, run_dir / "outputs", expected)
            for path in published:
                _validate_png(path)
        except (ExecutionError, AdapterError) as exc:
            receipt = ExecutionReceipt(
                **base_receipt, **receipt_extra, started_at=started, ended_at=ended,
                **_outcome_measurements(outcome),
                exit_status="failed", exit_code=outcome.exit_code,
                error=f"output validation failed: {exc}",
                cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
            self.receipts.save(receipt)
            return GenerationResult(request_id=request.id, status=GenerationStatus.FAILED,
                                    outputs=[], provenance=self._prov(run_id),
                                    cost=Cost(wall_s=outcome.wall_s),
                                    error=receipt.error)
        digests = {path.name: sha256_file(path) for path in published}
        receipt = ExecutionReceipt(
            **base_receipt, **receipt_extra, started_at=started, ended_at=ended,
            **{**_outcome_measurements(outcome), "measurement_notes": outcome.gpu_note + (
                "; load/inference split not observable via CLI (single forward pass per image)")},
            exit_status="succeeded", exit_code=outcome.exit_code,
            output_paths=[str(path) for path in published], output_digests=digests,
            cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
        self.receipts.save(receipt)
        return GenerationResult(
            request_id=request.id, status=GenerationStatus.SUCCEEDED,
            outputs=[str(path) for path in published],
            provenance=self._prov(run_id, seed=seed, task=task,
                                  adapter_version=ADAPTER_VERSION),
            cost=Cost(wall_s=outcome.wall_s))

    def _plan_generation(
        self, request: GenerationRequest, run_dir: Path
    ) -> tuple[str, list[str], list[str], int | None, list[int] | None]:
        if request.kind != "image":
            raise AdapterError(
                f"jeveration adapter handles kind=image only, got {request.kind!r}")
        task = str(request.conditioning.get("jeveration_task", "text_to_image"))
        seed = request.seed if request.seed is not None else 0
        dims = [request.width, request.height] if request.width and request.height else [512, 512]
        staging = run_dir / "staging"
        staging.mkdir(parents=True, exist_ok=True)
        if task == "text_to_image":
            argv = [str(self.python), str(self.installation / "generate.py"),
                    "--weights", str(self.weights), "--decoder", str(self.decoder),
                    "--prompt", request.prompt, "--seed", str(seed),
                    "--out", str(staging)]
            return task, argv, ["00000.png"], seed, dims
        if task in I2I_TASKS:
            source = request.source_media
            if not source or not Path(source).is_file():
                raise AdapterError(f"task {task!r} requires an existing source_media image")
            argv = [str(self.python), str(self.installation / "image_to_image.py"),
                    "--weights", str(self.weights),
                    "--source-decoder", str(self.source_decoder),
                    "--task", task, "--image", str(source),
                    "--caption", request.prompt, "--seed", str(seed),
                    "--out", str(staging / "output.png")]
            if task in ("hed", "depth") and request.conditioning.get("from_photo"):
                argv.append("--from-photo")
            return f"image.{task}" if task in ("hed", "depth", "colorize") else f"image.style({task})", argv, ["output.png"], seed, dims
        raise AdapterError(
            f"unsupported jeveration task {task!r}; implemented: text_to_image, {', '.join(I2I_TASKS)}")

    # -- dense prediction (narrow contract) ----------------------------------
    def predict_dense(self, request: DensePredictionRequest,
                      *, allow_inference: bool = False) -> DensePredictionResult:
        run_id = ExecutionReceipt.new_id()
        run_dir = self.receipts.run_dir(run_id)
        base = {
            "run_id": run_id, "request_id": request.id, "model_id": self.model_id,
            "adapter": self.name, "adapter_version": ADAPTER_VERSION,
            "checkpoint_repo": self.checkpoint_repo,
            "checkpoint_revision": self.checkpoint_revision,
            "checkpoint_digests": dict(self.checkpoint_digests),
            "capability": "vision.dense(" + ",".join(request.tasks) + ")",
            "prompt": f"dense prediction on {request.image}",
            "execution_environment": {"mode": "isolated_process", "device": "cuda",
                                     "python": str(self.python),
                                     "installation": str(self.installation)},
            "evidence_kind": self.evidence_kind,
        }
        unknown = [task for task in request.tasks if task not in DENSE_TASKS]
        if unknown:
            return self._dense_result(base, run_dir, GenerationStatus.FAILED,
                                      f"unknown dense tasks {unknown}; supported: {list(DENSE_TASKS)}")
        if not allow_inference or os.environ.get(GATE_ENV_VAR) != "1":
            return self._dense_result(
                base, run_dir, GenerationStatus.REFUSED,
                f"generative inference not authorized: pass allow_inference=True and set {GATE_ENV_VAR}=1")
        if not Path(request.image).is_file():
            return self._dense_result(base, run_dir, GenerationStatus.FAILED,
                                      f"input image not found: {request.image}")
        staging = run_dir / "staging"
        staging.mkdir(parents=True, exist_ok=True)
        argv = [str(self.python), str(self.installation / "dense_predict.py"),
                "--weights", str(self.weights), "--image", str(request.image),
                "--tasks", ",".join(request.tasks), "--out", str(staging)]
        started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            outcome = run_isolated(argv=argv, run_dir=run_dir,
                                   timeout_s=request.budget_s,
                                   cooldown_adapter=self.name)
        except ExecutionError as exc:
            return self._dense_result(base, run_dir, GenerationStatus.REFUSED, str(exc),
                                      started=started)
        ended = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if outcome.timed_out or outcome.exit_code != 0:
            return self._dense_result(
                base, run_dir,
                GenerationStatus.TIMEOUT if outcome.timed_out else GenerationStatus.FAILED,
                f"dense_predict {'timed out' if outcome.timed_out else f'exited {outcome.exit_code}: ' + _tail(outcome.stderr_path)}",
                started=started, ended=ended, outcome=outcome)
        expected = {"seg": ["seg.png"], "depth": ["depth.npy", "depth.png"],
                    "normal": ["normal.npy", "normal.png"]}
        published: dict[str, list[str]] = {}
        try:
            for task in request.tasks:
                published[task] = [str(path) for path in publish_outputs(
                    staging, run_dir / "outputs", expected[task])]
        except ExecutionError as exc:
            return self._dense_result(base, run_dir, GenerationStatus.FAILED,
                                      f"output validation failed: {exc}",
                                      started=started, ended=ended, outcome=outcome)
        receipt = ExecutionReceipt(
            **base, started_at=started, ended_at=ended,
            **_outcome_measurements(outcome),
            authorized_by=f"{GATE_ENV_VAR}=1 + allow_inference=True",
            exit_status="succeeded", exit_code=outcome.exit_code,
            output_paths=[path for paths in published.values() for path in paths],
            output_digests={Path(path).name: sha256_file(Path(path))
                            for paths in published.values() for path in paths},
            cleanup_verified=outcome.cleanup_verified, cleanup_note=outcome.cleanup_note)
        self.receipts.save(receipt)
        return DensePredictionResult(
            request_id=request.id, status=GenerationStatus.SUCCEEDED,
            outputs=published, provenance=self._prov(base["run_id"]),
            cost=Cost(wall_s=outcome.wall_s))

    def _dense_result(self, base: dict, run_dir: Path, status: GenerationStatus,
                      error: str, *, started: str = "", ended: str = "",
                      outcome=None) -> DensePredictionResult:
        receipt = ExecutionReceipt(
            **base, started_at=started or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ended_at=ended or datetime.now(timezone.utc).isoformat(timespec="seconds"),
            **_outcome_measurements(outcome),
            authorized_by=f"{GATE_ENV_VAR}=1 + allow_inference=True",
            exit_status=("refused" if status == GenerationStatus.REFUSED
                         else "timeout" if status == GenerationStatus.TIMEOUT else "failed"),
            exit_code=outcome.exit_code if outcome else None,
            error=error,
            cleanup_verified=outcome.cleanup_verified if outcome else False,
            cleanup_note=outcome.cleanup_note if outcome else "")
        self.receipts.save(receipt)
        return DensePredictionResult(
            request_id=base["request_id"], status=status,
            provenance=self._prov(base["run_id"]), error=error)


def _outcome_measurements(outcome) -> dict:
    """Receipt measurement fields from an execution outcome (None-safe)."""
    if outcome is None:
        return {"wall_s": None, "peak_gpu_mem_mb": None,
                "peak_total_gpu_mem_mb": None,
                "baseline_total_gpu_mem_mb": None, "measurement_notes": ""}
    return {"wall_s": outcome.wall_s,
            "peak_gpu_mem_mb": outcome.peak_gpu_mem_mb,
            "peak_total_gpu_mem_mb": outcome.peak_total_gpu_mb,
            "baseline_total_gpu_mem_mb": outcome.baseline_total_gpu_mb,
            "measurement_notes": outcome.gpu_note}


def _tail(path: Path | None, limit: int = 2000) -> str:
    if path is None or not path.is_file():
        return ""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return text[-limit:].strip().splitlines()[-1] if text.strip() else ""


def _validate_png(path: Path) -> None:
    data = path.read_bytes()
    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AdapterError(f"output is not a PNG image: {path.name}")
    if len(data) < 1024:
        raise AdapterError(f"output suspiciously small ({len(data)} bytes): {path.name}")
