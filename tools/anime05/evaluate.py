"""ANIME-05 E07 deterministic metrics (proxies, not aesthetic judgments).

identity_proxy: HSV-histogram distance to the B1 reference (same shot).
flicker: mean absolute inter-frame difference (temporal stability proxy).
sharpness: Laplacian variance (detail proxy). drift: HSV mean std over time.
Beat checklists and aesthetic scores are recorded separately by inspection.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import cv2
import imageio.v3 as iio
import numpy as np


def frame_count(path: Path) -> int:
    import subprocess
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True)
    try:
        return int(out.stdout.strip().split()[0])
    except (ValueError, IndexError):
        return 0


def sample_frames(path: Path, n: int = 8):
    if path.is_dir():
        files = sorted(path.glob("frame_*.png"))
        if not files:
            return []
        idx = [round(i * (len(files) - 1) / max(n - 1, 1)) for i in range(n)]
        return [cv2.resize(cv2.imread(str(files[i])), (416, 240))
                for i in idx]
    total = frame_count(path)
    if not total:
        return []
    idx = [round(i * (total - 1) / max(n - 1, 1)) for i in range(n)]
    out = []
    for i in idx:
        fr = iio.imread(str(path), index=i)
        out.append(cv2.resize(fr, (416, 240)))
    return out


def hist(fr):
    hsv = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256])
    return cv2.normalize(h, h).flatten()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    cand = sample_frames(Path(args.candidate))
    ref = sample_frames(Path(args.reference))
    n = min(len(cand), len(ref))
    if n == 0:
        Path(args.out).write_text(json.dumps({"frames_compared": 0,
            "error": "no frames sampled"}))
        print("EVAL_DONE empty")
        return 0
    cand, ref = cand[:n], ref[:n]
    id_d = [cv2.compareHist(hist(c), hist(r), cv2.HISTCMP_BHATTACHARYYA)
            for c, r in zip(cand, ref)]
    fl = [float(np.mean(cv2.absdiff(cv2.cvtColor(cand[i], cv2.COLOR_BGR2GRAY),
                                    cv2.cvtColor(cand[i + 1], cv2.COLOR_BGR2GRAY)))) / 255.0
          for i in range(n - 1)]
    sh = [float(cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY),
                              cv2.CV_64F).var()) for f in cand]
    hsvs = np.array([np.mean(cv2.cvtColor(f, cv2.COLOR_BGR2HSV).reshape(-1, 3),
                             axis=0) for f in cand])
    rec = {"frames_compared": n,
           "identity_proxy_bhattacharyya": round(float(np.mean(id_d)), 4) if id_d else None,
           "flicker_mean_absdiff": round(float(np.mean(fl)), 5) if fl else 0.0,
           "sharpness_laplacian_var": round(float(np.mean(sh)), 1),
           "color_drift_hsv_std": [round(float(v), 2) for v in hsvs.std(axis=0)]}
    Path(args.out).write_text(json.dumps(rec, indent=2))
    print("EVAL_DONE " + json.dumps(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
