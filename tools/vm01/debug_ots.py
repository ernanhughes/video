"""Debug one over-the-shoulder frame before committing the clip."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "vm01"))
import build_corridor_clips as bcc  # noqa: E402

from video_harness.performance_recipes import apply_recipe  # noqa: E402
from video_harness.vector_actor import VectorPose  # noqa: E402


def main() -> int:
    assets = bcc.vp.load_assets()
    views = bcc.load_views()
    julia = views["julia-rear"]
    volker = views["volker-front"]
    t = 1.0
    frame = assets["environment"].copy().convert("RGBA")
    vpose = bcc.vp.volker_base(t, gaze=(-2.0, 0.5))
    vpose = apply_recipe(vpose, "attentive_listening", weight=0.5,
                         gaze=(-2.0, 0.5))
    vpose.rotations["head-joint"] = -1.0
    vscale = 0.95
    vscale2 = vscale * 2
    vx = 1750.0
    frame = Image.alpha_composite(
        frame, bcc.vp.shadow_layer({"scale": vscale}, vpose, vx)).convert("RGBA")
    vimage = bcc.render_actor(volker, vpose, vscale,
                              bcc.BUILD / "debug-ots-volker.png")
    frame.paste(vimage, (round(vx - 256 * vscale2),
                         round(bcc.GROUND - 470 * vscale2)), vimage)
    jpose = VectorPose(rotations={"head-joint": 2.5, "torso-joint": 1.0},
                       expression="neutral", gaze=[2.0, 0.5])
    jscale = 1.8
    jscale2 = jscale * 2
    jimage = bcc.render_actor(julia, jpose, jscale,
                              bcc.BUILD / "debug-ots-julia.png")
    mask = Image.new("L", jimage.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rectangle((0, 0, jimage.width, 1000), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(45))
    jimage.putalpha(ImageChops.multiply(jimage.getchannel("A"), mask))
    jimage = jimage.filter(ImageFilter.GaussianBlur(1.2))
    jimage = ImageEnhance.Brightness(jimage).enhance(0.72)
    for jx in (600, 750, 900):
        test = frame.copy()
        test.paste(jimage, (round(jx - 256 * jscale2), -78), jimage)
        cropped = bcc.vp.crop_stage(test.convert("RGB"), 1.6, (1500, 650))
        cropped.save(bcc.REPORTS / f"debug-ots-{jx}.png")
    print("wrote debug frames")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
