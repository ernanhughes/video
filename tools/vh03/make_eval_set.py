"""VH-03 WP-G: deterministic synthetic evaluation images.

Circles/squares on white: counting ground truth is exact by construction.
Run once; outputs are committed fixtures with recorded digests.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "benchmarks" / "eval" / "v0.1" / "inputs"


def circle(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 28) -> None:
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(20, 20, 20))


def square(draw: ImageDraw.ImageDraw, x: int, y: int, s: int = 52) -> None:
    draw.rectangle([x, y, x + s, y + s], fill=(20, 20, 20))


def make(name: str, paint) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (256, 256), (255, 255, 255))
    paint(ImageDraw.Draw(image))
    path = OUT / f"{name}.png"
    image.save(path)
    return path


def main() -> int:
    made = [
        make("synth-blank", lambda d: None),
        make("synth-1-circle", lambda d: circle(d, 128, 128)),
        make("synth-2-circles", lambda d: (circle(d, 80, 128), circle(d, 176, 128))),
        make("synth-3-circles", lambda d: (
            circle(d, 64, 128), circle(d, 128, 128), circle(d, 192, 128))),
        make("synth-mixed", lambda d: (
            circle(d, 70, 128), square(d, 150, 100), circle(d, 200, 180, 20))),
    ]
    for path in made:
        print("wrote", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
