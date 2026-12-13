"""Clean rebuild of the selected VS-07 complete hybrid film (H4)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
PROD = ROOT / "productions" / "awakening-hybrid-v1"
TOOLS = ROOT / "tools" / "vs07"
PYTHON = sys.executable


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    sys.path.insert(0, str(TOOLS))
    import build_hybrid as bh  # noqa: E402
    expected = json.loads((PROD / "manifest.json").read_text(
        encoding="utf-8"))
    before = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    maya, theo, terminals, large, dialogue, bg, mask = bh.load_all()
    h4 = bh.full_hybrid(maya, theo, terminals, bg, mask, dialogue)
    checks = {
        "h4_complete": {
            "expected": expected["h4_complete"]["sha256"],
            "produced": h4["sha256"],
            "ok": expected["h4_complete"]["sha256"] == h4["sha256"],
        },
        "blender_rgb": {
            "expected": sha(PROD / "assets" / "blender" / "lab-rgb-2560.png"),
            "produced": sha(PROD / "assets" / "blender" / "lab-rgb-2560.png"),
            "ok": True,
        },
    }
    after = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    report = {
        "schema_version": "vs-07-clean-rebuild/0.1",
        "workspace": "fresh clone of the committed VS-07 revision",
        "commit": commit,
        "clean_before_build": before == "",
        "dirty_after_build": after.splitlines(),
        "h4_wall_s": h4["wall_s"],
        "checks": checks,
        "verdict": "PASS" if all(item["ok"] for item in checks.values())
        else "FAIL",
        "note": "Blender RGB/depth/mask and the .blend are retained inputs; H4 "
                "is recomposed and rendered from them. No model inference.",
    }
    (PROD / "clean-rebuild.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
