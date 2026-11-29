"""ANIME-04 E03: stance detection + foot-slide metrics from an anim asset.

Pure Python (rig_math FK). No Blender needed. Outputs stance intervals with
plant points and pre-correction slide distances.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "anime03"))

import rig_math as M  # noqa: E402

PARENT = {"root": None, "hips": "root", "spine": "hips", "head": "spine",
          "upper_arm.L": "spine", "forearm.L": "upper_arm.L",
          "upper_arm.R": "spine", "forearm.R": "upper_arm.R",
          "thigh.L": "hips", "shin.L": "thigh.L",
          "thigh.R": "hips", "shin.R": "thigh.R"}
Y = [0.0, 1.0, 0.0]


def fk_frame(bones_q, rest, root_loc):
    """Return {bone: {'head': [...], 'q_world': [...], 'tail': [...]}}.

    Uses TRUE rest orientations (rest_rot from Blender matrix_local, twist
    included). Head->tail vectors alone cannot recover bone twist, which
    broke the first version (ankles at z=-0.85 in neutral).
    """
    out = {}
    order = ["root", "hips", "spine", "head", "upper_arm.L", "forearm.L",
             "upper_arm.R", "forearm.R", "thigh.L", "shin.L", "thigh.R",
             "shin.R"]
    for b in order:
        r = rest[b]
        q_rest_world = M.mat3_to_quat(r["rest_rot"])
        q_pose = bones_q.get(b, [1, 0, 0, 0])
        if PARENT[b] is None:
            # Root: rest head plus the animated location offset.
            head = [r["head"][i] + root_loc[i] for i in range(3)]
            q_world = M.qmult(q_rest_world, q_pose)
        else:
            p = out[PARENT[b]]
            q_rest_parent = M.mat3_to_quat(rest[PARENT[b]]["rest_rot"])
            off_world_rest = [r["head"][i] - rest[PARENT[b]]["head"][i]
                              for i in range(3)]
            off_parent = M.qapply(M.qconj(q_rest_parent), off_world_rest)
            head = [p["head"][i] + M.qapply(p["q_world"], off_parent)[i]
                    for i in range(3)]
            q_rest_local = M.qmult(M.qconj(q_rest_parent), q_rest_world)
            q_world = M.qmult(M.qmult(p["q_world"], q_rest_local), q_pose)
        length = sum((r["tail"][i] - r["head"][i]) ** 2 for i in range(3)) ** 0.5
        tail = [head[i] + M.qapply(q_world, [0.0, length, 0.0])[i]
                for i in range(3)]
        out[b] = {"head": head, "q_world": q_world, "tail": tail,
                  "q_rest_world": q_rest_world}
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", required=True)
    ap.add_argument("--rest", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    anim = json.loads(Path(args.anim).read_text())
    rest = json.loads(Path(args.rest).read_text())
    ankles = []
    for fr in anim["frames"]:
        pose = fk_frame(fr["bones"], rest, fr["root"])
        ankles.append({"L": pose["shin.L"]["tail"], "R": pose["shin.R"]["tail"]})
    n = len(ankles)
    ankle_paths = {"L": [[round(v, 4) for v in a["L"]] for a in ankles],
                  "R": [[round(v, 4) for v in a["R"]] for a in ankles]}
    # stance: ankle in lowest height quartile over the clip
    for side in ("L", "R"):
        hs = sorted(a[side][2] for a in ankles)
        thresh = hs[n // 4]
        is_stance = [a[side][2] <= thresh + 1e-9 for a in ankles]
        # raw intervals, then merge gaps <= 4 frames, drop fragments < 5
        raw, i = [], 0
        while i < n:
            if is_stance[i]:
                j = i
                while j + 1 < n and is_stance[j + 1]:
                    j += 1
                raw.append([i, j])
                i = j + 1
            else:
                i += 1
        merged = []
        for a, b in raw:
            if merged and a - merged[-1][1] <= 4:
                merged[-1][1] = b
            else:
                merged.append([a, b])
        intervals = [iv for iv in merged if iv[1] - iv[0] + 1 >= 5]
        # slide: path length of ankle xz during each interval
        slides = []
        for a, b in intervals:
            pts = [ankles[k][side] for k in range(a, b + 1)]
            slides.append(round(sum(
                sum((pts[k + 1][d] - pts[k][d]) ** 2 for d in (0, 1)) ** 0.5
                for k in range(len(pts) - 1)), 4))
        plants = []
        for a, b in intervals:
            xs = [ankles[k][side][0] for k in range(a, b + 1)]
            ys = [ankles[k][side][1] for k in range(a, b + 1)]
            plants.append([round(sum(xs) / len(xs), 4),
                           round(sum(ys) / len(ys), 4), 0.0])
        out = {"side": side, "intervals": intervals, "plants": plants,
               "slides_m": slides,
               "mean_slide_m": round(sum(slides) / len(slides), 4) if slides else 0.0,
               "ankle_path": ankle_paths[side]}
        Path(args.out + f".{side}.json").write_text(json.dumps(out, indent=2))
        print(f"{side}: intervals={intervals} mean_slide={out['mean_slide_m']}m")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
