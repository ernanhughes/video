"""Clean-workspace rebuild for the VS-06 Awakening production.

Run from a fresh clone. Rebuilds assets, film, contracts, reports and the
model-proposal stills from retained inputs. The nondeterministic director model
is NOT called; its retained proposal drives the still comparison.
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
PROD = ROOT / "productions" / "awakening-vector-v1"
TOOLS = ROOT / "tools" / "vs06"
PYTHON = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(script: str, log: Path) -> dict:
    started = time.time()
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")
    process = subprocess.run([PYTHON, str(TOOLS / script)], cwd=ROOT,
                             env=env, capture_output=True, text=True)
    log.write_text((process.stdout or "") + (process.stderr or ""),
                   encoding="utf-8")
    if process.returncode != 0:
        raise SystemExit(f"{script} failed; see {log}")
    return {"script": script, "wall_s": round(time.time() - started, 2)}


def main() -> int:
    required = [PROD / "narrative" / "source-spec-v0.2.json",
                PROD / "director" / "proposal-raw.json",
                PROD / "assets" / "characters" / "maya-rig.svg",
                PROD / "assets" / "characters" / "theo-rig.svg",
                PROD / "manifest.json"]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"clean clone missing retained inputs: {missing}")
    before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    expected_manifest = json.loads((PROD / "manifest.json").read_text(
        encoding="utf-8"))
    expected_assets = json.loads((PROD / "assets" / "asset-build.json").read_text(
        encoding="utf-8"))
    expected_reports = json.loads((PROD / "reports" / "reports.json").read_text(
        encoding="utf-8"))
    expected_project = sha(PROD / "project.json")
    expected_contracts = sha(PROD / "contracts.json")
    logs = ROOT / "build" / "vs06-clean-logs"
    logs.mkdir(parents=True, exist_ok=True)
    steps = [
        run("build_assets.py", logs / "assets.log"),
        run("build_film.py", logs / "film.log"),
        run("build_contracts.py", logs / "contracts.log"),
        run("build_reports.py", logs / "reports.log"),
        run("build_director_stills.py", logs / "director-stills.log"),
    ]
    manifest = json.loads((PROD / "manifest.json").read_text(encoding="utf-8"))
    assets = json.loads((PROD / "assets" / "asset-build.json").read_text(
        encoding="utf-8"))
    reports = json.loads((PROD / "reports" / "reports.json").read_text(
        encoding="utf-8"))
    checks = {
        "film_sha256": {
            "expected": expected_manifest["film"]["sha256"],
            "produced": manifest["film"]["sha256"],
            "ok": expected_manifest["film"]["sha256"]
            == manifest["film"]["sha256"],
        },
        "trace_sha256": {
            "expected": expected_manifest["trace"]["sha256"],
            "produced": manifest["trace"]["sha256"],
            "ok": expected_manifest["trace"]["sha256"]
            == manifest["trace"]["sha256"],
        },
        "project_sha256": {
            "expected": expected_project, "produced": sha(PROD / "project.json"),
            "ok": expected_project == sha(PROD / "project.json"),
        },
        "contracts_sha256": {
            "expected": expected_contracts,
            "produced": sha(PROD / "contracts.json"),
            "ok": expected_contracts == sha(PROD / "contracts.json"),
        },
        "environment_sha256": {
            "expected": expected_assets["environment"]["sha256"],
            "produced": assets["environment"]["sha256"],
            "ok": expected_assets["environment"]["sha256"]
            == assets["environment"]["sha256"],
        },
        "maya_rig_sha256": {
            "expected": expected_assets["characters"]["maya"]["rig_sha256"],
            "produced": assets["characters"]["maya"]["rig_sha256"],
            "ok": expected_assets["characters"]["maya"]["rig_sha256"]
            == assets["characters"]["maya"]["rig_sha256"],
        },
        "theo_rig_sha256": {
            "expected": expected_assets["characters"]["theo"]["rig_sha256"],
            "produced": assets["characters"]["theo"]["rig_sha256"],
            "ok": expected_assets["characters"]["theo"]["rig_sha256"]
            == assets["characters"]["theo"]["rig_sha256"],
        },
        "contact_sheet_sha256": {
            "expected": expected_reports["contact_sheet"]["sha256"],
            "produced": reports["contact_sheet"]["sha256"],
            "ok": expected_reports["contact_sheet"]["sha256"]
            == reports["contact_sheet"]["sha256"],
        },
        "comparison_sha256": {
            "expected": expected_reports["comparisons"]["matched"]["sha256"],
            "produced": reports["comparisons"]["matched"]["sha256"],
            "ok": expected_reports["comparisons"]["matched"]["sha256"]
            == reports["comparisons"]["matched"]["sha256"],
        },
    }
    for index, shot in enumerate(expected_manifest["shots"]):
        produced = manifest["shots"][index]
        checks[f"shot_{shot['id']}_sha256"] = {
            "expected": shot["sha256"], "produced": produced["sha256"],
            "ok": shot["sha256"] == produced["sha256"],
        }
    after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    report = {
        "schema_version": "vs-06-clean-rebuild/0.1",
        "workspace": "fresh clone of the committed VS-06 revision",
        "commit": commit,
        "clean_before_build": before == "",
        "dirty_after_build": after.splitlines(),
        "steps": steps,
        "checks": checks,
        "verdict": "PASS" if all(item["ok"] for item in checks.values())
        else "FAIL",
        "note": "the model is not rerun; the retained proposal drives the "
                "director stills. Generated frame directories are ignored.",
    }
    (PROD / "clean-rebuild.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
