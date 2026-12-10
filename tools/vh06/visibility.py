"""VH-06 WP-E: occlusion visibility decisions (deterministic, no models).

A placement is VISIBLE, PARTIAL, OCCLUDED, or OUT_OF_VIEW given an
occluder mask (foreground that must stay in front) and the view bounds.
Nothing is inferred: masks and placements are explicit inputs. An occluded
component must be skipped, never drawn over the foreground and never
reported as a missing-feature defect.
"""

from __future__ import annotations

import numpy as np


def decide_visibility(mask: np.ndarray | None, box: tuple[int, int, int, int],
                      image_shape: tuple[int, int]) -> dict:
    """mask: HxW uint8 foreground-occluder mask (255 = foreground covers).
    box: (x0, y0, x1, y1) placement in pixels. Returns a decision dict."""
    ih, iw = image_shape[:2]
    x0, y0, x1, y1 = box
    if x1 <= 0 or y1 <= 0 or x0 >= iw or y0 >= ih:
        return {"visibility": "OUT_OF_VIEW", "covered_fraction": 1.0,
                "action": "skip (outside view)"}
    cx0, cy0 = max(0, x0), max(0, y0)
    cx1, cy1 = min(iw, x1), min(ih, y1)
    area = max(0, (cx1 - cx0) * (cy1 - cy0))
    full = max(1, (x1 - x0) * (y1 - y0))
    if area <= 0:
        return {"visibility": "OUT_OF_VIEW", "covered_fraction": 1.0,
                "action": "skip (outside view)"}
    if mask is None:
        covered = 0.0
    else:
        region = mask[cy0:cy1, cx0:cx1]
        covered = float((region > 0).mean())
    visible_fraction = (area / full) * (1.0 - covered)
    if visible_fraction >= 0.95:
        return {"visibility": "VISIBLE", "covered_fraction": round(covered, 3),
                "action": "composite normally"}
    if visible_fraction <= 0.05:
        return {"visibility": "OCCLUDED", "covered_fraction": round(covered, 3),
                "action": "skip (do not draw, do not report defect)"}
    return {"visibility": "PARTIAL", "covered_fraction": round(covered, 3),
            "action": "composite visible part only (clip to unmasked region)"}
