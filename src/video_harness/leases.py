"""VH-03 WP-D: exclusive GPU lease manager (file-based, transactional).

One active exclusive GPU model at a time — Jeveration alone retains ~99%
of the 12 GB budget, so packing is not an option; this manager serializes
residency with verified handoff.

Coordination is two layers:

1. An OS-backed interprocess lock (`gpu.lock`) serializes acquire,
   heartbeat and release so competing processes cannot interleave.
2. Inside the lock, the lease record (`gpu.json`) is replaced atomically
   (temp file + os.replace) and carries a unique ownership token.

A corrupt or unreadable lease record is never interpreted as an available
GPU: it is a LeaseError that must be resolved manually. Recovery from a
dead owner is by staleness (PID gone or heartbeat expired), never by
killing anything. Over-budget external occupancy yields refusal, not
eviction of others.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from pydantic import BaseModel, Field

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl


class LeaseError(RuntimeError):
    pass


class GpuLease(BaseModel):
    owner: str = Field(min_length=1)  # execution/workflow identity
    model_id: str = Field(min_length=1)
    token: str = Field(min_length=1)  # unique ownership token (UUID hex)
    acquired_at: str = ""
    heartbeat_at: str = ""
    owner_pid: int = 0
    state: str = "held"  # held | released


LEASE_FILENAME = "gpu.json"
LOCK_FILENAME = "gpu.lock"
HEARTBEAT_TTL_S = 120.0
_LOCK_ACQUIRE_POLL_S = 0.05
_LOCK_TIMEOUT_S = 30.0
#: Test seam: seconds to hold the interprocess lock inside acquire's
#: read/check/write critical section. Forces overlap between concurrent
#: acquirers so mutual exclusion can be proven with real processes.
_CRITICAL_SLEEP_S = float(os.environ.get("VIDEO_LEASE_CRITICAL_SLEEP_S", "0") or 0)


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


def _lock_path(root: Path) -> Path:
    return root / LOCK_FILENAME


class _FileLock:
    """OS-backed interprocess mutual exclusion via native file locking.

    Windows uses ``msvcrt.locking`` on a one-byte region; POSIX uses
    ``fcntl.flock``. Both are released automatically by the operating
    system when the holding process terminates for any reason, so a lock
    orphaned by a crash is immediately reclaimable — there is no stale lock
    file to clean up. The lock file itself may remain on disk; the lock
    lives on the open handle, not on the file's presence.
    """

    def __init__(self, path: Path, timeout_s: float | None = None):
        self.path = path
        self.timeout_s = _LOCK_TIMEOUT_S if timeout_s is None else timeout_s
        self._fd: int | None = None

    def _try_lock(self) -> bool:
        assert self._fd is not None
        try:
            if sys.platform == "win32":
                os.lseek(self._fd, 0, os.SEEK_SET)
                msvcrt.locking(self._fd, msvcrt.LK_NBLCK, 1)
            else:
                fcntl.flock(self._fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False

    def acquire(self) -> None:
        deadline = time.monotonic() + self.timeout_s
        self._fd = os.open(str(self.path), os.O_CREAT | os.O_RDWR, 0o644)
        try:
            # Ensure the file has at least one byte for the byte-range lock.
            if os.fstat(self._fd).st_size == 0:
                os.write(self._fd, b"\0")
            while True:
                if self._try_lock():
                    return
                if time.monotonic() >= deadline:
                    raise LeaseError(
                        f"timed out waiting for GPU lock {self.path} "
                        f"after {self.timeout_s:.0f}s")
                time.sleep(_LOCK_ACQUIRE_POLL_S)
        except BaseException:
            self._close()
            raise

    def _close(self) -> None:
        if self._fd is not None:
            try:
                os.close(self._fd)
            except OSError:
                pass
            self._fd = None

    def release(self) -> None:
        if self._fd is not None:
            try:
                if sys.platform == "win32":
                    os.lseek(self._fd, 0, os.SEEK_SET)
                    msvcrt.locking(self._fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(self._fd, fcntl.LOCK_UN)
            except OSError:
                pass
            self._close()

    def __enter__(self) -> "_FileLock":
        self.acquire()
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.release()


def read_lease(root: Path) -> GpuLease | None:
    """Return the live lease, or None when none exists or it is released.

    Raises LeaseError when a lease file exists but is corrupt or
    unreadable — a corrupt lease is never treated as an available GPU.
    """
    path = _lease_path(root)
    if not path.is_file():
        return None
    raw = path.read_text(encoding="utf-8")  # may raise OSError -> LeaseError
    try:
        lease = GpuLease.model_validate_json(raw)
    except (ValueError, OSError) as exc:
        raise LeaseError(
            f"corrupt GPU lease at {path}; refusing to treat GPU as "
            f"available ({exc})") from exc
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
    """Take the exclusive GPU lease, reclaiming it only when stale.

    The whole read/check/write cycle is performed inside the interprocess
    lock, so two processes cannot both decide the GPU is free. Ownership is
    recorded with a unique token that heartbeat/release must present.
    """
    root.mkdir(parents=True, exist_ok=True)
    with _FileLock(_lock_path(root)):
        now = time.monotonic()
        existing = read_lease(root)
        if existing is not None and not _stale(existing, now):
            raise LeaseError(
                f"GPU held by {existing.owner} (model {existing.model_id}, "
                f"token {existing.token[:8]}, heartbeat "
                f"{existing.heartbeat_at}); refuse to preempt")
        lease = GpuLease(
            owner=owner, model_id=model_id, token=uuid.uuid4().hex,
            acquired_at=_now(), heartbeat_at=_now(),
            owner_pid=os.getpid(), state="held")
        tmp = _lease_path(root).with_suffix(".tmp")
        tmp.write_text(lease.model_dump_json(indent=2) + "\n",
                       encoding="utf-8")
        try:
            if _lease_path(root).exists():
                _lease_path(root).unlink()
            os.replace(tmp, _lease_path(root))
        except OSError as exc:
            raise LeaseError(f"lease write failed: {exc}") from exc
        if _CRITICAL_SLEEP_S > 0:
            time.sleep(_CRITICAL_SLEEP_S)
        return lease


def heartbeat(root: Path, owner: str, token: str) -> None:
    """Refresh the lease heartbeat. Requires matching owner and token."""
    with _FileLock(_lock_path(root)):
        lease = read_lease(root)
        if lease is None or lease.owner != owner or lease.token != token:
            raise LeaseError(
                f"no live lease for {owner} with this token; cannot heartbeat")
        lease.heartbeat_at = _now()
        _lease_path(root).write_text(
            lease.model_dump_json(indent=2) + "\n", encoding="utf-8")


def release(root: Path, owner: str, token: str) -> None:
    """Release the lease. Requires matching owner and token."""
    with _FileLock(_lock_path(root)):
        lease = read_lease(root)
        if lease is None or lease.owner != owner or lease.token != token:
            raise LeaseError(
                f"no live lease for {owner} with this token; cannot release")
        lease.state = "released"
        _lease_path(root).write_text(
            lease.model_dump_json(indent=2) + "\n", encoding="utf-8")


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
