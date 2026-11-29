"""ANIME-03 E02/E03: retarget a pose_track window onto Aria's skeleton.

Reads model-independent pose_track.json + pinned Aria rest pose, writes a
character-specific animation asset (bone quaternions + root motion per frame)
plus quality metrics. No Blender needed here; puppet.py consumes the asset.

Usage:
  python tools/anime03/retarget.py --track .tools/anime03/walk-sands/pose_track.json \
      --rest tools/anime03/aria_rest.json --start 0 --count 48 \
      --out .tools/anime03/walk-sands/anim_aria_48f.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "anime03"))

import rig_math as M  # noqa: E402

VIS_GATE = 0.4
SMOOTH_ALPHA = 0.35

BONE_PAIRS = {
    "thigh.L": ("left_hip", "left_knee"),
    "shin.L": ("left_knee", "left_ankle"),
    "thigh.R": ("right_hip", "right_knee"),
    "shin.R": ("right_knee", "right_ankle"),
    "upper_arm.L": ("left_shoulder", "left_elbow"),
    "forearm.L": ("left_elbow", "left_wrist"),
    "upper_arm.R": ("right_shoulder", "right_elbow"),
    "forearm.R": ("right_elbow", "right_wrist"),
}


def v3(j):
    return [j[0], j[1], j[2]]


def mid(a, b):
    return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", required=True)
    ap.add_argument("--rest", required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--count", type=int, default=48)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    track = json.loads(Path(args.track).read_text(encoding="utf-8"))
    rest = json.loads(Path(args.rest).read_text(encoding="utf-8"))
    frames = [f for f in track["frames"] if f["present"]]
    window = frames[args.start:args.start + args.count]
    if len(window) < args.count:
        print(f"WINDOW_SHORT: have {len(window)}, need {args.count}")
        return 2

    # --- raw directions per bone (subject space: x right, y DOWN, z depth) ---
    raw: dict[str, list] = {b: [] for b in list(BONE_PAIRS) + ["spine", "head"]}
    ok_mask: dict[str, list] = {b: [] for b in raw}
    for f in window:
        j = f["joints"]
        for bone, (ja, jb) in BONE_PAIRS.items():
            va, vb = j[ja], j[jb]
            ok = va[3] >= VIS_GATE and vb[3] >= VIS_GATE
            ok_mask[bone].append(ok)
            try:
                raw[bone].append(M.vnormalize(M.vsub(v3(vb), v3(va))))
            except ValueError:
                raw[bone].append([0.0, 0.0, 0.0])
                ok_mask[bone][-1] = False
        hm = mid(v3(j["left_hip"]), v3(j["right_hip"]))
        sm = mid(v3(j["left_shoulder"]), v3(j["right_shoulder"]))
        ok_sp = all(j[k][3] >= VIS_GATE for k in
                    ("left_hip", "right_hip", "left_shoulder", "right_shoulder"))
        ok_mask["spine"].append(ok_sp)
        try:
            raw["spine"].append(M.vnormalize(M.vsub(sm, hm)))
        except ValueError:
            raw["spine"].append([0.0, -1.0, 0.0])
            ok_mask["spine"][-1] = False
        # Head: inherit torso direction. A nose-based pitch was tried and
        # rejected: in back/three-quarter views the nose offset is dominated
        # by facial depth (nose sits behind the shoulder plane), which maps
        # to a phantom ~30 deg forward pitch. Monocular head pitch is not
        # reliably observable here, so the head follows the spine.
        ok_mask["head"].append(ok_sp)
        raw["head"].append(list(raw["spine"][-1]))

    # --- hold-last-good for gated frames, then EMA smooth ---
    smooth: dict[str, list] = {}
    holds: dict[str, int] = {}
    for bone, vecs in raw.items():
        filled, last, n_hold = [], None, 0
        for v, ok in zip(vecs, ok_mask[bone]):
            if ok and M.vnorm(v) > 1e-9:
                last = M.vnormalize(v)
            if last is None:
                last = [0.0, -1.0, 0.0]
            else:
                if not ok:
                    n_hold += 1
            filled.append(list(last))
        holds[bone] = n_hold
        smooth[bone] = M.ema_smooth(filled, SMOOTH_ALPHA)

    # Subject space (x right, y DOWN, z depth) -> Aria armature space
    # (x right, y forward/back, z up): flip y into z, z into y.
    def to_aria(d):
        return M.vnormalize([d[0], d[2], -d[1]])

    anim_frames = []
    for i in range(len(window)):
        bones = {}
        for bone in list(BONE_PAIRS) + ["spine", "head"]:
            d = to_aria(smooth[bone][i])
            r = rest[bone]
            bones[bone] = M.bone_quat(r["head"], r["tail"], d)
        anim_frames.append({"bones": bones})
    # Root: image-space hips-x trajectory, shape-preserving, +/-0.55 m span.
    hx = []
    for f in window:
        im = f.get("image")
        if im and "left_hip" in im and "right_hip" in im:
            hx.append((im["left_hip"][0] + im["right_hip"][0]) / 2)
        else:
            hx.append(hx[-1] if hx else 0.5)
    x0, x1 = hx[0], hx[-1]
    span = 1.1 if x1 <= x0 else -1.1  # preserve travel direction; subject moves image-left
    denom = (x1 - x0) if abs(x1 - x0) > 1e-9 else 1.0
    for i, fr in enumerate(anim_frames):
        u = (hx[i] - x0) / denom
        fr["root"] = [round(span * (u - 0.5), 5), 0.0, 0.0]

    # --- metrics ---
    per_bone_jerk = {}
    for bone in smooth:
        angs = [M.angle_between(smooth[bone][i], smooth[bone][i + 1])
                for i in range(len(smooth[bone]) - 1)]
        per_bone_jerk[bone] = {"mean_deg_per_frame": round(sum(angs) / len(angs), 3),
                               "max_deg": round(max(angs), 3)}
    # Knee ROM from smoothed thigh/shin (flexion positive = shin drops back).
    knee = {}
    for side in ("L", "R"):
        flex = []
        for i in range(len(window)):
            th = smooth[f"thigh.{side}"][i]
            sh = smooth[f"shin.{side}"][i]
            # Flexion: 180 - included angle (0 = straight leg, higher = bent).
            incl = M.angle_between([-th[0], -th[1], -th[2]], sh)
            flex.append(180.0 - incl)
        knee[side] = {"max_flex_deg": round(max(flex), 1),
                      "min_flex_deg": round(min(flex), 1)}
    spread = [smooth["thigh.L"][i][0] - smooth["thigh.R"][i][0]
              for i in range(len(window))]
    crossings = sum(1 for i in range(len(spread) - 1)
                    if spread[i] == 0 or spread[i] * spread[i + 1] < 0)
    metrics = {
        "window": [args.start, args.count],
        "holds": holds,
        "smooth_alpha": SMOOTH_ALPHA,
        "vis_gate": VIS_GATE,
        "per_bone_smoothness": per_bone_jerk,
        "knee_rom": knee,
        "gait_zero_crossings": crossings,
        "root_span_m": 1.1,
        "root_direction": "stage-left" if span < 0 else "stage-right",
    }

    anim = {
        "id": f"{track['id']}-aria-{args.count}f",
        "schema": "aria_anim/0.1",
        "track": {"file": Path(args.track).name,
                  "window": [args.start, args.count]},
        "fps": track["source"]["fps"],
        "frames": anim_frames,
        "metrics": metrics,
        "provenance": {
            "source": "retarget of external pose_track (see track file)",
            "license": "derived measurement; subject video CC BY 3.0, attributed",
            "authors": "video ANIME-03 (retarget pipeline)",
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(anim), encoding="utf-8")
    (out.parent / (out.stem + "_metrics.json")).write_text(
        json.dumps(metrics, indent=2), encoding="utf-8")
    print(f"RETARGET_DONE frames={len(anim_frames)} holds={holds}")
    print(f"  knee_rom={knee} crossings={crossings}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
