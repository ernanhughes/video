"""VH-03 WP-D/G failure tests: lease exclusivity, staleness, capacity.

File logic only; no GPU load. Capacity checks read nvidia-smi (harmless)
or use monkeypatched values for determinism.
"""

from __future__ import annotations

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
)


def test_acquire_hold_refuse_release(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    lease = acquire(root, owner="worker-A", model_id="jeveration-local")
    assert lease.owner == "worker-A"
    assert read_lease(root) is not None
    with pytest.raises(LeaseError, match="held by worker-A"):
        acquire(root, owner="worker-B", model_id="qwen-vl")
    heartbeat(root, "worker-A")  # live lease heartbeats fine
    with pytest.raises(LeaseError, match="no live lease"):
        heartbeat(root, "worker-B")
    release(root, "worker-A")
    assert read_lease(root) is None
    reacquired = acquire(root, owner="worker-B", model_id="qwen-vl")
    assert reacquired.owner == "worker-B"


def test_stale_lease_reclaimable(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    root.mkdir()
    (root / "gpu.json").write_text(
        '{"owner": "dead-worker", "model_id": "x", '
        '"acquired_at": "2020-01-01T00:00:00+00:00", '
        '"heartbeat_at": "2020-01-01T00:00:00+00:00", '
        '"owner_pid": 1, "state": "held"}',
        encoding="utf-8")
    lease = acquire(root, owner="fresh", model_id="jeveration-local")
    assert lease.owner == "fresh"


def test_foreign_release_refused(tmp_path: Path) -> None:
    root = tmp_path / "leases"
    acquire(root, owner="worker-A", model_id="m")
    with pytest.raises(LeaseError, match="no live lease"):
        release(root, "worker-B")


def test_capacity_refusal(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(leases, "gpu_free_mb", lambda: 400.0)
    with pytest.raises(LeaseError, match="only 400 MiB"):
        check_capacity(9000.0)
    check_capacity(100.0)  # fits: no error
    monkeypatch.setattr(leases, "gpu_free_mb", lambda: None)
    with pytest.raises(LeaseError, match="unmeasurable"):
        check_capacity(100.0)
