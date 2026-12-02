"""Old-vs-new comparison + manifest + README for VIDEO-SVG-01."""
from __future__ import annotations
import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image

from generate import SVG, REPO, ALIVE, DEAD, INJURED

RSVG = r"D:\tools\rsvg-convert.exe"
EX = REPO / "examples/infographics/irish-war-losses"
PRE = SVG / "previews"


def load(svg: Path, px: int) -> Image.Image:
    native = PRE / "_native.png"
    subprocess.run([RSVG, str(svg), "-o", str(native)],
                   check=True, capture_output=True)
    return Image.open(native).convert("RGBA").resize((px, px), Image.LANCZOS)


def old_vs_new():
    # Old close-up: crop a single figure region from shipped mid-a.png
    # (legacy stick-sprite look); new: hero tiers at matched display size.
    old = EX / "mid-a.png"
    sheet = Image.new("RGB", (1280, 420), (20, 22, 26))
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    if old.exists():
        im = Image.open(old).convert("RGB")
        w, h = im.size
        crop = im.crop((0, 0, min(w, 426), min(h, 360))).resize((410, 340), Image.LANCZOS)
        sheet.paste(crop, (10, 60))
        d.text((10, 10), "OLD: legacy canvas stick-sprite close-up (mid-a.png crop)",
               fill=(154, 160, 168))
    for i, s in enumerate(("alive", "dead", "injured")):
        hero = {  # noqa: F841
            "alive": ALIVE["primary"], "dead": DEAD["primary"],
            "injured": INJURED["primary"]}[s]
        im = load(SVG / f"hero/soldier_{s}.svg", 300)
        bg = Image.new("RGBA", (300, 300), (0, 0, 0, 255))
        bg.paste(im, (0, 0), im)
        sheet.paste(bg.convert("RGB"), (440 + i * 270, 60))
        d.text((440 + i * 270, 10), f"NEW hero {s}", fill=(232, 230, 225))
    sheet.save(PRE / "compare-old-vs-new.png")
    print("compare-old-vs-new.png",
          (PRE / "compare-old-vs-new.png").stat().st_size // 1024, "KB")


PALETTES = {"alive": ALIVE, "dead": DEAD, "injured": INJURED}
RANGES = {"hero": (100, 400), "medium": (20, 100), "field": (4, 20)}


def manifest():
    assets = []
    for tier in ("hero", "medium", "field"):
        for state in ("alive", "dead", "injured"):
            f = SVG / tier / f"soldier_{state}.svg"
            assets.append(entry(f, state, tier))
    for i in range(1, 9):
        assets.append(entry(SVG / f"animation/walk/soldier_walk_{i:02d}.svg",
                            "alive", "animation",
                            id=f"soldier_walk_{i:02d}", anim_group="walk"))
    for i in range(1, 4):
        assets.append(entry(SVG / f"animation/injured/soldier_injured_{i:02d}.svg",
                            "injured", "animation",
                            id=f"soldier_injured_{i:02d}", anim_group="breath"))
    for alt in ("A-historical", "B-editorial", "C-articulated"):
        for state in ("alive", "dead", "injured"):
            assets.append(entry(
                SVG / f"alternatives/{alt}/soldier_{state}.svg",
                state, "alternative",
                id=f"{alt.lower()}_{state}"))
    man = {"id": "video-svg-01", "version": "1.0.0",
           "license": "Original vector artwork, CC0 (public domain).",
           "source": "Programmatically authored (tools/svg01/*.py), no third-party assets.",
           "coordinate_system": {"viewBox": "0 0 256 256",
                                 "ground_anchor": [128, 232]},
           "palette": PALETTES,
           "recommended_tier": "A-historical/hero+medium+field",
           "assets": assets}
    (SVG / "manifest.json").write_text(json.dumps(man, indent=2))
    print("manifest.json", len(assets), "assets")


def entry(path: Path, state: str, tier: str, id: str | None = None,
          anim_group: str | None = None) -> dict:
    raw = path.read_bytes()
    pivots = {"shoulder": [142, 102], "hip": [132, 158], "neck": [147, 90],
              "elbow_near": [158, 128], "knee_front": [154, 186]}
    return {
        "id": id or f"soldier_{state}_{tier}",
        "file": path.relative_to(EX).as_posix(),
        "state": state, "tier": tier,
        "viewBox": "0 0 256 256",
        "bbox": "full-figure; ground anchor (128,232)",
        "ground_anchor": [128, 232],
        "display_px": list(RANGES.get(tier, (0, 0))),
        "palette": PALETTES[state],
        "groups": ["head", "helmet", "torso", "arm_near", "arm_far",
                   "upper_leg_near", "upper_leg_far", "boots", "equipment"],
        "pivots": pivots if tier in ("hero", "alternative") else {},
        "animation_group": anim_group,
        "sha256": hashlib.sha256(raw).hexdigest()[:16],
        "bytes": len(raw)}


if __name__ == "__main__":
    old_vs_new()
    manifest()
