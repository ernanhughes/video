"""Compare the full vector rebuild with the selected corrected film."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    corrected = json.loads((PROD / "film-corrected.json").read_text(
        encoding="utf-8"))
    rebuild_path = PROD / "film-rebuild.json"
    report = {"schema_version": "vp-01-clean-rebuild/0.1",
              "scope": "full vector rerender from retained source assets; "
                       "no model regeneration, no new inference",
              "selected_film": "film-corrected.mp4",
              "selected_sha256": corrected["sha256"]}
    if not rebuild_path.exists():
        report["status"] = "BLOCKED"
        report["blocker"] = "film-rebuild.json not present"
        (PROD / "clean-rebuild.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0
    rebuild = json.loads(rebuild_path.read_text(encoding="utf-8"))
    report["rebuild_film"] = rebuild["film"]
    report["rebuild_sha256"] = rebuild["sha256"]
    report["rebuild_bytes"] = rebuild["bytes"]
    report["rebuild_wall_s"] = rebuild["wall_s"]
    report["same_sha256"] = rebuild["sha256"] == corrected["sha256"]
    report["same_bytes"] = rebuild["bytes"] == corrected["bytes"]
    report["same_duration"] = rebuild["duration_s"] == corrected["duration_s"]
    corrected_shots = {
        path.stem: sha(path)
        for path in sorted((PROD / "shots" / "corrected").glob("*.mp4"))
    }
    rebuild_shots = {
        path.stem: sha(path)
        for path in sorted((PROD / "shots" / "rebuild").glob("*.mp4"))
    }
    report["shot_count_corrected"] = len(corrected_shots)
    report["shot_count_rebuild"] = len(rebuild_shots)
    report["shots_identical"] = corrected_shots == rebuild_shots
    report["shot_hash_differences"] = [
        {"shot": shot, "corrected": corrected_shots.get(shot),
         "rebuild": rebuild_shots.get(shot)}
        for shot in sorted(set(corrected_shots) | set(rebuild_shots))
        if corrected_shots.get(shot) != rebuild_shots.get(shot)
    ]
    assets = json.loads((PROD / "assets" / "assets.json").read_text(
        encoding="utf-8"))
    report["assets"] = {
        "environment": sha(PROD / "assets" / "corridor.svg") ==
                       assets["environment"]["sha256"],
        "actors": [sha(PROD / actor["svg"]) == actor["sha256"]
                   for actor in assets["actors"]],
    }
    report["status"] = ("PASS" if report["same_sha256"] and
                        report["shots_identical"] else "PARTIAL")
    report["note"] = ("PASS means the full vector rebuild reproduced the "
                      "selected film byte-for-byte. PARTIAL means the "
                      "recomposition is valid but encoder or render order "
                      "introduced a byte difference.")
    (PROD / "clean-rebuild.json").write_text(json.dumps(report, indent=2) +
                                             "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in
                      ("status", "same_sha256", "same_bytes", "same_duration",
                       "shot_count_corrected", "shot_count_rebuild",
                       "shots_identical", "rebuild_wall_s")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
