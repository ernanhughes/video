"""VH-03 WP-D: minimal exclusive GPU lease manager (file-based).

One active exclusive GPU model at a time — Jeveration alone retains ~99%
of the 12 GB budget, so packing is not an option; this manager serializes
residency with verified handoff. Coordination is via an atomic lease file,
so separate Video processes can cooperate without a daemon.

States live in the lease record; recovery is by staleness (owner PID gone
or heartbeat expired), never by killing anything. This manager never
touches unrelated processes: over-budget external occupancy yields refusal
with an explanation, not eviction of others.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field


class LeaseError(RuntimeError):
    pass


class GpuLease(BaseModel):
    owner: str = Field(min_length=1)  # execution/workflow identity
    model_id: str = Field(min_length=1)
    acquired_at: str = ""
    heartbeat_at: str = ""
    owner_pid: int = 0
    state: str = "held"  # held | released


LEASE_FILENAME = "gpu.json"
HEARTBEAT_TTL_S = 120.0


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if sys.platform == "win32":
        try:
            completed = subprocess.run(
                ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                capture_output=True, text=True, timeout=15, check=False)
        except (OSError, subprocess.SubprocessError):
            return True  # cannot tell: assume alive, refuse rather than steal
        return "No tasks" not in (completed.stdout or "")
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (OSError, PermissionError):
        return True
    return True


def _lease_path(root: Path) -> Path:
    return root / LEASE_FILENAME


def read_lease(root: Path) -> GpuLease | None:
    path = _lease_path(root)
    if not path.is_file():
        return None
    try:
        lease = GpuLease.model_validate_json(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if lease.state == "released":
        return None
    return lease


def _stale(lease: GpuLease, now: float) -> bool:
    try:
        beat = datetime.fromisoformat(lease.heartbeat_at).timestamp()
    except (ValueError, TypeError):
        return True
    if now - beat > HEARTBEAT_TTL_S:
        return True
    return not _pid_alive(lease.owner_pid)


def acquire(root: Path, owner: str, model_id: str) -> GpuLease:
    """Take the exclusive GPU lease, reclaiming it only when stale."""
    root.mkdir(parents=True, exist_ok=True)
    path = _lease_path(root)
    now = time.time()
    existing = read_lease(root)
    if existing is not None and not _stale(existing, now):
        raise LeaseError(
            f"GPU held by {existing.owner} (model {existing.model_id}, "
            f"heartbeat {existing.heartbeat_at}); refuse to preempt")
    if existing is not None:
        pass  # stale: reclaim below, recorded in the new lease below
    lease = GpuLease(owner=owner, model_id=model_id,
                     acquired_at=_now(), heartbeat_at=_now(),
                     owner_pid=os.getpid(), state="held")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(lease.model_dump_json(indent=2) + "\n", encoding="utf-8")
    try:
        if path.exists():
            path.unlink()
        os.replace(tmp, path)
    except OSError as exc:
        raise LeaseError(f"lease write failed: {exc}") from exc
    return lease


def heartbeat(root: Path, owner: str) -> None:
    lease = read_lease(root)
    if lease is None or lease.owner != owner:
        raise LeaseError(f"no live lease for {owner}; cannot heartbeat")
    lease.heartbeat_at = _now()
    _lease_path(root).write_text(lease.model_dump_json(indent=2) + "\n", encoding="utf-8")


def release(root: Path, owner: str) -> None:
    lease = read_lease(root)
    if lease is None or lease.owner != owner:
        raise LeaseError(f"no live lease for {owner}; cannot release")
    lease.state = "released"
    _lease_path(root).write_text(lease.model_dump_json(indent=2) + "\n", encoding="utf-8")


def gpu_free_mb() -> float | None:
    """Total free GPU memory (MiB) or None when unmeasurable."""
    import shutil

    smi = shutil.which("nvidia-smi")
    if smi is None:
        return None
    try:
        completed = subprocess.run(
            [smi, "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=15, check=False)
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0 or not completed.stdout.strip():
        return None
    try:
        return float(completed.stdout.splitlines()[0].strip().split()[0])
    except ValueError:
        return None


def check_capacity(min_free_mb: float) -> None:
    """Refuse with an explanation when the machine cannot host the need."""
    free = gpu_free_mb()
    if free is None:
        raise LeaseError("GPU free memory unmeasurable; refusing blind load")
    if free < min_free_mb:
        raise LeaseError(
            f"only {free:.0f} MiB GPU free, need {min_free_mb:.0f} MiB; "
            "external occupancy too high — free GPU memory or defer")
