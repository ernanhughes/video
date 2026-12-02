"""Measure per-state ink centroid-x (mass center) for stable close-up
conversion anchoring; append ANCHORS to sprites.ts."""
from pathlib import Path
from PIL import Image
import subprocess

REPO = Path(__file__).resolve().parents[2]
FINAL = REPO / "examples/infographics/irish-war-losses/assets/svg/final"
OUT = REPO / "renderers/remotion/src/infographic"
RSVG = r"D:\tools\rsvg-convert.exe"

anchors = {}
for s in ("alive", "dead", "injured"):
    native = OUT / "_anchor_native.png"
    subprocess.run([RSVG, str(FINAL / f"soldier_{s}.svg"), "-o", str(native)],
                   check=True, capture_output=True)
    a = Image.open(native).convert("RGBA").split()[3]
    px = a.load()
    tot = m = 0
    for y in range(256):
        for x in range(256):
            v = px[x, y]
            tot += v
            m += v * x
    anchors[s] = round(m / tot, 1)
    print(s, "centroid-x:", anchors[s])
line = ("export const ANCHORS: Record<string, {cx: number; gy: number}> = {"
        + ", ".join(f"{s}: {{cx: {cx}, gy: 234}}" for s, cx in anchors.items())
        + "};\n")
with open(OUT / "sprites.ts", "a", encoding="utf-8") as f:
    f.write(line)
print("appended:", line.strip())
(OUT / "_anchor_native.png").unlink(missing_ok=True)
