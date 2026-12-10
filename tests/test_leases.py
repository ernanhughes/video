"""VH-08R: GPU lease exclusivity, staleness, capacity, corrupt-lease handling.

File logic only; no GPU load. Capacity checks read nvidia-smi (harmless)
or use monkeypatched values for determinism.

Concurrency tests spawn real independent Python processes to prove that
there is never more than one successful exclusive GPU owner at a time.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from video_harness import leases
from video_harness.leases import (
    LeaseError,
    acquire,
    check_capacity,
    heartbeat,
    read_lease,
    release,
    _lock_path,
)

PYTHON = sys.executable


_HOLD_LOCK_SNIPPET = (
    "import sys, time\n"
    "sys.path.insert(0, 'src')\n"
    "from pathlib import Path\n"
    "from video_harness.leases import _FileLock, _lock_path\n"
    "root = Path(sys.argv[1])\n"
    "lock = _FileLock(_lock_path(root))\n"
    "lock.acquire()\n"
    "print('locked', flush=True)\n"
    "time.sleep(60)\n"
)


_ACQUIRE_SNIPPET = (
    "import json, sys, time\n"
    "sys.path.insert(0, 'src')\n"
    "from pathlib import Path\n"
    "from video_harness.leases import acquire, LeaseError, release\n"
    "root = Path(sys.argv[1]); owner = sys.argv[2]; model_id = sys.argv[3]\n"
    "try:\n"
    "    lease = acquire(root, owner, model_id)\n"
    "    print(json.dumps({\"ok\": True, \"owner\": lease.owner, "
    "\"token\": lease.token[:8]}))\n"
    "    sys.stdout.flush()\n"
    "    # Hold ownership (stay alive) so concurrent acquirers see a live\n"
    "    # holder, not a stale lease.\n"
    "    time.sleep(5.0)\n"
    "    release(root, owner, lease.token)\n"
    "except LeaseError as exc:\n"
    "    print(json.dumps({\"ok\": False, \"error\": str(exc)}))\n"
)


def test_acquire_hold_refuse_release(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    lease = acquire(root, owner="worker-A", model_id="jeveration-local")
    assert lease.owner == "worker-A"
    assert lease.token
    assert read_lease(root) is not None
    with pytest.raises(LeaseError, match="held by worker-A"):
        acquire(root, owner="worker-B", model_id="qwen-vl")
    heartbeat(root, "worker-A", lease.token)  # live lease heartbeats fine
    with pytest.raises(LeaseError, match="no live lease"):
        heartbeat(root, "worker-B", lease.token)
    release(root, "worker-A", lease.token)
    assert read_lease(root) is None
    reacquired = acquire(root, owner="worker-B", model_id="qwen-vl")
    assert reacquired.owner == "worker-B"


def test_token_mismatch_refused(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    lease = acquire(root, owner="worker-A", model_id="m")
    with pytest.raises(LeaseError, match="this token"):
        heartbeat(root, "worker-A", "wrong-token")
    with pytest.raises(LeaseError, match="this token"):
        release(root, "worker-A", "wrong-token")
    # Correct token still works.
    release(root, "worker-A", lease.token)
    assert read_lease(root) is None


def test_stale_lease_reclaimable(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    root.mkdir()
    (root / "gpu.json").write_text(
        '{"owner": "dead-worker", "model_id": "x", "token": "deadbeef", '
        '"acquired_at": "2020-01-01T00:00:00+00:00", '
        '"heartbeat_at": "2020-01-01T00:00:00+00:00", '
        '"owner_pid": 1, "state": "held"}', encoding="utf-8")
    lease = acquire(root, owner="fresh", model_id="jeveration-local")
    assert lease.owner == "fresh"


def test_corrupt_lease_is_error_not_available(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    root.mkdir()
    (root / "gpu.json").write_text("{ not valid json }", encoding="utf-8")
    with pytest.raises(LeaseError, match="corrupt"):
        read_lease(root)
    # Acquisition must also refuse rather than silently treat GPU as free.
    with pytest.raises(LeaseError, match="corrupt"):
        acquire(root, owner="fresh", model_id="m")


def test_foreign_release_refused(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    lease = acquire(root, owner="worker-A", model_id="m")
    with pytest.raises(LeaseError, match="no live lease"):
        release(root, "worker-B", lease.token)


def test_concurrent_acquisition_single_owner(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Real independent processes: never more than one exclusive owner.

    All acquirers start at the same instant and each holds the interprocess
    lock through a 0.2s critical section, forcing their read/check/write
    cycles to overlap. Exactly one must succeed; every other must be
    refused because the GPU is held (not stale).
    """
    root = tmp_path / "leases"
    monkeypatch.setenv("VIDEO_LEASE_CRITICAL_SLEEP_S", "0.2")
    owners = [f"worker-{i:02d}" for i in range(8)]
    procs = []
    for owner in owners:
        procs.append((owner, subprocess.Popen(
            [PYTHON, "-c", _ACQUIRE_SNIPPET, str(root), owner, "jeveration-local"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    results = []
    for owner, proc in procs:
        try:
            stdout, _ = proc.communicate(timeout=90)
        except subprocess.TimeoutExpired:
            proc.kill()
            raise AssertionError(f"acquirer {owner} did not finish")
        results.append((owner, json.loads(stdout.strip())))
    successes = [r for r in results if r[1].get("ok")]
    # Only the first process into the critical section holds the GPU.
    assert len(successes) == 1, f"expected exactly one owner, got {successes}"
    refused = [r for r in results if not r[1].get("ok")]
    assert len(refused) == len(owners) - 1
    for _, r in refused:
        assert "held by" in (r.get("error") or "")
    # The lease is released by the winning child; nothing should remain held.
    assert read_lease(root) is None


def test_capacity_refusal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(leases, "gpu_free_mb", lambda: 400.0)
    with pytest.raises(LeaseError, match="only 400 MiB"):
        check_capacity(9000.0)
    check_capacity(100.0)  # fits: no error
    monkeypatch.setattr(leases, "gpu_free_mb", lambda: None)
    with pytest.raises(LeaseError, match="unmeasurable"):
        check_capacity(100.0)


def test_orphan_lock_recovered_after_holder_termination(tmp_path: Path) -> None:
    # A process that dies while holding the OS lock must not leave a
    # permanent deadlock: the OS releases the lock and a new acquirer wins.
    import time

    root = tmp_path / "leases"
    root.mkdir()
    holder = subprocess.Popen(
        [PYTHON, "-c", _HOLD_LOCK_SNIPPET, str(root)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        line = holder.stdout.readline().strip()
        assert line == "locked", line
        holder.kill()  # abrupt termination while holding the lock
        holder.wait(timeout=30)
    finally:
        if holder.poll() is None:
            holder.kill()

    started = time.monotonic()
    lease = acquire(root, owner="after-crash", model_id="m")
    assert lease.owner == "after-crash"
    assert time.monotonic() - started < 10.0
    release(root, "after-crash", lease.token)
    assert read_lease(root) is None


def test_live_holder_blocks_acquisition(tmp_path: Path,
                                        monkeypatch: pytest.MonkeyPatch) -> None:
    # While another live holder owns the lock, acquisition must wait and
    # then time out rather than proceed into the critical section.
    monkeypatch.setattr(leases, "_LOCK_TIMEOUT_S", 0.5)
    root = tmp_path / "leases"
    root.mkdir()
    lock = leases._FileLock(leases._lock_path(root))
    lock.acquire()
    try:
        with pytest.raises(LeaseError, match="timed out waiting for GPU lock"):
            acquire(root, owner="contender", model_id="m")
    finally:
        lock.release()


