"""Render the VS-04 pose contact sheet and a continuous walk strip."""

from __future__ import annotations

import json
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import render_svg, write_svg_text
from video_harness.vector_actor import ActorRig, evaluate_pose
import poses

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "examples" / "harness" / "vector-actor"
ASSETS = OUT / "assets"
POSES = OUT / "poses"


def main() -> int:
    POSES.mkdir(parents=True, exist_ok=True)
    rig = ActorRig.model_validate_json(
        (ASSETS / "rig.json").read_text(encoding="utf-8"))
    rig_svg = (ASSETS / "engineer-rig.svg").read_text(encoding="utf-8")
    keys = [
        ("idle", poses.idle(0.25)),
        ("walk-contact", poses.walk(0.2)),
        ("point", poses.point()),
        ("reach", poses.reach()),
        ("concerned", poses.concerned()),
        ("surprised", poses.surprised()),
        ("speaking", poses.speaking(0.2)),
    ]
    started = time.time()
    images = []
    for name, pose in keys:
        svg = evaluate_pose(rig_svg, rig, pose)
        svg_path = write_svg_text(POSES / f"{name}.svg", svg)
        png = render_svg(svg_path, POSES / f"{name}.png", size=(512, 512))
        images.append((png, name))
    wall = round(time.time() - started, 2)

    cell, label_h = 320, 30
    cols = 4
    rows = (len(images) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell + 24, rows * (cell + label_h) + 24),
                      (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 17)
    except OSError:
        font = ImageFont.load_default()
    for index, (path, name) in enumerate(images):
        image = Image.open(path).convert("RGBA")
        image.thumbnail((cell - 16, cell - 16), Image.LANCZOS)
        bg = Image.new("RGBA", (cell - 16, cell - 16), (236, 241, 246, 255))
        bg.paste(image, ((cell - 16 - image.width) // 2,
                         (cell - 16 - image.height) // 2), image)
        x = 12 + (index % cols) * cell
        y = 12 + (index // cols) * (cell + label_h)
        sheet.paste(bg.convert("RGB"), (x, y))
        draw.text((x + 4, y + cell - 8), name, fill=(225, 230, 238),
                  font=font)
    sheet.save(OUT / "pose-sheet.png")

    # Continuous walk strip, 12 frames.
    walk_images = []
    for index in range(12):
        t = index / 12.0
        svg = evaluate_pose(rig_svg, rig, poses.walk(t))
        path = write_svg_text(POSES / f"walk-{index:02d}.svg", svg)
        walk_images.append(render_svg(path, POSES / f"walk-{index:02d}.png",
                                      size=(256, 256)))
    strip = Image.new("RGB", (12 * 190 + 12, 220), (236, 241, 246))
    for index, path in enumerate(walk_images):
        image = Image.open(path).convert("RGBA")
        image.thumbnail((180, 180), Image.LANCZOS)
        strip.paste(image, (8 + index * 190, 12), image)
    strip.save(OUT / "walk-strip.png")
    report = {
        "rig": "assets/engineer-rig.svg",
        "rig_sha256": rig.source_sha256,
        "poses": [name for name, _ in keys],
        "pose_render_wall_s": wall,
        "pose_sheet": "pose-sheet.png",
        "walk_strip": "walk-strip.png",
        "note": "Articulated 2D cutout poses; mouth opening is approximate, "
                "not lip-sync.",
    }
    (OUT / "pose-report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
