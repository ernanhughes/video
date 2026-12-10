"""VH-07 WP-H: bounded generative synthesis experiment (needs authorization).

Three keyframes from the Level-1 walk (start/mid/end) through Jeveration
hed- and depth-conditioned generation via the persistent worker (one cold
load, sequential warm requests). Compares: original render, hed synthesis,
depth synthesis. Retains timings, outputs, and per-request receipts.

Usage (model env authorized in the shell):
  $env:VIDEO_ALLOW_GENERATIVE=1
  python tools/vh07/synth_experiment.py --out build/vh07/synth-exp
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_models.resident import PersistentWorker  # noqa: E402

SNAP = ("C:/huggingface_models/hub/models--linlinlinlinsdada--Jeveration"
        "/snapshots/48c66dceebe76fbfa588072547d5360f8029ee29")
KEYFRAMES = [
    ("kf-start", "build/vh07/level1/frames/frame_0001.png",
     "an anime-style puppet character at the start of a walk, neutral background"),
    ("kf-mid", "build/vh07/level1/frames/frame_0024.png",
     "an anime-style puppet character mid-stride while walking, neutral background"),
    ("kf-end", "build/vh07/level1/frames/frame_0048.png",
     "an anime-style puppet character at the end of a walk, neutral background"),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/vh07/synth-exp")
    args = ap.parse_args()

    if os.environ.get("VIDEO_ALLOW_GENERATIVE") != "1":
        raise SystemExit("refused: set VIDEO_ALLOW_GENERATIVE=1 to authorize")
    out = REPO / args.out
    (out / "images").mkdir(parents=True, exist_ok=True)
    worker = PersistentWorker(
        python=Path("C:/tools/Jeveration/.venv/Scripts/python.exe"),
        script=REPO / "tools" / "vh03" / "jeveration_worker.py",
        script_args=["--weights", f"{SNAP}/jeveration.pt",
                     "--decoder", f"{SNAP}/decoder512.pt",
                     "--source-decoder", f"{SNAP}/source_decoder512.pt"],
        run_dir=out / "worker")
    results: dict = {"keyframes": []}
    try:
        handshake = worker.start()
        results["handshake"] = {"load_s": handshake.load_s,
                                "torch": handshake.torch_version}
        for name, rel, caption in KEYFRAMES:
            src = REPO / rel
            if not src.is_file():
                results["keyframes"].append({"id": name, "status": "skipped",
                                              "reason": f"missing {rel}"})
                continue
            entry: dict = {"id": name, "source": rel, "variants": {}}
            for task in ("hed", "depth"):
                dest = out / "images" / f"{name}-{task}.png"
                t0 = time.time()
                try:
                    response = worker.request(
                        {"id": f"{name}-{task}", "op": "i2i", "authorize": True,
                         "task": task, "image": str(src), "caption": caption,
                         "seed": 7, "from_photo": True, "out": str(dest)},
                        timeout_s=1200.0)
                except Exception as exc:  # noqa: BLE001 - record, don't crash batch
                    entry["variants"][task] = {"status": "error", "error": str(exc)[:300]}
                    continue
                entry["variants"][task] = {
                    "status": response.get("status"),
                    "wall_s": round(time.time() - t0, 1),
                    "inference_s": (response.get("timings") or {}).get("inference_synced_s"),
                    "output": str(dest.relative_to(REPO)) if dest.is_file() else None,
                    "error": response.get("error", "")[:300] if response.get("status") != "ok" else "",
                }
            results["keyframes"].append(entry)
            (out / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
            print(f"{name}: " + ", ".join(
                f"{t}={entry['variants'][t].get('status')}" for t in ("hed", "depth")))
    finally:
        results["shutdown_clean"] = worker.shutdown()
        (out / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("done:", out / "results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
