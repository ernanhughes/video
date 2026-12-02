"""Compositions + old-vs-new comparison for VIDEO-SVG-01."""
from __future__ import annotations
import subprocess
from pathlib import Path
from PIL import Image

from generate import SVG, REPO

RSVG = r"D:\tools\rsvg-convert.exe"
BG = (20, 22, 26)  # infographic background #14161a
PRE = SVG / "previews"


def load(svg: Path, px: int) -> Image.Image:
    native = PRE / "_native.png"
    subprocess.run([RSVG, str(svg), "-o", str(native)],
                   check=True, capture_output=True)
    im = Image.open(native).convert("RGBA")
    return im.resize((px, px), Image.LANCZOS)


def main():
    H, M, F = SVG / "hero", SVG / "medium", SVG / "field"
    A = {s: load(H / f"soldier_{s}.svg", 120) for s in ("alive", "dead", "injured")}
    # 1. single
    single = Image.new("RGB", (1280, 720), BG)
    single.paste(Image.new("RGB", (1, 1), BG))
    one = load(H / "soldier_alive.svg", 380)
    single.paste(one, (450, 150), one)
    single.save(PRE / "comp-single.png")
    # 2. small group (5 alive, mid tier)
    grp = Image.new("RGBA", (1280, 300), BG + (255,))
    for i in range(5):
        m = load(M / "soldier_alive.svg", 220)
        grp.paste(m, (80 + i * 230, 30), m)
    grp.convert("RGB").save(PRE / "comp-group.png")
    # 3. mixed row alive/dead/injured
    mix = Image.new("RGBA", (1280, 300), BG + (255,))
    for i, s in enumerate(["alive", "alive", "dead", "injured", "alive", "dead"]):
        m = load(M / f"soldier_{s}.svg", 180)
        mix.paste(m, (60 + i * 200, 50), m)
    mix.convert("RGB").save(PRE / "comp-mixed.png")
    # 4. rows of field glyphs (10 x 40)
    rows = Image.new("RGBA", (1280, 500), BG + (255,))
    fa = load(F / "soldier_alive.svg", 24)
    fd = load(F / "soldier_dead.svg", 24)
    fi = load(F / "soldier_injured.svg", 24)
    for r in range(10):
        for c in range(40):
            g = fa if (r * 40 + c) % 10 < 6 else (fd if (r + c) % 2 else fi)
            rows.paste(g, (40 + c * 30, 20 + r * 46), g)
    rows.convert("RGB").save(PRE / "comp-rows.png")
    # 5. dense field 60x40 alive-field glyphs
    dense = Image.new("RGBA", (1280, 720), BG + (255,))
    for r in range(40):
        for c in range(60):
            dense.paste(fa, (20 + c * 21, 10 + r * 17), fa)
    dense.convert("RGB").save(PRE / "comp-dense.png")
    print("COMPS DONE")
    # 6. old vs new: old = crop of shipped 1:1 final frame area? use mid-a.png
    for p in ["comp-single.png", "comp-group.png", "comp-mixed.png",
              "comp-rows.png", "comp-dense.png"]:
        print("  ", p, (PRE / p).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
