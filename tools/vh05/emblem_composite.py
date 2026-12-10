"""VH-05 WP-7C: deterministic emblem compositing (experiment tool).

Pastes the canonical RGBA emblem at an EXPLICIT placement (fractional
center + scale) with alpha blending. No detection, no inference: placement
is a recorded human/software decision, which is precisely what makes the
operation auditable. Occluded views are skipped by the caller, never
composited.

Usage:
  python tools/vh05/emblem_composite.py --base <img> --emblem <canon.png>
      --at 0.610,0.834 --scale 1.0 --out <corrected.png> --record <t.json>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--emblem", required=True)
    ap.add_argument("--at", required=True, help="fractional center fx,fy")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--record", required=True)
    args = ap.parse_args()

    base = cv2.imread(args.base, cv2.IMREAD_COLOR)
    if base is None:
        raise SystemExit(f"cannot read {args.base}")
    emblem = cv2.imread(args.emblem, cv2.IMREAD_UNCHANGED)
    if emblem is None or emblem.shape[2] != 4:
        raise SystemExit(f"need RGBA canonical: {args.emblem}")
    ih, iw = base.shape[:2]
    eh, ew = emblem.shape[:2]
    tw, th = max(1, int(ew * args.scale)), max(1, int(eh * args.scale))
    ov = cv2.resize(emblem, (tw, th))
    fx, fy = (float(v) for v in args.at.split(","))
    cx, cy = int(fx * iw), int(fy * ih)
    x0, y0 = cx - tw // 2, cy - th // 2
    if x0 < 0 or y0 < 0 or x0 + tw > iw or y0 + th > ih:
        raise SystemExit(f"placement {(fx, fy)}@{args.scale} overflows {iw}x{ih}")
    alpha = (ov[:, :, 3:4].astype(float) / 255.0)
    region = base[y0:y0 + th, x0:x0 + tw].astype(float)
    base[y0:y0 + th, x0:x0 + tw] = (alpha * ov[:, :, :3].astype(float)
                                    + (1 - alpha) * region).astype(np.uint8)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), base)
    record = {
        "base": args.base, "emblem": args.emblem,
        "placement_fractional_center": [fx, fy],
        "placement_px_top_left": [x0, y0], "size_px": [tw, th],
        "scale": args.scale, "operation": "alpha_composite_feathered_edge",
        "output": str(out),
    }
    Path(args.record).write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
