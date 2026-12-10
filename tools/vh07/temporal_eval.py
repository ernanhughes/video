"""VH-07 WP-G: temporal continuity measurements (deterministic).

Frame-to-frame mean-abs-diff on rendered MP4s: cuts spike, continuous
motion stays low. Reports per-boundary verdicts against the KNOWN shot
plan (cuts expected at shot edges), not against a learned threshold.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np


def _frames(video: Path, fps: int, outdir: Path) -> list[Path]:
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(video),
         "-vf", f"fps={fps}", str(outdir / "t_%04d.png")],
        check=True, capture_output=True)
    return sorted(outdir.glob("t_*.png"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--fps", type=int, default=6)
    ap.add_argument("--shots", required=True,
                    help="JSON list of [shot_id, start_s, end_s]")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    video = Path(args.video)
    frames = _frames(video, args.fps, Path(args.out).parent / "tmp_frames")
    diffs = []
    prev = None
    for frame in frames:
        gray = cv2.imread(str(frame), cv2.IMREAD_GRAYSCALE)
        if prev is not None:
            diffs.append(float(np.abs(gray.astype(int) - prev.astype(int)).mean()))
        prev = gray
    shots = json.loads(args.shots)
    boundaries = []
    for i, (sid, start, end) in enumerate(shots):
        idx = lambda t: min(int(t * args.fps), len(diffs))  # noqa: E731
        interior = diffs[idx(start):max(idx(start) + 1, idx(end))]
        boundaries.append({"shot": sid,
                           "mean_interior_diff": round(sum(interior) / max(1, len(interior)), 3),
                           "max_interior_diff": round(max(interior or [0.0]), 3)})
    between = []
    for (sid_a, _, end_a), (sid_b, start_b, _) in zip(shots, shots[1:]):
        # The cut lands ON frame int(end*fps); the transition diff is the
        # step into it, i.e. index int(end*fps) - 1 (clamped).
        j = max(0, min(int(end_a * args.fps) - 1, len(diffs) - 1))
        between.append({"boundary": f"{sid_a}->{sid_b}",
                        "diff": round(diffs[j], 3), "expected": "cut-spike"})
    report = {"video": str(video), "fps": args.fps, "frames": len(frames),
              "shots": boundaries, "cut_boundaries": between}
    out = Path(args.out)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
