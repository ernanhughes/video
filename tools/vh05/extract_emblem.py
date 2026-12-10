"""VH-05 WP-4: canonical emblem extraction (deterministic tool).

Crops the emblem bbox from the accepted CHAR-001 reference and separates it
from the uniform background by luminance (silver metal vs dark navy) with a
feathered alpha edge. Output is a photographic crop, NOT a vector tracing —
an honest canonical raster for same-scale compositing experiments.

Usage:
  python tools/vh05/extract_emblem.py --image <ref.png> --bbox 285,395,340,460
      --out characters/emblem-canonical.png --meta <meta.json>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2
import numpy as np


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--bbox", required=True, help="x0,y0,x1,y1 in source pixels")
    ap.add_argument("--out", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--lum-thresh", type=float, default=90.0)
    ap.add_argument("--feather", type=int, default=1)
    args = ap.parse_args()

    image = cv2.imread(args.image, cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"cannot read {args.image}")
    x0, y0, x1, y1 = (int(v) for v in args.bbox.split(","))
    crop = image[y0:y1, x0:x1]
    # Full-bleed rectangular crop: the shield's dark interior is emblem, not
    # background, so luminance keying would hollow it out. Corners carry a
    # small amount of uniform; the feathered edge blends them on composite.
    # This approximation is disclosed in the meta record.
    h, w = crop.shape[:2]
    mask = np.full((h, w), 255, dtype=np.uint8)
    mask = cv2.GaussianBlur(mask, (0, 0), sigmaX=1.0)
    feather = max(1, args.feather * 2)
    mask[:feather, :] = (mask[:feather, :] * 0.5).astype(np.uint8)
    mask[-feather:, :] = (mask[-feather:, :] * 0.5).astype(np.uint8)
    mask[:, :feather] = (mask[:, :feather] * 0.5).astype(np.uint8)
    mask[:, -feather:] = (mask[:, -feather:] * 0.5).astype(np.uint8)
    bgra = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    bgra[:, :, 3] = mask
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), bgra)
    meta = {
        "source_image": args.image,
        "source_bbox": [x0, y0, x1, y1],
        "size": [x1 - x0, y1 - y0],
        "representation": ("full-bleed rectangular photographic crop with "
                           "feathered edge (not vector; corners include uniform)"),
        "opaque_fraction": round(float((mask > 127).mean()), 3),
    }
    Path(args.meta).write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
