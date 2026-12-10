"""VIDEO-HARNESS VH-02: governed isolated-process execution.

Every real inference route runs through here (or a reviewed equivalent).
Guarantees:

- No shell interpretation: argv lists only, explicit interpreter, explicit
  working directory.
- Timeout with process-tree termination (not just the parent).
- Atomic publication: outputs land in a staging dir, then move into place
  only on success. Failures never publish partial assets as successful.
- Output containment: published paths must stay inside the run directory.
- Captured stdout/stderr to files; exit-code interpretation.
- Optional GPU sampling (nvidia-smi, per-PID) with documented limits.
- Cleanup verification: the PID must be gone (and off the GPU) before
  cleanup is reported verified. Unverified cleanup triggers a cooldown
  that blocks immediate retry for the same adapter.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_COOLDOWN_S = 60.0
GPU_SAMPLE_INTERVAL_S = 1.0

#: Name of the atomic completion marker written last by publish_outputs.
#: Consumers must treat an output set as incomplete unless this marker
#: exists (see publication_complete).
PUBLISH_COMPLETE_MARKER = ".publish.complete"


class ExecutionError(RuntimeError):
    pass


@dataclass
class ExecutionOutcome:
    exit_code: int | None
    timed_out: bool
    wall_s: float
    stdout_path: Path | None = None
    stderr_path: Path | None = None
    peak_gpu_mem_mb: float | None = None
    peak_total_gpu_mb: float | None = None
    baseline_total_gpu_mb: float | None = None
    gpu_note: str = ""
    cleanup_verified: bool = False
    cleanup_note: str = ""


def _nvidia_smi() -> Path | None:
    found = shutil.which("nvidia-smi")
    return Path(found) if found else None


def _pid_accounting_available() -> bool:
    """Whether per-PID GPU accounting reports real numbers.

    On WDDM (Windows GeForce) drivers the compute-apps query answers with
    [N/A] for every process — absence of a PID then means "unreported",
    never "zero". Callers must treat per-PID memory as unknown there.
    """
    smi = _nvidia_smi()
    if smi is None:
        return False
    try:
        completed = subprocess.run(
            [str(smi), "--query-compute-apps=pid,used_memory",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    if completed.returncode != 0 or not completed.stdout.strip():
        return False
    return not any("[N/A]" in line or "N/A" in line.split(",")[-1]
                   for line in completed.stdout.splitlines())


def _gpu_mem_for_pid(pid: int) -> float | None:
    """Process-specific GPU memory (MiB), or None when unknown.

    Returns None (never a fabricated zero) when per-PID accounting is
    unavailable on this driver — absence from the compute-apps list then
    carries no information.

    Caveat: some venv launchers respawn the interpreter, so the Popen PID
    may be a stub whose child holds the GPU. Per-PID sampling can miss the
    real holder there; total-GPU sampling (`_total_gpu_mem`) is unaffected
    and is the primary measurement on such machines.
    """
    if not _pid_accounting_available():
        return None
    smi = _nvidia_smi()
    assert smi is not None
    try:
        completed = subprocess.run(
            [str(smi), "--query-compute-apps=pid,used_memory",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0:
        return None
    for line in completed.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) == 2 and parts[0] == str(pid):
            try:
                return float(parts[1])
            except ValueError:
                return None
    return 0.0  # accounting works and the PID holds no compute memory


def _total_gpu_mem() -> float | None:
    """Total GPU memory used (MiB) for the first GPU, or None if unknown."""
    smi = _nvidia_smi()
    if smi is None:
        return None
    try:
        completed = subprocess.run(
            [str(smi), "--query-gpu=memory.used",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if completed.returncode != 0 or not completed.stdout.strip():
        return None
    try:
        return float(completed.stdout.splitlines()[0].strip().split()[0])
    except ValueError:
        return None


#: Total-GPU tolerance for release verification: system compositors move a
#: few hundred MiB during a run, so exact baseline equality is not expected.
GPU_RELEASE_TOLERANCE_MB = 512.0


def _pid_gone(pid: int) -> bool:
    if sys.platform == "win32":
        try:
            completed = subprocess.run(
                ["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                capture_output=True, text=True, timeout=15, check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return False
        return "No tasks" in (completed.stdout or "")
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    except (OSError, PermissionError):
        return False
    return False


def _kill_tree(pid: int) -> None:
    if sys.platform == "win32":
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True, check=False,
        )
    else:
        try:
            os.killpg(os.getpgid(pid), 9)
        except (OSError, ProcessLookupError):
            pass


def _sampler(pid: int, stop: threading.Event, watch_pid: bool,
             pid_samples: list[float], total_samples: list[float]) -> None:
    while not stop.wait(GPU_SAMPLE_INTERVAL_S):
        if watch_pid:
            value = _gpu_mem_for_pid(pid)
            if value is not None:
                pid_samples.append(value)
        total = _total_gpu_mem()
        if total is not None:
            total_samples.append(total)


def cooldown_path(root: Path, adapter: str) -> Path:
    return root / f".cooldown-{adapter}"


def cooldown_remaining_s(root: Path, adapter: str, cooldown_s: float = DEFAULT_COOLDOWN_S) -> float:
    marker = cooldown_path(root, adapter)
    if not marker.exists():
        return 0.0
    try:
        stamped = float(marker.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return 0.0
    return max(0.0, cooldown_s - (time.time() - stamped))


def run_isolated(
    *,
    argv: list[str],
    run_dir: Path,
    timeout_s: float,
    cooldown_adapter: str | None = None,
    cooldown_s: float = DEFAULT_COOLDOWN_S,
    sample_gpu: bool = True,
) -> ExecutionOutcome:
    """Run argv in run_dir with a wall-clock timeout. See module docstring."""
    if not argv:
        raise ExecutionError("empty argv")
    run_dir.mkdir(parents=True, exist_ok=True)
    if cooldown_adapter is not None:
        remaining = cooldown_remaining_s(run_dir.parent, cooldown_adapter, cooldown_s)
        if remaining > 0:
            raise ExecutionError(
                f"cooldown active for {cooldown_adapter}: "
                f"previous cleanup unverified, retry in {remaining:.0f}s"
            )
    stdout_path = run_dir / "stdout.log"
    stderr_path = run_dir / "stderr.log"
    pid_samples: list[float] = []
    total_samples: list[float] = []
    baseline_total = _total_gpu_mem() if sample_gpu else None
    watch_pid = _pid_accounting_available() if sample_gpu else False
    stop = threading.Event()
    sampler: threading.Thread | None = None
    start = time.time()
    timed_out = False
    popen_kwargs: dict = {}
    if sys.platform == "win32":
        popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        popen_kwargs["start_new_session"] = True
    with stdout_path.open("w", encoding="utf-8") as out, stderr_path.open("w", encoding="utf-8") as err:
        proc = subprocess.Popen(argv, cwd=str(run_dir), stdout=out, stderr=err, **popen_kwargs)
        if sample_gpu and _nvidia_smi() is not None:
            sampler = threading.Thread(
                target=_sampler,
                args=(proc.pid, stop, watch_pid, pid_samples, total_samples),
                daemon=True)
            sampler.start()
        try:
            exit_code: int | None = proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            timed_out = True
            _kill_tree(proc.pid)
            try:
                exit_code = proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                exit_code = None
        finally:
            stop.set()
            if sampler is not None:
                sampler.join(timeout=10)
    wall_s = time.time() - start
    peak_pid = max(pid_samples) if pid_samples else None
    peak_total = max(total_samples) if total_samples else None
    smi = _nvidia_smi()
    if smi is None:
        gpu_note = ("nvidia-smi unavailable: GPU memory unknown "
                    "(recorded as unknown, never zero)")
    elif not watch_pid:
        gpu_note = (
            "per-PID accounting unavailable on this driver (WDDM reports [N/A]); "
            f"total-GPU sampling every {GPU_SAMPLE_INTERVAL_S}s "
            f"({len(total_samples)} samples, baseline {baseline_total} MiB). "
            "Totals include all system GPU users, not this process alone.")
    else:
        gpu_note = (
            f"per-PID nvidia-smi sampling every {GPU_SAMPLE_INTERVAL_S}s "
            f"({len(pid_samples)} samples) plus total-GPU sampling "
            f"({len(total_samples)} samples, baseline {baseline_total} MiB)")
    gone = _pid_gone(proc.pid)
    end_total = _total_gpu_mem()
    if smi is None:
        cleanup_verified = False
        cleanup_detail = "process reaped; GPU release unverifiable (no nvidia-smi)"
    elif not gone:
        cleanup_verified = False
        cleanup_detail = "process may still exist"
    elif watch_pid:
        mem = _gpu_mem_for_pid(proc.pid)
        if mem is None:
            cleanup_verified = False
            cleanup_detail = "process reaped; GPU state unknown (query failed)"
        elif mem > 0.0:
            cleanup_verified = False
            cleanup_detail = f"PID still holds {mem:.0f} MiB GPU memory"
        else:
            cleanup_verified = True
            cleanup_detail = "process reaped; PID holds no GPU memory"
    elif (baseline_total is not None and end_total is not None
            and end_total <= baseline_total + GPU_RELEASE_TOLERANCE_MB):
        cleanup_verified = True
        cleanup_detail = (f"process reaped; total GPU {end_total:.0f} MiB "
                          f"within {GPU_RELEASE_TOLERANCE_MB:.0f} MiB of "
                          f"pre-run baseline {baseline_total:.0f} MiB")
    else:
        cleanup_verified = False
        cleanup_detail = (f"process reaped but total-GPU release unverified "
                          f"(baseline {baseline_total} MiB, now {end_total} MiB; "
                          f"per-PID accounting unavailable)")
    if not cleanup_verified and cooldown_adapter is not None:
        try:
            cooldown_path(run_dir.parent, cooldown_adapter).write_text(
                f"{time.time():.1f}\n", encoding="utf-8")
        except OSError:
            pass
    return ExecutionOutcome(
        exit_code=None if timed_out and exit_code is None else exit_code,
        timed_out=timed_out,
        wall_s=wall_s,
        stdout_path=stdout_path,
        stderr_path=stderr_path,
        peak_gpu_mem_mb=peak_pid,
        peak_total_gpu_mb=peak_total,
        baseline_total_gpu_mb=baseline_total,
        gpu_note=gpu_note,
        cleanup_verified=cleanup_verified,
        cleanup_note=cleanup_detail,
    )


def publish_outputs(staging: Path, outputs_dir: Path, expected: list[str]) -> list[Path]:
    """Publish expected files from staging into outputs_dir, all-or-nothing.

    Every expected file must exist and be non-empty, and every destination
    must be contained in outputs_dir, before anything is moved. Files are
    then moved into place; if any move fails, already-moved files are rolled
    back to staging and ExecutionError is raised. Finally an atomic
    completion marker (`.publish.complete`) is written — consumers must
    treat an output set as incomplete unless this marker exists (see
    `publication_complete`).
    """
    outputs_dir.mkdir(parents=True, exist_ok=True)
    staging = Path(staging)

    # Phase 1: validate everything before publishing anything. No state
    # changes happen here, so a validation failure leaves outputs_dir
    # untouched.
    sources: list[Path] = []
    destinations: list[Path] = []
    for name in expected:
        source = staging / name
        if not source.is_file() or source.stat().st_size == 0:
            raise ExecutionError(
                f"expected output missing or empty, refusing to publish: {name}")
        destination = (outputs_dir / name).resolve()
        if outputs_dir.resolve() not in destination.parents:
            raise ExecutionError(f"output escapes run directory: {name}")
        sources.append(source)
        destinations.append(destination)

    # Phase 2: move files into place, tracking for rollback on failure.
    published: list[Path] = []
    try:
        for source, destination in zip(sources, destinations):
            os.replace(source, destination)
            published.append(destination)
    except OSError as exc:
        # Roll back anything already moved so a partial publication never
        # masquerades as a complete one.
        for destination in published:
            try:
                name = destination.name
                back = staging / name
                if destination.exists() and not back.exists():
                    os.replace(destination, back)
            except OSError:
                pass
        raise ExecutionError(
            f"output publication failed and was rolled back: {exc}") from exc

    # Phase 3: atomic completion marker written last. A consumer that sees
    # this marker knows every expected file was published.
    manifest = outputs_dir / PUBLISH_COMPLETE_MARKER
    payload = {"files": [str(p) for p in published], "count": len(published)}
    tmp_manifest = outputs_dir / f".publish.complete.{os.getpid()}.tmp"
    try:
        tmp_manifest.write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_manifest, manifest)
    except OSError as exc:
        # Marker write failed: roll back the moved files too.
        for destination in published:
            try:
                name = destination.name
                back = staging / name
                if destination.exists() and not back.exists():
                    os.replace(destination, back)
            except OSError:
                pass
        raise ExecutionError(
            f"publish completion marker failed and was rolled back: {exc}") from exc
    return published


def publication_complete(outputs_dir: Path) -> bool:
    """True only if a previous publish_outputs run completed all-or-nothing.

    Consumers should only recognize an output set when this returns True.
    """
    return (Path(outputs_dir) / PUBLISH_COMPLETE_MARKER).is_file()


def publication_manifest(outputs_dir: Path) -> dict | None:
    """Return the publish manifest if the publication completed, else None."""
    path = Path(outputs_dir) / PUBLISH_COMPLETE_MARKER
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
