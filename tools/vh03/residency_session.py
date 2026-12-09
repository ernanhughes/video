"""VH-03 WP-C: residency qualification session driver (experiment tool).

Fixed WP-C sequence against a persistent Jeveration worker:
  handshake -> ping -> 1 initial t2i -> 4 warm t2i (varied) ->
  1 same-seed repeat -> ping -> shutdown,
with a GPU lease held throughout and verified release after.

Usage (model venv python is the WORKER; driver runs in the video venv):
  .\\venv\\Scripts\\python.exe tools/vh03/residency_session.py --session wp-c-01

Writes build/vh03/residency/<session>.json with every response.
Requires VIDEO_ALLOW_GENERATIVE=1 (per-request authorize flags carry it).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_harness.leases import acquire, heartbeat, release  # noqa: E402
from video_models.resident import PersistentWorker  # noqa: E402

SNAP = ("C:/huggingface_models/hub/models--linlinlinlinsdada--Jeveration"
        "/snapshots/48c66dceebe76fbfa588072547d5360f8029ee29")
PROMPTS = [
    ("An oil painting of sunflowers in a blue ceramic vase, thick brush strokes.", 0),
    ("A futuristic artificial intelligence research laboratory, blue-white lighting.", 7),
    ("A portrait of a research engineer in a dark blue uniform.", 11),
    ("A laboratory corridor with two doorways, one-point perspective.", 21),
    ("A red vintage car parked on a cobblestone street.", 33),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="wp-c-01")
    ap.add_argument("--worker", default=str(REPO / "tools" / "vh03" / "jeveration_worker.py"))
    ap.add_argument("--python", default="C:/tools/Jeveration/.venv/Scripts/python.exe")
    args = ap.parse_args()

    session_dir = REPO / "build" / "vh03" / "residency" / args.session
    session_dir.mkdir(parents=True, exist_ok=True)
    log: dict = {"session": args.session, "events": []}

    def record(kind: str, payload: dict) -> None:
        log["events"].append({"t": time.time(), "kind": kind, **payload})
        (session_dir / "session.json").write_text(json.dumps(log, indent=2), encoding="utf-8")

    lease_root = REPO / "runs" / ".leases"
    lease = acquire(lease_root, owner=f"residency-{args.session}", model_id="jeveration-local")
    record("lease_acquired", {"owner": lease.owner})
    worker = PersistentWorker(
        python=Path(args.python), script=Path(args.worker),
        script_args=["--weights", f"{SNAP}/jeveration.pt",
                     "--decoder", f"{SNAP}/decoder512.pt",
                     "--source-decoder", f"{SNAP}/source_decoder512.pt"],
        run_dir=session_dir / "worker")
    try:
        handshake = worker.start()
        record("handshake", {"launcher_pid": handshake.launcher_pid,
                             "worker_pid": handshake.worker_pid,
                             "load_s": handshake.load_s,
                             "adapter_version": handshake.adapter_version,
                             "torch": handshake.torch_version, "cuda": handshake.cuda})
        record("ping", worker.ping())
        heartbeat(lease_root, lease.owner)
        for index, (prompt, seed) in enumerate(PROMPTS):
            out = session_dir / f"warm-{index:02d}.png"
            response = worker.request(
                {"id": f"t2i-{index}", "op": "t2i", "authorize": True,
                 "prompt": prompt, "seed": seed, "out": str(out)},
                timeout_s=1200.0)
            record("t2i", {"index": index, "response": response})
            heartbeat(lease_root, lease.owner)
        repeat_out = session_dir / "repeat-s0.png"
        response = worker.request(
            {"id": "t2i-repeat", "op": "t2i", "authorize": True,
             "prompt": PROMPTS[0][0], "seed": PROMPTS[0][1],
             "out": str(repeat_out)},
            timeout_s=1200.0)
        record("repeat", {"response": response})
        record("ping_final", worker.ping())
    finally:
        ok = worker.shutdown()
        record("shutdown", {"clean": ok})
        release(lease_root, lease.owner)
        record("lease_released", {})
    print(json.dumps({"session": args.session, "events": len(log["events"]),
                      "dir": str(session_dir)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
