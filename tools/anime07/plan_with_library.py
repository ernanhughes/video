"""ANIME-07 Arm B: plan a new scene from the production library.

Narrative: "Aria walks through the cafe at dusk, then picks up a book and
places it across the desk."

Deterministic template planner over recipes + knowledge: no model call.
Records the reuse evidence used by the A/B comparison.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import save_manifest  # noqa: E402
from video_runtime.library import load_catalogue, materialize  # noqa: E402

NARRATIVE = ("Aria walks through the cafe at dusk, then picks up a book "
             "and places it across the desk.")

OUT = REPO / "tools/anime07/manifests"
CAT = REPO / "tools/anime07/library/catalogue.json"


def leaf_count(node) -> int:
    if isinstance(node, dict):
        return sum(leaf_count(v) for v in node.values())
    if isinstance(node, list):
        return sum(leaf_count(v) for v in node)
    return 1


def main() -> int:
    t0 = time.time()
    cat = load_catalogue(CAT)
    problems = cat.verify(CAT)
    if problems:
        print("LIBRARY_PROBLEMS", problems)
        return 2

    reused = set()
    shots = []

    walk = materialize(cat, "walk-establish", scene_id="cafe-dusk-walk",
                       slots={"motion": "walk-sands",
                              "environment": "cafe-dusk",
                              "costume": "casual"})
    walk.metadata["narrative"] = NARRATIVE
    shots.append(("shot_b_walk", walk))
    reused |= {"walk-sands@v1", "aria@v1", "cafe-dusk@v1", "casual@v1"}
    reused |= {f"knowledge:{k}" for k in ("K-CAM-001", "K-LIGHT-001")}

    book = materialize(cat, "interaction-book", scene_id="cafe-book-carry",
                       slots={"motion": "walk-sands",
                              "environment": "cafe",
                              "costume": "casual"})
    book.metadata.update({"narrative": NARRATIVE,
                          "sequence": "after dusk walk"})
    shots.append(("shot_b_book", book))
    reused |= {"book@v1", "cup@v1", "desk@v1"}
    reused |= {f"knowledge:{k}" for k in
               ("K-STEP-001", "K-PROP-001", "K-CAM-001")}

    OUT.mkdir(parents=True, exist_ok=True)
    leaves = 0
    for name, m in shots:
        save_manifest(m, OUT / f"{name}.json")
        leaves += leaf_count(json.loads(m.model_dump_json()))
        print("wrote", name, m.id, m.output.frames, "f")
    elapsed = time.time() - t0
    record = {
        "method": "library",
        "narrative": NARRATIVE,
        "prep_script_s": round(elapsed, 3),
        "assets_reused": sorted(reused),
        "n_assets_reused": len(reused),
        "manifest_leaf_fields": leaves,
        "files_authored": 1,
        "shots": [n for n, _ in shots],
    }
    (OUT / "ab_method_b.json").write_text(json.dumps(record, indent=2))
    print("METHOD_B_DONE", json.dumps(record))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
