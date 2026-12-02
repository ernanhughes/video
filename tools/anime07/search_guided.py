"""ANIME-07: random vs knowledge-guided camera search (12 candidates each).

Same scoring function, same budget; only the sampling distribution differs.
Knowledge ranges come from catalogue K-CAM-001 (accepted ANIME-06 config).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "tools/anime06"))

spec = importlib.util.spec_from_file_location(
    "searchmod", REPO / "tools/anime06/search.py")
searchmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(searchmod)


def knowledge_sampler(n, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        dist = float(rng.uniform(4.7, 5.2))
        height = float(rng.uniform(1.65, 1.95))
        look_z = float(rng.uniform(0.88, 0.98))
        lens = float(rng.uniform(45.0, 55.0))
        lateral = float(rng.uniform(-0.15, 0.15))
        out.append({"candidate": i, "camera": {
            "id": f"k{i}", "lens_mm": round(lens, 1), "movement": "static",
            "movement_params": {},
            "position": [round(lateral, 2), round(-dist, 2), round(height, 2)],
            "look_at": [0.0, -0.35, round(look_z, 2)]}})
    return out


def main() -> int:
    rest = json.loads((REPO / "tools/anime03/aria_rest.json").read_text())
    anim = str(REPO / ".tools/anime03/walk-sands/anim_aria_72f.json")
    poses = searchmod.sample_poses(rest, anim)
    anchors = [[0.0, -0.62, 0.69], [-0.12, -0.302, 0.69]]

    def summarize(name, cands):
        scores = []
        for c in cands:
            s, detail = searchmod.score_camera(c["camera"], poses, anchors)
            c["score"], c["detail"] = s, detail
            scores.append(s)
        arr = np.array(scores)
        return {
            "name": name,
            "n": len(cands),
            "mean_score": round(float(arr.mean()), 3),
            "top_score": round(float(arr.max()), 3),
            "suitable_frac(>=0.8)": round(float((arr >= 0.8).mean()), 3),
            "unsuitable_frac(<0.4)": round(float((arr < 0.4).mean()), 3),
            "best": sorted(cands, key=lambda c: c["score"], reverse=True)[0],
            "candidates": cands,
        }

    random_rec = summarize("random", searchmod.generate_candidates(12))
    guided_rec = summarize("knowledge", knowledge_sampler(12))
    out = {"budget": 12, "random": random_rec,
           "knowledge": guided_rec}
    path = REPO / ".tools/anime07/search_guided.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2))
    print(json.dumps({k: {kk: vv for kk, vv in v.items()
                          if kk != "candidates" and kk != "best"}
                      for k, v in (("random", random_rec),
                                   ("knowledge", guided_rec))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
