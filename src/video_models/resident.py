"""VH-03 WP-B: persistent-worker client (stdio JSON-lines).

Spawns a model worker subprocess (e.g. tools/vh03/jeveration_worker.py),
performs a readiness handshake, and exchanges correlated requests over
stdin/stdout. The worker holds model residency; this client owns timeouts,
health checks, and termination. No inference happens here — this is
process supervision with a typed protocol.
"""

from __future__ import annotations

import json
import queue
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path

from .execution import _kill_tree


class WorkerError(RuntimeError):
    pass


@dataclass
class WorkerHandshake:
    launcher_pid: int
    worker_pid: int
    adapter_version: str
    torch_version: str | None
    cuda: bool | None
    load_s: float | None


class PersistentWorker:
    def __init__(
        self,
        *,
        python: Path,
        script: Path,
        script_args: list[str],
        run_dir: Path,
        startup_timeout_s: float = 900.0,
    ):
        self.python = python
        self.script = script
        self.script_args = script_args
        self.run_dir = run_dir
        self.startup_timeout_s = startup_timeout_s
        self.proc: subprocess.Popen | None = None
        self.handshake: WorkerHandshake | None = None
        self._responses: queue.Queue[dict] = queue.Queue()
        self._reader: threading.Thread | None = None
        self._stderr_lines: list[str] = []

    def start(self) -> WorkerHandshake:
        if self.proc is not None:
            raise WorkerError("worker already started")
        if not self.python.is_file():
            raise WorkerError(f"interpreter not found: {self.python}")
        if not self.script.is_file():
            raise WorkerError(f"worker script not found: {self.script}")
        self.run_dir.mkdir(parents=True, exist_ok=True)
        stderr_path = self.run_dir / "worker.stderr.log"
        popen_kwargs: dict = {}
        if sys.platform == "win32":
            popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            popen_kwargs["start_new_session"] = True
        with stderr_path.open("w", encoding="utf-8") as err:
            self.proc = subprocess.Popen(
                [str(self.python), str(self.script), *self.script_args],
                cwd=str(self.run_dir), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=err,
                text=True, bufsize=1, **popen_kwargs)
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()
        deadline = time.time() + self.startup_timeout_s
        skipped = 0
        while time.time() < deadline:
            if self.proc.poll() is not None:
                raise WorkerError(
                    f"worker exited during startup (code {self.proc.returncode}); "
                    f"see {stderr_path}")
            try:
                message = self._responses.get(timeout=1.0)
            except queue.Empty:
                continue
            if message.get("ready") is True:
                # NOTE: on this machine the venv launcher reports a different
                # PID than the process handle (stub respawn). The worker's
                # self-reported PID is authoritative for ITSELF; the Popen
                # handle owns the process tree. Track both, require neither
                # to match the other.
                self.handshake = WorkerHandshake(
                    launcher_pid=self.proc.pid,
                    worker_pid=int(message.get("pid", self.proc.pid)),
                    adapter_version=str(message.get("adapter_version", "?")),
                    torch_version=message.get("torch"),
                    cuda=message.get("cuda"),
                    load_s=message.get("load_s"))
                return self.handshake
            if (message.get("status") == "error"
                    and message.get("error", "").startswith("non-JSON worker output")
                    and skipped < 20):
                skipped += 1
                continue
            raise WorkerError(f"unexpected startup message: {message}")
        self.terminate()
        raise WorkerError("worker readiness handshake timed out")

    def _read_loop(self) -> None:
        assert self.proc is not None and self.proc.stdout is not None
        try:
            for line in self.proc.stdout:
                line = line.strip()
                if not line:
                    continue
                try:
                    self._responses.put(json.loads(line))
                except ValueError:
                    self._responses.put({"status": "error",
                                         "error": f"non-JSON worker output: {line[:200]}"})
        except (OSError, ValueError):
            pass

    def request(self, message: dict, timeout_s: float) -> dict:
        if self.proc is None or self.handshake is None:
            raise WorkerError("worker not started")
        if self.proc.poll() is not None:
            raise WorkerError(f"worker is dead (code {self.proc.returncode})")
        if "id" not in message:
            raise WorkerError("request needs an id for correlation")
        assert self.proc.stdin is not None
        try:
            self.proc.stdin.write(json.dumps(message) + "\n")
            self.proc.stdin.flush()
        except (OSError, ValueError) as exc:
            raise WorkerError(f"worker stdin write failed: {exc}") from exc
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            try:
                response = self._responses.get(timeout=1.0)
            except queue.Empty:
                continue
            if response.get("id") == message["id"]:
                return response
        self.terminate()
        raise WorkerError(f"worker request {message['id']} timed out after {timeout_s:g}s; worker terminated")

    def ping(self, timeout_s: float = 30.0) -> dict:
        return self.request({"id": f"ping-{int(time.time())}", "op": "ping"}, timeout_s)

    def shutdown(self, timeout_s: float = 120.0) -> bool:
        if self.proc is None:
            return True
        try:
            response = self.request(
                {"id": f"shutdown-{int(time.time())}", "op": "shutdown"}, timeout_s)
            return bool(response.get("bye"))
        except WorkerError:
            return False
        finally:
            self.terminate()

    @property
    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def terminate(self) -> None:
        if self.proc is None:
            return
        pids = [self.proc.pid]
        if self.handshake is not None and self.handshake.worker_pid != self.proc.pid:
            pids.append(self.handshake.worker_pid)
        if self.proc.poll() is None:
            for pid in pids:
                _kill_tree(pid)
            try:
                self.proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                pass
        self.proc = None
        self.handshake = None
