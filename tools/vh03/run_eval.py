"""VH-03 WP-G: evaluator qualification batch (experiment tool).

Observes each non-held-out eval case with Qwen2.5-VL (one cold load per
case), aligns blind observations against ground truth deterministically,
and writes results + a summary. Held-out cases are NEVER touched here.

Usage (model env authorized in the shell):
  $env:VIDEO_ALLOW_GENERATIVE=1
  .\\venv\\Scripts\\python.exe tools/vh03/run_eval.py --out build/vh03/eval-results.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_models.qwen_vl import QwenVLAdapter  # noqa: E402
from video_models.receipts import ReceiptStore  # noqa: E402
from video_runtime.providers import GenerationStatus  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(REPO / "benchmarks" / "eval" / "v0.1" / "cases.json"))
    ap.add_argument("--inputs", default=str(REPO / "benchmarks" / "eval" / "v0.1" / "inputs"))
    ap.add_argument("--model-dir", default=str(REPO / ".tools" / "anime05" / "models" / "Qwen2.5-VL-3B-Instruct"))
    ap.add_argument("--out", default="build/vh03/eval-results.json")
    ap.add_argument("--ids", default="",
                    help="Comma-separated case ids to run (default: all non-held-out).")
    args = ap.parse_args()

    corpus = json.loads(Path(args.cases).read_text(encoding="utf-8"))
    wanted = {item.strip() for item in args.ids.split(",") if item.strip()}
    cases = [c for c in corpus["cases"]
             if not c.get("held_out") and (not wanted or c["id"] in wanted)]
    receipts = ReceiptStore(REPO / "runs")
    adapter = QwenVLAdapter(
        model_dir=Path(args.model_dir), python=Path(sys.executable),
        script=REPO / "tools" / "vh03" / "vl_observe.py",
        receipts=receipts, model_id="qwen-vl-local")

    results = {"model": "qwen-vl-local", "cases": []}
    try:
        previous = json.loads(Path(args.out).read_text(encoding="utf-8"))
        previous_by_id = {c["id"]: c for c in previous.get("cases", [])}
    except (OSError, ValueError):
        previous_by_id = {}
    done = {cid for cid, c in previous_by_id.items() if c.get("status") == "succeeded"}
    results["cases"] = [previous_by_id[cid] for cid in
                        [c["id"] for c in cases] if cid in done]
    for case in cases:
        if case["id"] in done:
            print(f"{case['id']}: already succeeded, skipping", flush=True)
            continue
        image = str(Path(args.inputs) / Path(case["image"]).name)
        started = time.time()
        observed = adapter.observe(image, allow_inference=True,
                                   request_id=f"eval-{case['id']}")
        if observed.status == GenerationStatus.REFUSED and "cooldown" in (observed.error or ""):
            print(f"{case['id']}: cooldown active, waiting 75s and retrying once", flush=True)
            time.sleep(75)
            observed = adapter.observe(image, allow_inference=True,
                                       request_id=f"eval-{case['id']}-retry")
        alignment = None
        if observed.status == GenerationStatus.SUCCEEDED and observed.observation is not None:
            alignment = QwenVLAdapter.align(
                observed.observation, required=case["required"],
                prohibited=case["prohibited"],
                expected_count=case.get("expected_count"),
                observation_id=observed.request_id)
        results["cases"].append({
            "id": case["id"],
            "expected_count": case.get("expected_count"),
            "status": observed.status.value,
            "error": observed.error,
            "wall_s": round(time.time() - started, 1),
            "observation": observed.observation.model_dump() if observed.observation else None,
            "alignment": alignment.model_dump() if alignment else None,
        })
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"{case['id']}: {observed.status.value}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
