"""Clean-workspace replay/rebuild for VS-05.

Run from the root of a fresh clone. Rebuilds the rig, terminal revisions,
performance shots, film, emotional clips and comparison using only committed
sources plus the installed toolchain, then compares content hashes with the
committed manifests.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
V2 = ROOT / "examples" / "harness" / "vector-actor" / "v2"
TOOLS = ROOT / "tools" / "vs05"
PYTHON = sys.executable


def sha(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(script: str, log: Path) -> dict:
    started = time.time()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    env.pop("VS05_RESYNTH_VOICE", None)
    process = subprocess.run([PYTHON, str(TOOLS / script)], cwd=ROOT,
                             env=env, capture_output=True, text=True)
    log.write_text((process.stdout or "") + (process.stderr or ""),
                   encoding="utf-8")
    if process.returncode != 0:
        raise SystemExit(f"{script} failed; see {log}")
    return {"script": script, "wall_s": round(time.time() - started, 2)}


def main() -> int:
    required = [
        V2 / "assets" / "source-engineer.svg",
        V2 / "assets" / "source-terminal.svg",
        V2 / "assets" / "voice-line.wav",
        V2 / "manifest.json",
        V2 / "emotions" / "manifest.json",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"clean clone is missing inputs: {missing}")
    before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    expected = json.loads((V2 / "manifest.json").read_text(encoding="utf-8"))
    expected_emotions = json.loads(
        (V2 / "emotions" / "manifest.json").read_text(encoding="utf-8"))
    logs = ROOT / "build" / "vs05-clean-logs"
    logs.mkdir(parents=True, exist_ok=True)
    steps = [
        run("build_rig_v2.py", logs / "rig.log"),
        run("build_performance.py", logs / "performance.log"),
        run("emotions.py", logs / "emotions.log"),
    ]
    produced = json.loads((V2 / "manifest.json").read_text(encoding="utf-8"))
    produced_emotions = json.loads(
        (V2 / "emotions" / "manifest.json").read_text(encoding="utf-8"))
    checks = {
        "rig_sha256": {
            "expected": expected["rig"]["sha256"],
            "produced": produced["rig"]["sha256"],
            "ok": expected["rig"]["sha256"] == produced["rig"]["sha256"],
        },
        "film_sha256": {
            "expected": expected["films"]["final"]["sha256"],
            "produced": produced["films"]["final"]["sha256"],
            "ok": expected["films"]["final"]["sha256"]
            == produced["films"]["final"]["sha256"],
        },
        "walk_sha256": {
            "expected": expected["films"]["walk"]["sha256"],
            "produced": produced["films"]["walk"]["sha256"],
            "ok": expected["films"]["walk"]["sha256"]
            == produced["films"]["walk"]["sha256"],
        },
        "contact_shot_local_frame": {
            "expected": expected["contact"]["shot_local_frame"],
            "produced": produced["contact"]["shot_local_frame"],
            "ok": expected["contact"]["shot_local_frame"]
            == produced["contact"]["shot_local_frame"],
        },
        "trace_sha256": {
            "expected": expected["trace"]["sha256"],
            "produced": produced["trace"]["sha256"],
            "ok": expected["trace"]["sha256"] == produced["trace"]["sha256"],
        },
        "comparison_sha256": {
            "expected": expected_emotions["comparison"]["sha256"],
            "produced": produced_emotions["comparison"]["sha256"],
            "ok": expected_emotions["comparison"]["sha256"]
            == produced_emotions["comparison"]["sha256"],
        },
    }
    for name in ("excited", "frightened", "concealed"):
        checks[f"clip_{name}_sha256"] = {
            "expected": expected_emotions["clips"][name]["sha256"],
            "produced": produced_emotions["clips"][name]["sha256"],
            "ok": expected_emotions["clips"][name]["sha256"]
            == produced_emotions["clips"][name]["sha256"],
        }
    after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    report = {
        "schema_version": "vs-05-clean-rebuild/0.1",
        "workspace": "fresh clone of the committed VS-05 revision",
        "commit": commit,
        "clean_before_build": before == "",
        "dirty_after_build": after.splitlines(),
        "steps": steps,
        "checks": checks,
        "verdict": "PASS" if all(item["ok"] for item in checks.values())
        else "FAIL",
        "note": "generated frame directories are gitignored; hash equality of "
                "the committed rig, film, walk and emotional clips is the "
                "rebuild evidence",
    }
    (V2 / "clean-rebuild.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
