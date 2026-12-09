"""VH-03 WP-B/G failure tests: persistent-worker supervision with fixtures.

A fake worker script stands in for the real Jeveration worker. No models,
no GPU, no inference — supervision behavior only.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

from video_models.resident import PersistentWorker, WorkerError

PYTHON = sys.executable

FAKE_WORKER = """\
import json, os, sys, time
print(json.dumps({"ready": True, "pid": os.getpid(), "adapter_version": "fixture-0",
                  "torch": "fixture", "cuda": False, "load_s": 0.01}), flush=True)
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    if msg.get("op") == "shutdown":
        print(json.dumps({"id": msg.get("id"), "status": "ok", "bye": True}), flush=True)
        break
    if msg.get("op") == "hang":
        time.sleep(120)
        continue
    if msg.get("op") == "ping":
        print(json.dumps({"id": msg.get("id"), "status": "ok", "resident": True}), flush=True)
        continue
    print(json.dumps({"id": msg.get("id"), "status": "ok", "echo": msg.get("op")}), flush=True)
"""


def _fake_worker_script(tmp_path: Path) -> Path:
    script = tmp_path / "fake_worker.py"
    script.write_text(FAKE_WORKER, encoding="utf-8")
    return script


def _start(tmp_path: Path, **overrides) -> PersistentWorker:
    worker = PersistentWorker(
        python=Path(PYTHON), script=_fake_worker_script(tmp_path),
        script_args=[], run_dir=tmp_path / "run", **overrides)
    worker.start()
    return worker


def test_handshake_and_request(tmp_path: Path) -> None:
    worker = _start(tmp_path)
    assert worker.handshake is not None
    assert worker.handshake.adapter_version == "fixture-0"
    assert worker.alive
    response = worker.request({"id": "r1", "op": "ping"}, timeout_s=10)
    assert response["resident"] is True
    assert worker.shutdown()
    assert not worker.alive


def test_request_timeout_terminates(tmp_path: Path) -> None:
    worker = _start(tmp_path)
    with pytest.raises(WorkerError, match="timed out"):
        worker.request({"id": "r2", "op": "hang"}, timeout_s=3)
    assert not worker.alive


def test_missing_interpreter_fails_fast(tmp_path: Path) -> None:
    worker = PersistentWorker(
        python=tmp_path / "no-python.exe", script=_fake_worker_script(tmp_path),
        script_args=[], run_dir=tmp_path / "run")
    with pytest.raises(WorkerError, match="interpreter not found"):
        worker.start()


def test_startup_timeout(tmp_path: Path) -> None:
    script = tmp_path / "silent.py"
    script.write_text("import time; time.sleep(120)\n", encoding="utf-8")
    worker = PersistentWorker(
        python=Path(PYTHON), script=script, script_args=[],
        run_dir=tmp_path / "run", startup_timeout_s=3)
    with pytest.raises(WorkerError, match="handshake timed out"):
        worker.start()
    assert not worker.alive
