"""VM-01: bounded shoulder-joint seam experiment on the Awakening artwork.

This is an artwork/gusset experiment, not a new deformation system.  The
original rig is retained; the candidate adds a small rotating shoulder insert
inside each upper-arm group.
"""

from __future__ import annotations

import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
OUT = VM / "joint-seam"
sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs06a"))
sys.path.insert(0, str(REPO / "tools" / "vs07"))
import build_film as bf  # noqa: E402
import build_hybrid as bh  # noqa: E402

from video_harness.vector import SVG_NS, sha256_text, validate_svg_text, write_svg_text  # noqa: E402
from video_harness.vector_actor import ActorRig, validate_rig  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find(root: ET.Element, element_id: str) -> ET.Element | None:
    for node in root.iter():
        if node.get("id") == element_id:
            return node
    return None


def add_inserts(svg: str, radius: int, fill: str, cy: int) -> str:
    root = ET.fromstring(svg)
    for side, cx in (("left", 196), ("right", 316)):
        group = _find(root, f"arm-{side}-upper")
        if group is None:
            raise SystemExit(f"missing arm-{side}-upper")
        insert = ET.Element(f"{{{SVG_NS}}}circle", {
            "id": f"shoulder-insert-{side}", "cx": str(cx), "cy": str(cy),
            "r": str(radius), "fill": fill, "stroke": "#0F1E33",
            "stroke-width": "4"})
        group.insert(0, insert)
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"shoulder insert invalid: {validation.errors}")
    return text


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    base = REPO / "productions" / "awakening-vector-v1" / "assets" / "characters"
    original_svg = (base / "maya-rig.svg").read_text(encoding="utf-8")
    original_rig = ActorRig.model_validate_json(
        (base / "maya-rig.json").read_text(encoding="utf-8"))
    variants = {
        "a": add_inserts(original_svg, 22, "#21406B", 192),
        "b": add_inserts(original_svg, 14, "#1D3557", 196),
    }
    maya, theo, terminals, _large, dialogue, bg, mask = bh.load_all()
    original_maya = maya
    candidates = {}
    for name, svg in variants.items():
        rig = original_rig.model_copy(update={"source_sha256": sha256_text(svg)})
        errors = validate_rig(svg, rig)
        if errors:
            raise SystemExit(f"revised rig {name} invalid: {errors}")
        write_svg_text(OUT / f"maya-rig-shoulder-insert-{name}.svg", svg)
        (OUT / f"maya-rig-shoulder-insert-{name}.json").write_text(
            rig.model_dump_json(indent=2) + "\n", encoding="utf-8")
        candidates[name] = (rig, svg, maya[2], maya[3])
    # Render the same accepted s4 close-up with the original and candidates.
    renders = {"original": original_maya, **candidates}
    for name, actor in renders.items():
        frame = bh.render_frame(1.0, "s4", actor, theo, terminals, bg, mask,
                                dialogue)
        frame.save(OUT / f"awakening-shoulder-{name}.png")
    # Crop the shoulder region for inspection.
    crops = []
    for name in ("original", "a", "b"):
        image = Image.open(OUT / f"awakening-shoulder-{name}.png").convert("RGB")
        crop = image.crop((120, 100, 760, 650))
        crops.append((name, crop))
    canvas = Image.new("RGB", (3 * 650, 590), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    for index, (name, crop) in enumerate(crops):
        canvas.paste(crop.resize((620, 530), Image.LANCZOS),
                     (index * 650 + 15, 45))
        draw.text((index * 650 + 15, 14), f"Maya shoulder — {name}",
                  fill=(232, 238, 244), font=font)
    comparison = OUT / "awakening-shoulder-comparison.png"
    canvas.save(comparison)
    record = {
        "schema_version": "vm-01-joint-seam/0.1",
        "experiment": "rotating shoulder gusset inserted inside upper-arm groups",
        "original_svg_sha256": sha256_text(original_svg),
        "variants": {
            name: {"svg_sha256": sha256_text(svg),
                   "rig_sha256": sha(OUT / f"maya-rig-shoulder-insert-{name}.json"),
                   "radius": 22 if name == "a" else 14,
                   "fill": "#21406B" if name == "a" else "#1D3557"}
            for name, svg in variants.items()
        },
        "original_rig_sha256": sha(base / "maya-rig.json"),
        "original_still": "joint-seam/awakening-shoulder-original.png",
        "candidate_a_still": "joint-seam/awakening-shoulder-a.png",
        "candidate_b_still": "joint-seam/awakening-shoulder-b.png",
        "comparison": "joint-seam/awakening-shoulder-comparison.png",
        "comparison_sha256": sha(comparison),
        "status": "REJECTED",
        "note": "both gussets fill the gap but introduce a visible rounded "
                "shoulder bulge; retained as rejected candidates, not promoted "
                "to the Awakening regression film",
    }
    (OUT / "result.json").write_text(json.dumps(record, indent=2) + "\n",
                                     encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
