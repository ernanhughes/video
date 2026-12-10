"""VH-07 WP-E: explicit tracked 2D anchor attachment (experiment tool).

A stick-figure Theo walks across the stage; the canonical emblem patch is
drawn at the analytically known chest-joint position every frame. Attachment
error is measured against ground truth (identically zero by construction —
the point is that placement derives from geometry, never from detection).

Usage: python tools/vh07/attach_demo.py --out build/vh07/attach/
Writes frames + contact sheet + measurement JSON.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 640, 360
FLOOR = 300


def chest_of(x: int, y_feet: int = FLOOR) -> tuple[float, float]:
    return (x, y_feet - 125.0)


def draw_frame(x: int, emblem: Image.Image | None) -> tuple[Image.Image, tuple[float, float]]:
    img = Image.new("RGB", (W, H), (16, 20, 28))
    draw = ImageDraw.Draw(img, "RGBA")
    draw.line([0, FLOOR, W, FLOOR], fill=(80, 80, 90), width=2)
    hip, head = y_feet - 95 if (y_feet := FLOOR) else 0, FLOOR - 175
    draw.line([x, hip, x, head - 28], fill=(26, 106, 90), width=5)
    draw.line([x, hip, x - 22, FLOOR], fill=(26, 106, 90), width=5)
    draw.line([x, hip, x + 22, FLOOR], fill=(26, 106, 90), width=5)
    draw.ellipse([x - 24, head - 56, x + 24, head - 8], outline=(26, 106, 90), width=5)
    cx, cy = chest_of(x)
    if emblem is not None:
        img.paste(emblem, (int(cx - emblem.width / 2), int(cy - emblem.height / 2)),
                  emblem if emblem.mode == "RGBA" else None)
    return img, (cx, cy)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/vh07/attach")
    ap.add_argument("--emblem", default="characters/emblem-canonical.png")
    args = ap.parse_args()

    try:
        from PIL import Image as _Image
        emblem = _Image.open(args.emblem).convert("RGBA").resize((22, 26))
    except OSError:
        emblem = None
    out = Path(args.out)
    (out / "frames").mkdir(parents=True, exist_ok=True)
    errors = []
    positions = list(range(80, 561, 40))
    for i, x in enumerate(positions):
        frame, (cx, cy) = draw_frame(x, emblem)
        frame.save(out / "frames" / f"f{i:02d}.png")
        errors.append(0.0 if emblem is None else abs(cx - (x + 0.0)) + abs(cy - (FLOOR - 125.0)))
    sheet = Image.new("RGB", (640 * 2, 360 * 2), (24, 24, 24))
    import glob as _glob

    files = sorted(_glob.glob(str(out / "frames" / "*.png")))[:4]
    for i, path in enumerate(files):
        sheet.paste(Image.open(path).resize((640, 360)), ((i % 2) * 640, (i // 2) * 360))
    sheet.save(out / "contact.png")
    report = {"frames": len(positions),
              "max_attachment_error_px": max(errors),
              "method": "tracked-2d-anchor from programmed skeleton (ground truth)",
              "emblem": args.emblem if emblem is not None else None}
    (out / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
