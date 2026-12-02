"""Render raster previews + contact sheets for VIDEO-SVG-01 review."""
from __future__ import annotations
import subprocess
from pathlib import Path
from PIL import Image

from generate import SVG, REPO

RSVG = r"D:\tools\rsvg-convert.exe"
BG = (17, 24, 21)
PRE = SVG / "previews"


def rsvg(svg: Path, png: Path, w: int):
    # Render at native 256 (rsvg 2.0 -w/-h crops these files instead of
    # scaling; verified by bbox ground truth), then downscale with PIL.
    from PIL import Image
    png.parent.mkdir(parents=True, exist_ok=True)
    native = PRE / "_native.png"
    subprocess.run([RSVG, str(svg), "-o", str(native)],
                   check=True, capture_output=True)
    im = Image.open(native).convert("RGBA")
    assert im.size == (256, 256), im.size
    if w != 256:
        im = im.resize((w, w), Image.LANCZOS)
    im.save(png)


def board(svg: Path, sizes=(256, 128, 64, 32, 16, 8, 4), bg=BG):
    """Row of rasterizations at sizes, each presented in a 256 cell."""
    cells = []
    for px in sizes:
        tmp = PRE / "_tmp.png"
        rsvg(svg, tmp, max(px, 4))
        im = Image.open(tmp).convert("RGBA")
        im = im.resize((px, px), Image.LANCZOS) if px < 4 else im
        cell = Image.new("RGBA", (256, 256), bg + (255,))
        small = im.resize((px, px), Image.LANCZOS) if im.size[0] != px else im
        cell.paste(small, ((256 - px) // 2, (256 - px) // 2), small)
        # magnifier for tiny sizes: 4x inset at bottom-right
        if px <= 16:
            mag = small.resize((px * 6, px * 6), Image.NEAREST)
            cell.paste(mag, (256 - px * 6 - 8, 256 - px * 6 - 8), mag)
        cells.append(cell)
    sheet = Image.new("RGBA", (256 * len(cells), 256 + 30), bg + (255,))
    for i, c in enumerate(cells):
        sheet.paste(c, (i * 256, 30), c)
    return sheet


def grid(pngs: list[Path], cols: int, px: int, labels: list[str], bg=BG):
    from PIL import ImageDraw
    rows = (len(pngs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (px + 8) + 8, rows * (px + 28) + 8), bg)
    d = ImageDraw.Draw(sheet)
    for i, (p, lab) in enumerate(zip(pngs, labels)):
        rsvg(p, PRE / "_tmp.png", px) if p.suffix == ".svg" else None
        src = PRE / "_tmp.png" if p.suffix == ".svg" else p
        im = Image.open(src).convert("RGB").resize((px, px), Image.LANCZOS)
        x, y = 8 + (i % cols) * (px + 8), 8 + (i // cols) * (px + 28)
        sheet.paste(im, (x, y + 20))
        d.text((x + 4, y + 4), lab, fill=(232, 230, 225))
    return sheet


def main():
    H, M, F = SVG / "hero", SVG / "medium", SVG / "field"
    states = ["alive", "dead", "injured"]
    # 1. hero states side by side @256
    hero_pngs = [H / f"soldier_{s}.svg" for s in states]
    grid(hero_pngs, 3, 256, [f"hero {s}" for s in states]).save(PRE / "sheet-hero-states.png")
    # 2. levels: alive hero/mid/field @160
    grid([H / "soldier_alive.svg", M / "soldier_alive.svg", F / "soldier_alive.svg"],
         3, 160, ["L1 hero", "L2 mid", "L3 field"]).save(PRE / "sheet-levels-alive.png")
    grid([H / "soldier_dead.svg", M / "soldier_dead.svg", F / "soldier_dead.svg"],
         3, 160, ["L1 hero", "L2 mid", "L3 field"]).save(PRE / "sheet-levels-dead.png")
    grid([H / "soldier_injured.svg", M / "soldier_injured.svg", F / "soldier_injured.svg"],
         3, 160, ["L1 hero", "L2 mid", "L3 field"]).save(PRE / "sheet-levels-injured.png")
    # 3. alternatives 3x3
    A = SVG / "alternatives"
    alts, labs = [], []
    for d in ("A-historical", "B-editorial", "C-articulated"):
        for s in states:
            alts.append(A / d / f"soldier_{s}.svg")
            labs.append(f"{d[0]} {s}")
    grid(alts, 3, 200, labs).save(PRE / "sheet-alternatives.png")
    # 4. walk strip
    W = SVG / "animation/walk"
    walk = [W / f"soldier_walk_{i+1:02d}.svg" for i in range(8)]
    grid(walk, 8, 128, [f"W{i+1}" for i in range(8)]).save(PRE / "sheet-walk.png")
    IJ = SVG / "animation/injured"
    inj = [IJ / f"soldier_injured_{i+1:02d}.svg" for i in range(3)]
    grid(inj, 3, 200, ["breath 1", "breath 2", "breath 3"]).save(PRE / "sheet-injured-breath.png")
    # 5. size ladders for hero alive + field alive (readability proof)
    board(H / "soldier_alive.svg").save(PRE / "sheet-sizes-hero-alive.png")
    board(F / "soldier_alive.svg").save(PRE / "sheet-sizes-field-alive.png")
    board(H / "soldier_dead.svg").save(PRE / "sheet-sizes-hero-dead.png")
    # 6. greyscale check: composite hero states, convert
    g = grid(hero_pngs, 3, 200, ["alive", "dead", "injured"]).convert("L").convert("RGB")
    g.save(PRE / "sheet-greyscale.png")
    print("SHEETS DONE")
    for p in sorted(PRE.glob("sheet-*.png")):
        print(f"  {p.name} {p.stat().st_size//1024}KB")


if __name__ == "__main__":
    main()
