"""VH-03 WP-A: stage-timing probe for the Jeveration pipeline (experiment tool).

Runs in the Jeveration venv. Separates process startup, imports, pipeline
construction (checkpoint read + model build + device transfer), synchronized
inference, decode/serialize, and shutdown — answering "load vs inference?"
with synchronized GPU timings and framework memory counters.

Usage:
  C:\\tools\\Jeveration\\.venv\\Scripts\\python.exe tools/vh03/measure_stages.py
      --weights <jeveration.pt> --decoder <decoder512.pt>
      --prompt "..." --seed 0 --out build/vh03/stages.json

Prints one JSON document to stdout; the caller decides where to retain it.
No network, no registry, no harness imports — pure observation.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import time


def _w32_mem() -> dict:
    """Host + process memory via Win32 API (no third-party deps)."""
    out: dict = {}
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong),
                        ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong),
                        ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong),
                        ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong),
                        ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        stat = MEMORYSTATUSEX()
        stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
        out["host_avail_mb"] = round(stat.ullAvailPhys / 1048576, 1)

        class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong),
                        ("PageFaultCount", ctypes.c_ulong),
                        ("PeakWorkingSetSize", ctypes.c_size_t),
                        ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t),
                        ("PeakPagefileUsage", ctypes.c_size_t)]
        counters = PROCESS_MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        if ctypes.windll.psapi.GetProcessMemoryInfo(
                handle, ctypes.byref(counters), counters.cb):
            out["process_working_set_mb"] = round(counters.WorkingSetSize / 1048576, 1)
            out["process_peak_working_set_mb"] = round(counters.PeakWorkingSetSize / 1048576, 1)
    except Exception as exc:  # noqa: BLE001 - measurement only; report, don't fail
        out["error"] = str(exc)
    return out


def main() -> int:
    t0 = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--decoder", required=True)
    ap.add_argument("--prompt", default="An oil painting of sunflowers in a blue ceramic vase")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--install-root", default="C:/tools/Jeveration",
                    help="Jeveration install dir (provides the jeveration package).")
    args = ap.parse_args()

    sys.path.insert(0, args.install_root)

    stages: dict = {"t0_process_spawn_approx": t0}
    import torch  # noqa: E402

    stages["t1_imports_done"] = time.time()
    stages["cuda_available"] = bool(torch.cuda.is_available())
    stages["torch_version"] = torch.__version__
    stages["host_mem_before"] = _w32_mem()

    from jeveration import JeverationPipeline  # noqa: E402

    stages["t2_pipeline_import_done"] = time.time()
    pipe = JeverationPipeline(args.weights, decoder=args.decoder, device=args.device)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    stages["t3_pipeline_ready"] = time.time()
    stages["framework_mem_after_load"] = {
        "allocated_mb": round(torch.cuda.memory_allocated() / 1048576, 1)
        if torch.cuda.is_available() else None,
        "reserved_mb": round(torch.cuda.memory_reserved() / 1048576, 1)
        if torch.cuda.is_available() else None,
        "max_allocated_mb": round(torch.cuda.max_memory_allocated() / 1048576, 1)
        if torch.cuda.is_available() else None,
    }
    stages["host_mem_after_load"] = _w32_mem()

    gen = pipe.generator(args.seed)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    stages["t4_inference_start_synced"] = time.time()
    images = pipe.text_to_image([args.prompt], gen)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    stages["t5_inference_done_synced"] = time.time()
    stages["framework_mem_after_infer"] = {
        "allocated_mb": round(torch.cuda.memory_allocated() / 1048576, 1)
        if torch.cuda.is_available() else None,
        "reserved_mb": round(torch.cuda.memory_reserved() / 1048576, 1)
        if torch.cuda.is_available() else None,
        "max_allocated_mb": round(torch.cuda.max_memory_allocated() / 1048576, 1)
        if torch.cuda.is_available() else None,
    }
    from PIL import Image as _Image

    _Image.fromarray(images[0]).save("_stage_probe_tmp.png")
    os.remove("_stage_probe_tmp.png")
    stages["t6_serialized"] = time.time()
    stages["host_mem_after_infer"] = _w32_mem()

    def dt(a: str, b: str) -> float:
        return round(stages[b] - stages[a], 3)

    stages["derived"] = {
        "process_startup_plus_imports_s": dt("t0_process_spawn_approx", "t1_imports_done"),
        "pipeline_import_s": dt("t1_imports_done", "t2_pipeline_import_done"),
        "pipeline_construct_load_transfer_s": dt("t2_pipeline_import_done", "t3_pipeline_ready"),
        "inference_synced_s": dt("t4_inference_start_synced", "t5_inference_done_synced"),
        "serialize_s": dt("t5_inference_done_synced", "t6_serialized"),
        "end_to_end_s": dt("t0_process_spawn_approx", "t6_serialized"),
    }
    print(json.dumps(stages, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
