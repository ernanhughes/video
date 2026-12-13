"""VM-01 clean rebuild of the selected new clips and revised film."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
CLIPS = VM / "clips"
CAND = VM / "candidates" / "pass1"
sys.path.insert(0, str(REPO / "tools" / "vm01"))
import build_corridor_clips as bcc  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    CAND.mkdir(parents=True, exist_ok=True)
    selected = {
        "corridor-ots.mp4": CLIPS / "corridor-ots.mp4",
        "corridor-restaged-s8.mp4": CLIPS / "corridor-restaged-s8.mp4",
        "corridor-facial-growing_unease.mp4":
            CLIPS / "corridor-facial-growing_unease.mp4",
        "film-revised.mp4": VM / "film-revised.mp4",
    }
    before = {}
    for name, path in selected.items():
        if not path.exists():
            raise SystemExit(f"missing selected artifact {path}")
        dest = CAND / name
        shutil.copy2(path, dest)
        before[name] = {"sha256": sha(dest), "bytes": dest.stat().st_size}
    started = time.time()
    assets = bcc.vp.load_assets()
    timeline = bcc.vp.build_timeline(assets)
    views = bcc.load_views()
    ots = bcc.ots_clip(assets, views)
    restaged = bcc.restaged_s8(assets, timeline)
    facial = bcc.facial_clip(assets, "growing_unease")
    revised = bcc.build_revised_film()
    after = {
        "corridor-ots.mp4": {"sha256": sha(CLIPS / "corridor-ots.mp4"),
                             "bytes": (CLIPS / "corridor-ots.mp4").stat().st_size},
        "corridor-restaged-s8.mp4": {
            "sha256": sha(CLIPS / "corridor-restaged-s8.mp4"),
            "bytes": (CLIPS / "corridor-restaged-s8.mp4").stat().st_size},
        "corridor-facial-growing_unease.mp4": {
            "sha256": sha(CLIPS / "corridor-facial-growing_unease.mp4"),
            "bytes": (CLIPS / "corridor-facial-growing_unease.mp4").stat().st_size},
        "film-revised.mp4": {"sha256": sha(VM / "film-revised.mp4"),
                             "bytes": (VM / "film-revised.mp4").stat().st_size},
    }
    rows = []
    for name in before:
        rows.append({"artifact": name, "before": before[name],
                     "after": after[name],
                     "same_sha256": before[name]["sha256"] ==
                                    after[name]["sha256"],
                     "same_bytes": before[name]["bytes"] ==
                                   after[name]["bytes"]})
    status = "PASS" if all(row["same_sha256"] for row in rows) else "PARTIAL"
    record = {
        "schema_version": "vm-01-clean-rebuild/0.1",
        "scope": "full vector rerender of selected new clips from retained "
                 "assets; revised film recomposed from retained shots; no "
                 "model regeneration",
        "status": status,
        "wall_s": round(time.time() - started, 2),
        "artifacts": rows,
        "ots": ots,
        "restaged_s8": restaged,
        "facial": facial,
        "revised_film": revised,
        "note": "PASS means all selected new clips and the revised film "
                "reproduced byte-for-byte from retained assets.",
    }
    (VM / "clean-rebuild.json").write_text(json.dumps(record, indent=2) +
                                           "\n", encoding="utf-8")
    print(json.dumps({"status": status,
                      "wall_s": record["wall_s"],
                      "artifacts": [(row["artifact"], row["same_sha256"])
                                    for row in rows]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
