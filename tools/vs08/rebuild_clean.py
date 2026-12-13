"""Clean rebuild of the selected VS-08 corrected film."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
PROD = ROOT / "productions" / "awakening-hybrid-v2"
TOOLS = ROOT / "tools" / "vs08"
PYTHON = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sys.path.insert(0, str(TOOLS))
    import build_corrected as bc  # noqa: E402
    expected = json.loads((PROD / "corrections.json").read_text(
        encoding="utf-8"))
    before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    bc.main()
    produced = json.loads((PROD / "corrections.json").read_text(
        encoding="utf-8"))
    checks = {
        "film_corrected": {
            "expected": expected["film"]["sha256"],
            "produced": produced["film"]["sha256"],
            "ok": expected["film"]["sha256"] == produced["film"]["sha256"],
        },
    }
    after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    report = {
        "schema_version": "vs-08-clean-rebuild/0.1",
        "workspace": "fresh clone of the committed VS-08 revision",
        "commit": commit,
        "clean_before_build": before == "",
        "dirty_after_build": after.splitlines(),
        "checks": checks,
        "verdict": "PASS" if all(item["ok"] for item in checks.values())
        else "FAIL",
        "note": "starts from retained H4 Blender plates and assets; no model "
                "inference; corrections B/C only",
    }
    (PROD / "clean-rebuild.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
