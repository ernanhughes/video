"""Inspect final SVGs: groups, transforms, size, raster previews."""
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FINAL = REPO / "examples/infographics/irish-war-losses/assets/svg/final"
PRE = REPO / "examples/infographics/irish-war-losses/assets/svg/previews"
RSVG = r"D:\tools\rsvg-convert.exe"

for name in ("soldier_alive.svg", "soldier_dead.svg", "soldier_injured.svg"):
    raw = (FINAL / name).read_text(encoding="utf-8")
    ids = re.findall(r'id="([^"]+)"', raw)
    transforms = re.findall(r'<g transform="([^"]+)"', raw)
    print(f"== {name}: {len(raw)} bytes")
    print("   groups:", ids)
    print("   transforms:", transforms)
    for pat in ("<image", "<script", "<text", "font-", "base64"):
        if pat in raw:
            print(f"   WARNING contains {pat}")
    out = PRE / f"final-{Path(name).stem}.png"
    subprocess.run([RSVG, str(FINAL / name), "-o", str(out)],
                   check=True, capture_output=True)
    print("   preview:", out.name)
