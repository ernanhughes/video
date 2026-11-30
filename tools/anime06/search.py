"""ANIME-06 candidate search: structured camera variations, cheap scoring.

Configs are generated + scored geometrically (FK skeleton projected through
the candidate camera) with NO rendering. Only the winning config is rendered,
as an inexpensive preview. Budgets 12/50/200 compare search throughput and
score quality, not just candidate count.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "tools" / "anime03"))
sys.path.insert(0, str(REPO / "tools" / "anime04"))

import rig_math as M  # noqa: E402
from stance import fk_frame  # noqa: E402

W, H = 1280, 720
SENSOR = 36.0


def camera_basis(pos, target):
    pos, target = np.array(pos, float), np.array(target, float)
    fwd = target - pos
    fwd /= np.linalg.norm(fwd)
    world_up = np.array([0.0, 0.0, 1.0])
    right = np.cross(fwd, world_up)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    return pos, fwd, right, up


def project(pt, basis, lens):
    pos, fwd, right, up = basis
    rel = np.array(pt) - pos
    x, y, z = rel @ right, rel @ up, rel @ fwd
    if z <= 0.05:
        return None
    f = lens / SENSOR * W
    return (W / 2 + f * x / z, H / 2 - f * y / z)


def sample_poses(rest, anim_path, n=6):
    anim = json.loads(Path(anim_path).read_text())
    idx = np.linspace(0, len(anim["frames"]) - 1, n).astype(int)
    out = []
    for i in idx:
        fr = anim["frames"][int(i)]
        pose = fk_frame(fr["bones"], rest, fr["root"])
        pts = [pose[b]["head"] for b in pose] + [pose["head"]["tail"]]
        out.append(pts)
    return out


def score_camera(cam, poses, anchor_pts):
    basis = camera_basis(cam["position"], cam["look_at"])
    lens = cam["lens_mm"]
    margins, covs, misses = [], [], 0
    for pts in poses:
        uv = [project(p, basis, lens) for p in pts]
        valid = [p for p in uv if p is not None]
        if len(valid) < len(uv) * 0.9:
            misses += 1
            continue
        xs = [p[0] for p in valid]
        ys = [p[1] for p in valid]
        cov = (max(xs) - min(xs)) * (max(ys) - min(ys)) / (W * H)
        margin = min(min(xs) / W, min(ys) / H,
                     (W - max(xs)) / W, (H - max(ys)) / H)
        covs.append(cov)
        margins.append(margin)
    anchors_ok = 0
    for p in anchor_pts:
        uv = project(p, basis, lens)
        if uv and 0 <= uv[0] < W and 0 <= uv[1] < H:
            anchors_ok += 1
    if not covs:
        return 0.0, {"reason": "character out of frame"}
    mean_cov = float(np.mean(covs))
    min_margin = float(np.percentile(margins, 10))
    score = (min(1.0, min_margin / 0.06) * 0.5
             + (1.0 if 0.03 <= mean_cov <= 0.16 else 0.0) * 0.3
             + (anchors_ok / max(len(anchor_pts), 1)) * 0.2)
    return round(float(score), 4), {"margin": round(min_margin, 4),
                                    "coverage": round(mean_cov, 4),
                                    "misses": misses,
                                    "anchors_ok": anchors_ok}


def generate_candidates(n, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        dist = float(rng.uniform(3.6, 5.8))
        height = float(rng.uniform(1.35, 2.05))
        look_z = float(rng.uniform(0.78, 1.02))
        lens = float(rng.uniform(35.0, 65.0))
        lateral = float(rng.uniform(-0.45, 0.45))
        out.append({
            "candidate": i,
            "camera": {"id": f"cand{i}", "lens_mm": round(lens, 1),
                       "movement": "static", "movement_params": {},
                       "position": [round(lateral, 2), round(-dist, 2),
                                    round(height, 2)],
                       "look_at": [0.0, -0.35, round(look_z, 2)]}})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, required=True)
    ap.add_argument("--anim", default=str(REPO / ".tools/anime03/walk-sands/anim_aria_72f.json"))
    ap.add_argument("--rest", default=str(REPO / "tools/anime03/aria_rest.json"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--render-top", type=int, default=0)
    args = ap.parse_args()

    rest = json.loads(Path(args.rest).read_text())
    poses = sample_poses(rest, args.anim)
    # Beat anchors: desk top center + cup start (world, cafe@v1).
    anchors = [[0.0, -0.62, 0.69], [-0.12, -0.302, 0.69]]
    t0 = time.time()
    cands = generate_candidates(args.budget)
    gen_s = time.time() - t0
    t1 = time.time()
    best = None
    for c in cands:
        s, detail = score_camera(c["camera"], poses, anchors)
        c["score"], c["detail"] = s, detail
        if best is None or s > best["score"]:
            best = c
    score_s = time.time() - t1
    ranked = sorted(cands, key=lambda c: c["score"], reverse=True)
    report = {
        "budget": args.budget,
        "generated_s": round(gen_s, 4),
        "scored_s": round(score_s, 4),
        "candidates_per_s": round(args.budget / max(gen_s + score_s, 1e-6), 1),
        "top_score": ranked[0]["score"],
        "top10_scores": [c["score"] for c in ranked[:10]],
        "score_histogram": _histogram([c["score"] for c in cands]),
        "best": ranked[0],
        "created": datetime.now(timezone.utc).isoformat(),
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2))
    print(f"SEARCH_DONE budget={args.budget} top={ranked[0]['score']} "
          f"({gen_s+score_s:.3f}s, {report['candidates_per_s']}/s)")
    return 0


def _histogram(scores):
    bins = [0] * 5
    for s in scores:
        s = max(0.0, min(1.0, float(s)))
        bins[min(4, int(s * 5))] += 1
    return {"0.0-0.2": bins[0], "0.2-0.4": bins[1], "0.4-0.6": bins[2],
            "0.6-0.8": bins[3], "0.8-1.0": bins[4]}


if __name__ == "__main__":
    raise SystemExit(main())
