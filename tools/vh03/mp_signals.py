"""VH-04 WP-E: deterministic face-geometry signals (experiment tool, CPU-only).

Uses OpenCV's bundled Haar cascades — no downloads, no GPU, no learned
identity. Signals only: face count + boxes. Weak but honest; a missed
detection is recorded as a miss, never interpolated.

Usage:
  .\\venv\\Scripts\\python.exe tools/vh03/mp_signals.py --images <a.png> [<b.png> ...] --out <signals.json>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2


def _iou(a: dict, b: dict) -> float:
    ax, ay, aw, ah = a["x"], a["y"], a["w"], a["h"]
    bx, by, bw, bh = b["x"], b["y"], b["w"], b["h"]
    ix, iy = max(ax, bx), max(ay, by)
    iw, ih = min(ax + aw, bx + bw) - ix, min(ay + ah, by + bh) - iy
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    return inter / (aw * ah + bw * bh - inter)


def _nms(boxes: list, threshold: float = 0.3) -> list:
    """Deterministic non-maximum suppression, largest box first."""
    ordered = sorted(boxes, key=lambda b: (b["w"] * b["h"], b["x"], b["y"]),
                     reverse=True)
    kept = []
    for box in ordered:
        if all(_iou(box, other) <= threshold for other in kept):
            kept.append(box)
    return kept


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-neighbors", type=int, default=5)
    args = ap.parse_args()

    frontal = cv2.CascadeClassifier(
        str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"))
    profile = cv2.CascadeClassifier(
        str(Path(cv2.data.haarcascades) / "haarcascade_profileface.xml"))
    if frontal.empty() or profile.empty():
        raise SystemExit("bundled Haar cascades unavailable")
    results: dict = {"detector": "opencv-haar(frontalface_default,profileface)",
                     "images": []}
    for image_path in args.images:
        image = cv2.imread(image_path, cv2.IMREAD_COLOR)
        if image is None:
            results["images"].append({"image": image_path, "error": "undecodable"})
            continue
        height, width = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        boxes = []
        for cascade in (frontal, profile):
            for (x, y, w, h) in cascade.detectMultiScale(
                    gray, scaleFactor=1.1, minNeighbors=args.min_neighbors,
                    minSize=(60, 60)):
                boxes.append({"x": round(x / width, 3), "y": round(y / height, 3),
                              "w": round(w / width, 3), "h": round(h / height, 3),
                              "profile": cascade is profile})
        raw = list(boxes)
        boxes = _nms(boxes)
        results["images"].append({"image": image_path, "face_count": len(boxes),
                                  "faces": boxes, "raw_detections": len(raw),
                                  "pose_landmarks": None,
                                  "pose_note": "no local pose estimator (MediaPipe tasks need downloads)"})
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
