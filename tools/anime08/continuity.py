"""ANIME-08: per-shot world-state continuity checks (editable manifests)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
from video_runtime.cinematic import load_manifest  # noqa: E402

M = REPO / "tools/anime08/manifests"
# Narrative expectation: book at rest until pickup; placed from f06 onward.
PLACED = {"shot_f06_placed", "shot_f07_settle", "shot_f08_close"}
REST = [0.24, -0.41, 0.691]
PLACED_POS = [0.55, -0.35, 0.691]

issues = []
report = {}
for p in sorted(M.glob("shot_f*.json")):
    m = load_manifest(p)
    if not m.world:
        continue
    inst = {i.instance_id: i for i in m.world.environment.instances}
    state = m.world.state.objects
    rec = {"book_instance": inst["book-1"].position,
           "book_state": state["book-1"].get("position"),
           "expected": PLACED_POS if m.id in PLACED else REST}
    if rec["book_instance"] != rec["book_state"]:
        issues.append(f"{m.id}: instance/state mismatch {rec}")
    if rec["book_instance"] != rec["expected"]:
        issues.append(f"{m.id}: book at {rec['book_instance']} "
                      f"expected {rec['expected']}")
    cup_i = inst["cup-1"].position
    if cup_i != state["cup-1"].get("position"):
        issues.append(f"{m.id}: cup instance/state mismatch")
    report[m.id] = rec

(REPO / ".tools/anime08/continuity.json").write_text(
    json.dumps({"shots": report, "issues": issues}, indent=2))
print("CONTINUITY_ISSUES:", len(issues))
for i in issues:
    print(" -", i)
