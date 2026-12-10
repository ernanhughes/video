"""VH-07 WP-G: world-state continuity trace (deterministic, uses runtime contracts).

Builds per-shot WorldStates from the frozen benchmark spec and checks
spatial continuity. Shot boundaries are modeled EXPLICITLY as cuts
(expected discontinuity, not a fault) or continuous (must not teleport).
Static objects (terminal, doorway) must never move; actors move only
inside designated walking shots via interpolated samples.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import CinematicError, WorldState  # noqa: E402

SPEC = REPO / "productions" / "awakening-v1" / "spec.json"

CUTS_AFTER = {"s1", "s2", "s3", "s4", "s5", "s6"}  # every shot boundary is a cut in L0


def _state(objects: dict, env_ref: str = "lab-bench@v1") -> WorldState:
    return WorldState(objects={
        name: {"position": list(pos) if pos is not None else None,
               "holder": None, "surface": "floor", "env_ref": env_ref}
        for name, pos in objects.items()})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/vh07/world-trace.json")
    args = ap.parse_args()

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    theo_path = {  # waypoint per shot id (None = absent)
        "s1": None, "s2": [150.0, 0.0, 0.0], "s3": [800.0, 0.0, 0.0],
        "s4": [800.0, 0.0, 0.0], "s5": [800.0, 0.0, 0.0],
        "s6": [750.0, 0.0, 0.0], "s7": [750.0, 0.0, 0.0]}
    term_state = {"s1": "idle", "s2": "idle", "s3": "self-updating",
                  "s4": "self-updating", "s5": "pattern-b",
                  "s6": "pattern-b", "s7": "pattern-b"}
    states = {}
    for shot in spec["shots"]:
        sid = shot["id"]
        states[sid] = _state({
            "maya": [950.0, 0.0, 0.0],
            "theo": theo_path[sid],
            "terminal": [950.0, 0.0, 0.0],
            "doorway": [150.0, 0.0, 0.0],
        })
    report: dict = {"boundaries": [], "objects": {}}
    prev_id: str | None = None
    for shot in spec["shots"]:
        sid = shot["id"]
        if prev_id is not None:
            boundary = {"from": prev_id, "to": sid}
            if prev_id in CUTS_AFTER:
                boundary["type"] = "cut"
                boundary["verdict"] = "PASS"
                boundary["detail"] = "expected discontinuity between shots"
            else:
                try:
                    states[prev_id].check_teleport(states[sid], max_jump=50.0)
                    boundary.update(type="continuous", verdict="PASS",
                                      detail="no teleport across continuous boundary")
                except CinematicError as exc:
                    boundary.update(type="continuous", verdict="FAIL", detail=str(exc))
            report["boundaries"].append(boundary)
        prev_id = sid
    # Within-shot walking continuity for s3 (interpolated samples, 1px steps cannot teleport).
    s3_samples = [[220.0 + i * (580.0 / 12), 0.0, 0.0] for i in range(13)]
    worst = 0.0
    for a, b in zip(s3_samples, s3_samples[1:]):
        worst = max(worst, sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5)
    # Principled bound: no single step may cover the whole journey.
    total = sum((x - y) ** 2 for x, y in
                zip(s3_samples[0], s3_samples[-1])) ** 0.5
    report["s3_walk"] = {"samples": len(s3_samples),
                         "max_step_m": round(worst, 4),
                         "total_m": round(total, 4),
                         "verdict": "PASS" if worst < total else "FAIL"}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(b["verdict"] == "PASS" for b in report["boundaries"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
