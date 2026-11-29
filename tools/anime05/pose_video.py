"""ANIME-05 E03: project the FK skeleton to 2D pose video (conditioning export).

Inputs: aria_anim + rest_pose + camera.json (dumped by puppet when the
manifest requests passes:["mask"]). Output: black-background stick-figure
video aligned frame-for-frame with the beauty render. Consumer: deferred
pose-conditioned finishing (Fun-Control class); mask (same run) is the
C2 consumer now.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "anime03"))
sys.path.insert(0, str(REPO / "tools" / "anime04"))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import rig_math as M  # noqa: E402
from stance import fk_frame  # noqa: E402

STICKS = [("hips", "spine"), ("spine", "head"), ("head", "head"),
          ("upper_arm.L", "forearm.L"), ("upper_arm.R", "forearm.R"),
          ("thigh.L", "shin.L"), ("thigh.R", "shin.R")]
JOINT_OF = {"root": "hips", "hips": "hips", "spine": "spine", "head": "head",
            "upper_arm.L": "upper_arm.L", "forearm.L": "forearm.L",
            "upper_arm.R": "upper_arm.R", "forearm.R": "forearm.R",
            "thigh.L": "thigh.L", "shin.L": "shin.L",
            "thigh.R": "thigh.R", "shin.R": "shin.R"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", required=True)
    ap.add_argument("--rest", required=True)
    ap.add_argument("--camera", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--width", type=int, default=832)
    ap.add_argument("--height", type=int, default=480)
    args = ap.parse_args()

    anim = json.loads(Path(args.anim).read_text())
    rest = json.loads(Path(args.rest).read_text())
    cam = json.loads(Path(args.camera).read_text())

    f_mm = cam["lens_mm"]
    s_mm = cam["sensor_width_mm"]
    fx = f_mm / s_mm * cam["width"]
    fy = fx
    cx, cy = cam["width"] / 2.0, cam["height"] / 2.0
    # world -> camera: Blender camera looks along -Z with Y up.
    R = np.array(cam["rotation"])
    t = np.array(cam["location"])
    writer = cv2.VideoWriter(str(args.out),
                             cv2.VideoWriter_fourcc(*"mp4v"), 24,
                             (args.width, args.height))
    sx = args.width / cam["width"]
    sy = args.height / cam["height"]
    for fr in anim["frames"]:
        pose = fk_frame(fr["bones"], rest, fr["root"])
        pts = {}
        for b in JOINT_OF:
            p = np.array(pose[JOINT_OF[b]]["head"])
            pc = R.T @ (p - t)
            if pc[2] >= -0.01:
                pts[b] = None
                continue
            x = fx * pc[0] / -pc[2] + cx
            y = cy - fy * pc[1] / -pc[2]
            pts[b] = (x * sx, y * sy)
        img = np.zeros((args.height, args.width, 3), np.uint8)
        for a, b in STICKS:
            if a == b:
                if pts.get(a):
                    cv2.circle(img, tuple(map(int, pts[a])), 6, (0, 255, 0), -1)
                continue
            if pts.get(a) and pts.get(b):
                cv2.line(img, tuple(map(int, pts[a])), tuple(map(int, pts[b])),
                         (0, 255, 0), 5)
                for p in (pts[a], pts[b]):
                    cv2.circle(img, tuple(map(int, p)), 5, (0, 0, 255), -1)
        writer.write(img)
    writer.release()
    print(f"POSE_VIDEO_DONE frames={len(anim['frames'])} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
