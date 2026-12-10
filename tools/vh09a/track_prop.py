"""Track a coloured prop sprite across shot midpoints in a rendered film.

Evidence tool only: extracts one frame per shot from the manifest, finds
pixels matching the prop colour, and reports the visible centroid. Zero
matches mean the prop was not visible, which must not be reported as a
successful visible attachment.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]


def _parse_color(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _frame(video: Path, t: float, dest: Path) -> None:
    completed = subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(video),
         "-frames:v", "1", str(dest)],
        capture_output=True, text=True, check=False)
    if completed.returncode != 0 or not dest.is_file():
        raise SystemExit(f"frame extraction failed at {t}: {completed.stderr[-300:]}")


def _centroid(path: Path, color: tuple[int, int, int],
              tolerance: int = 45) -> dict:
    image = Image.open(path).convert("RGB")
    width, height = image.size
    pixels = image.load()
    count = 0
    sx = sy = 0.0
    min_x = width
    max_x = 0
    cr, cg, cb = color
    for y in range(0, height, 2):
        for x in range(0, width, 2):
            r, g, b = pixels[x, y]
            if (abs(r - cr) <= tolerance and abs(g - cg) <= tolerance
                    and abs(b - cb) <= tolerance):
                count += 1
                sx += x
                sy += y
                min_x = min(min_x, x)
                max_x = max(max_x, x)
    if count == 0:
        return {"visible": False, "pixels": 0, "x": None, "y": None,
                "width_px": 0}
    return {"visible": True, "pixels": count,
            "x": round(sx / count, 1), "y": round(sy / count, 1),
            "width_px": max_x - min_x, "frame_width": width}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--color", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    video = Path(args.video).resolve()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    color = _parse_color(args.color)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for shot in manifest["shots"]:
            t = shot["start_s"] + shot["duration_s"] * 0.5
            frame = Path(tmp) / f"{shot['id']}.png"
            _frame(video, t, frame)
            measurement = _centroid(frame, color)
            rows.append({"shot_id": shot["id"], "time_s": round(t, 3),
                         "duration_s": shot["duration_s"],
                         "kind": shot["kind"], **measurement})
    Path(args.out).write_text(json.dumps({"video": str(video), "color": args.color,
                                          "shots": rows}, indent=2) + "\n",
                              encoding="utf-8")
    for row in rows:
        print(f"{row['shot_id']}: t={row['time_s']:.2f}s "
              f"visible={row['visible']} x={row['x']} pixels={row['pixels']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
