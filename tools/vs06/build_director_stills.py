"""Render model-directed proposal stills against the deterministic stills.

This is a bounded comparison of the retained model proposal, not a full
model-directed film. It uses the same actors, environment, terminal states and
camera regions as the deterministic production.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import build_film as bf
from video_harness.performance_recipes import apply_recipe
from video_harness.vector_motion import idle_pose

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1"
REPORTS = PROD / "reports"
DIRECTOR = PROD / "director"


def font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main() -> int:
    proposal = json.loads((DIRECTOR / "proposal-raw.json").read_text(
        encoding="utf-8"))
    performance = proposal["performance_by_beat"]
    maya_rig, maya_svg, maya_scale, maya_y = bf.load_actor("maya")
    theo_rig, theo_svg, theo_scale, theo_y = bf.load_actor("theo")
    env = Image.open(bf.ASSETS / "environment-lab.png").convert("RGB")
    terminals = {
        name: Image.open(bf.ASSETS / "terminal" / f"terminal-{name}.png").convert("RGBA")
        for name in ("idle", "self-updating", "pattern-b")
    }
    cases = [
        ("s1", "beat-1", 1.0, "self-updating", 1.0, (640, 360),
         [("maya", bf.MAYA_START_X, 0.0)]),
        ("s3", "beat-3", 3.4, "self-updating", 1.06, (660, 360),
         [("maya", bf.MAYA_START_X, 0.0),
          ("theo", 396.5, 0.0)]),
        ("s6", "beat-6", 2.8, "pattern-b", 1.18, (760, 350),
         [("maya", bf.MAYA_START_X - 34, 0.0),
          ("theo", 396.5 - 34, 0.0)]),
        ("s7", "beat-7", 2.4, "pattern-b", 1.20, (760, 350),
         [("maya", bf.MAYA_START_X - 34, 0.0),
          ("theo", 396.5 - 34, 0.0)]),
    ]
    global_times = {"s1": 1.0, "s3": 10.4, "s6": 24.8, "s7": 28.4}
    baseline_stills = {}
    for shot in global_times:
        path = REPORTS / f"baseline-{shot}-same-time.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(global_times[shot]),
                        "-i", str(PROD / "film.mp4"), "-frames:v", "1",
                        str(path), "-loglevel", "error"], check=True)
        baseline_stills[shot] = path
    renders = []
    for shot, beat, t, terminal_state, zoom, center, actors in cases:
        recipe = performance.get(beat, "concern")
        images = []
        for name, x, root_y in actors:
            if name == "maya":
                rig, svg, scale, paste_y = maya_rig, maya_svg, maya_scale, maya_y
                gaze = (2.2, 1.0) if shot != "s3" else (-2.2, 0.5)
            else:
                rig, svg, scale, paste_y = theo_rig, theo_svg, theo_scale, theo_y
                gaze = (2.2, 1.0) if shot != "s3" else (2.2, 1.0)
            base = idle_pose(t, gaze=gaze)
            base.root[1] = root_y
            pose = apply_recipe(base, recipe, weight=1.0, gaze=gaze)
            path = REPORTS / f"model-{shot}-{name}.png"
            images.append((bf.render_actor(rig, svg, pose, scale, path), x,
                           paste_y))
        frame = bf.compose(env, terminals, terminal_state, images,
                           zoom=zoom, center=center)
        path = REPORTS / f"model-{shot}.png"
        frame.save(path)
        renders.append((shot, path))
    sheet = Image.new("RGB", (4 * 320, 2 * 208 + 46), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 10), "Model-directed proposal (bottom) vs deterministic "
              "production (top)", fill=(232, 238, 244), font=font(18))
    for index, (shot, model_path) in enumerate(renders):
        baseline_path = baseline_stills[shot]
        x = index * 320 + 8
        for row, path in enumerate((baseline_path, model_path)):
            image = Image.open(path).convert("RGB").resize((304, 171),
                                                           Image.LANCZOS)
            y = 44 + row * 190
            sheet.paste(image, (x, y))
            draw.text((x, y + 172), f"{shot} {'deterministic' if row == 0 else 'model proposal'}",
                      fill=(190, 204, 216), font=font(13))
    out = REPORTS / "director-proposal-stills.png"
    sheet.save(out)
    manifest = {
        "path": "reports/director-proposal-stills.png",
        "source": "director/proposal-raw.json",
        "model": "opencode/seaglass-alpha-free",
        "note": "bounded still comparison; full model-directed film not "
                "rendered. Deterministic film remains the delivered version.",
        "beats": [{"shot": shot, "recipe": performance[beat]}
                  for shot, beat, *_ in cases],
    }
    (DIRECTOR / "stills.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
