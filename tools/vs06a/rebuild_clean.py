"""Clean-workspace rebuild of the selected VS-06A combined candidate.

Rebuilds the performance source and the V5 direction+art combined film. The
model-directed film is retained but not rerun; no model inference is needed.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
PROD = ROOT / "productions" / "awakening-vector-v1a"
TOOLS = ROOT / "tools" / "vs06a"
PYTHON = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sys.path.insert(0, str(TOOLS))
    import build_candidates as bc  # noqa: E402
    required = [PROD / "candidates.json", PROD / "defects.json",
                PROD / "director" / "closure.json",
                PROD / "assets" / "audio" / "scene-1-mix.wav"]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"clean clone missing inputs: {missing}")
    before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    expected = json.loads((PROD / "candidates.json").read_text(
        encoding="utf-8"))
    started = time.time()
    v3 = bc.render_variant("v3-performance", model=False)
    v5 = bc.build_direction(
        "v5-combined", bc.CAND / "v3-performance" / "film.mp4",
        bc.CAND / "v3-performance" / "shots",
        bc.CAND / "v5-combined" / "film.mp4", grade=True)
    checks = {
        "v3_performance": {
            "expected": expected["v3_performance"]["sha256"],
            "produced": v3["sha256"],
            "ok": expected["v3_performance"]["sha256"] == v3["sha256"],
        },
        "v5_combined": {
            "expected": expected["v5_combined"]["sha256"],
            "produced": v5["sha256"],
            "ok": expected["v5_combined"]["sha256"] == v5["sha256"],
        },
        "v1_accepted": {
            "expected": expected["v1"]["sha256"],
            "produced": sha(bc.CAND / "v1-accepted.mp4"),
            "ok": expected["v1"]["sha256"] == sha(bc.CAND / "v1-accepted.mp4"),
        },
    }
    after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    report = {
        "schema_version": "vs-06a-clean-rebuild/0.1",
        "workspace": "fresh clone of the committed VS-06A revision",
        "commit": commit,
        "clean_before_build": before == "",
        "dirty_after_build": after.splitlines(),
        "wall_s": round(time.time() - started, 2),
        "checks": checks,
        "verdict": "PASS" if all(item["ok"] for item in checks.values())
        else "FAIL",
        "note": "selected combined candidate rebuilt from retained VS-06 "
                "assets and code; the model was not rerun",
    }
    (PROD / "clean-rebuild.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
