"""VH-05 WP-5/WP-10: deterministic emblem measurement (experiment tool).

Template-matches the canonical emblem (grayscale NCC, scale pyramid
0.7-1.3) against target images. Reports match score, location, scale,
mean-color distance, and placement vs the reference-relative position.
A score below threshold means NOT-FOUND (occluded/absent/unrecognizable) —
never an automatic inconsistency verdict; visibility is separate.

Usage:
  python tools/vh05/emblem_measure.py --canonical characters/emblem-canonical.png
      --ref-pos 0.610,0.834 --images <a.png> [<b.png> ...] --out <report.json>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--canonical", required=True)
    ap.add_argument("--ref-pos", default="0.610,0.834",
                    help="reference-relative emblem center (fx,fy)")
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--scales", default="0.7,0.8,0.9,1.0,1.1,1.2,1.3")
    ap.add_argument("--found-threshold", type=float, default=0.4)
    args = ap.parse_args()

    canon = cv2.imread(args.canonical, cv2.IMREAD_UNCHANGED)
    if canon is None:
        raise SystemExit(f"cannot read {args.canonical}")
    canon_gray = cv2.cvtColor(canon[:, :, :3], cv2.COLOR_BGR2GRAY)
    ch, cw = canon_gray.shape[:2]
    ref_fx, ref_fy = (float(v) for v in args.ref_pos.split(","))
    scales = [float(v) for v in args.scales.split(",")]

    report: dict = {"canonical": args.canonical,
                     "reference_relative_center": [ref_fx, ref_fy],
                     "found_threshold": args.found_threshold,
                     "images": {}}
    for image_path in args.images:
        image = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if image is None:
            report["images"][image_path] = {"error": "undecodable"}
            continue
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        ih, iw = gray.shape[:2]
        best = {"score": -1.0}
        for scale in scales:
            tw, th = max(8, int(cw * scale)), max(8, int(ch * scale))
            if tw >= iw or th >= ih:
                continue
            template = cv2.resize(canon_gray, (tw, th))
            response = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
            _, score, _, loc = cv2.minMaxLoc(response)
            if score > best["score"]:
                best = {"score": round(float(score), 4), "scale": scale,
                         "top_left": [int(loc[0]), int(loc[1])],
                         "size": [tw, th]}
        cx = (best["top_left"][0] + best["size"][0] / 2) / iw
        cy = (best["top_left"][1] + best["size"][1] / 2) / ih
        placement = round(((cx - ref_fx) ** 2 + (cy - ref_fy) ** 2) ** 0.5, 4)
        x0, y0 = best["top_left"]
        region = image[y0:y0 + best["size"][1], x0:x0 + best["size"][0]]
        canon_bgr = cv2.resize(canon[:, :, :3], (best["size"][0], best["size"][1]))
        color_dist = round(float(np.abs(region.astype(int)
                                        - canon_bgr.astype(int)).mean()), 2)
        report["images"][image_path] = {
            **best, "center_relative": [round(cx, 4), round(cy, 4)],
            "placement_error": placement,
            "mean_abs_color_dist": color_dist,
            "visibility": ("FOUND" if best["score"] >= args.found_threshold
                           else "NOT-FOUND"),
        }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
