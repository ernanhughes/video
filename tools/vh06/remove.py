"""VH-06 WP-F: classical masked removal (experiment tool, no models).

Inpaints a masked rectangle (Telea or NS) and records input/mask/method/
output plus an unrelated-region preservation check (pixels outside a
dilated mask must be byte-identical). Removal is explicit human-directed
repair, never silent erasure.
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
    ap.add_argument("--mask-bbox", required=True, help="x0,y0,x1,y1 to remove")
    ap.add_argument("--method", default="telea", choices=["telea", "ns"])
    ap.add_argument("--radius", type=float, default=4.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--record", required=True)
    args = ap.parse_args()

    image = cv2.imread(args.image, cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"cannot read {args.image}")
    ih, iw = image.shape[:2]
    x0, y0, x1, y1 = (int(v) for v in args.mask_bbox.split(","))
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(iw, x1), min(ih, y1)
    if x1 <= x0 or y1 <= y0:
        raise SystemExit(f"mask bbox outside image: {args.mask_bbox}")
    mask = np.zeros((ih, iw), dtype=np.uint8)
    mask[y0:y1, x0:x1] = 255
    flag = cv2.INPAINT_TELEA if args.method == "telea" else cv2.INPAINT_NS
    result = cv2.inpaint(image, mask, args.radius, flag)

    dilated = cv2.dilate(mask, np.ones((15, 15), dtype=np.uint8))
    preserved = bool(np.array_equal(image[dilated == 0], result[dilated == 0]))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out), result)
    record = {
        "input": args.image, "mask_bbox": [x0, y0, x1, y1],
        "method": f"opencv-inpaint-{args.method}",
        "radius": args.radius, "output": str(out),
        "unrelated_region_preserved": preserved,
    }
    Path(args.record).write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
