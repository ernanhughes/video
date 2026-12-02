"""Validate VIDEO-SVG-01 assets: genuine vector, no raster/JS/fonts."""
import re
import sys
from pathlib import Path

SVG = Path("examples/infographics/irish-war-losses/assets/svg")
FORBIDDEN = ["<image", "base64", "<script", "javascript:",
             "@import", "<foreignObject"]
FONTS = ["<text", "font-family", "<font"]

svgs = sorted(SVG.rglob("*.svg"))
assert len(svgs) == 29, f"expected 29 SVGs, found {len(svgs)}"
bad = []
for f in svgs:
    raw = f.read_text(encoding="utf-8")
    for pat in FORBIDDEN + FONTS:
        if pat in raw:
            bad.append((str(f), pat))
    assert 'viewBox="0 0 256 256"' in raw, f"no viewBox {f}"
    assert raw.count("<svg") == 1 and raw.count("</svg>") == 1, f"malformed {f}"
print(f"OK: {len(svgs)} SVGs, vector-only, no raster/JS/fonts, 256 viewBox")
if bad:
    print("FORBIDDEN:", bad)
    sys.exit(1)
# stray debug pngs from authoring (keep only deliberate previews/comps/sheets)
stray = [p for p in SVG.rglob("*.png")
         if not ("/previews/" in p.as_posix().replace("\\", "/"))]
print("non-preview PNGs under svg/:", [str(p) for p in stray] or "none")
