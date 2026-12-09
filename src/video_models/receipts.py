"""VIDEO-HARNESS VH-02: execution receipts.

One receipt per attempted operation — including failures, timeouts and
refusals. Receipts are the qualification evidence: a model is never
promoted on a claim, only on retained receipts. Unsupported measurements
stay null with a note; GPU memory is never recorded as zero when it is
merely unmeasured.
"""

from __future__ import annotations

import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field


class ReceiptError(RuntimeError):
    pass


class ExecutionReceipt(BaseModel):
    run_id: str = Field(min_length=1)
    request_id: str = ""
    request_fingerprint: str = ""
    model_id: str = ""
    adapter: str = ""
    adapter_version: str = ""
    checkpoint_repo: str | None = None
    checkpoint_revision: str | None = None
    checkpoint_digests: dict[str, str] = Field(default_factory=dict)
    capability: str = ""
    input_digests: dict[str, str] = Field(default_factory=dict)
    prompt: str = ""
    conditioning: dict[str, Any] = Field(default_factory=dict)
    seed: int | None = None
    requested_dimensions: list[int] | None = None
    execution_environment: dict[str, Any] = Field(default_factory=dict)
    authorized_by: str = ""  # e.g. "VIDEO_ALLOW_GENERATIVE=1 + --authorize"
    started_at: str = ""
    ended_at: str = ""
    load_time_s: float | None = None
    inference_time_s: float | None = None
    wall_s: float | None = None
    peak_gpu_mem_mb: float | None = None
    peak_total_gpu_mem_mb: float | None = None
    baseline_total_gpu_mem_mb: float | None = None
    peak_host_mem_mb: float | None = None
    measurement_notes: str = ""
    exit_status: str = ""  # "succeeded" | "failed" | "timeout" | "refused"
    exit_code: int | None = None
    output_paths: list[str] = Field(default_factory=list)
    output_digests: dict[str, str] = Field(default_factory=dict)
    error: str = ""
    evidence_kind: str = ""  # "real" | "fixture"
    cleanup_verified: bool = False
    cleanup_note: str = ""

    @staticmethod
    def new_id(prefix: str = "R") -> str:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        nonce = hashlib.sha256(str(time.time_ns()).encode()).hexdigest()[:6]
        return f"{prefix}-{stamp}-{nonce}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ReceiptStore:
    """Per-run directories plus a JSONL index.

    Layout: <root>/<run_id>/receipt.json, stdout.log, stderr.log,
    inputs/…, outputs/…; <root>/receipts.jsonl appends one line per run.
    """

    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
        self.index_path = self.root / "receipts.jsonl"

    def run_dir(self, run_id: str) -> Path:
        candidate = (self.root / run_id).resolve()
        if self.root.resolve() not in candidate.parents and candidate != self.root.resolve():
            raise ReceiptError(f"run id escapes receipt root: {run_id}")
        candidate.mkdir(parents=True, exist_ok=True)
        return candidate

    def save(self, receipt: ExecutionReceipt) -> Path:
        run_dir = self.run_dir(receipt.run_id)
        receipt_path = run_dir / "receipt.json"
        receipt_path.write_text(receipt.model_dump_json(indent=2) + "\n", encoding="utf-8")
        with self.index_path.open("a", encoding="utf-8") as handle:
            handle.write(receipt.model_dump_json() + "\n")
        return receipt_path

    def get(self, run_id: str) -> ExecutionReceipt:
        receipt_path = self.root / run_id / "receipt.json"
        if not receipt_path.is_file():
            raise ReceiptError(f"unknown run: {run_id}")
        return ExecutionReceipt.model_validate_json(receipt_path.read_text(encoding="utf-8"))

    def list_ids(self) -> list[str]:
        ids: list[str] = []
        if not self.index_path.exists():
            return ids
        for line in self.index_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ids.append(json.loads(line)["run_id"])
            except (ValueError, KeyError):
                continue
        return ids
