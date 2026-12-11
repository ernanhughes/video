"""VS-03R: nine-cell generation benchmark, Vector Arena and contact sheet."""

from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.arena import ArenaStore, rank_advisory
from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text,
                                  validate_component_map, validate_svg_text,
                                  write_svg_text)
from video_harness.vector_arena import (add_vector_candidate,
                                        measure_editability)
from video_harness.vector_ops import (GraphicalOperation, compile_operations)

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO / "build" / "vs03r"
GEN = ROOT / "generated"
EVID = REPO / "docs/research/vector-synthesis/evidence/vs03r"
ARENA = ROOT / "arena"
MODEL = "opencode/muse-ember-1.1-free"
APPROACHES = ("direct", "constrained", "operations")
ASSETS = ("soldier", "engineer", "terminal")

REQUIREMENTS = {
    "soldier": [
        ("head", ("head",)),
        ("helmet", ("helmet",)),
        ("backpack", ("backpack",)),
        ("boots", ("boots", "shoe")),
        ("torso", ("torso", "body", "character")),
    ],
    "engineer": [
        ("head", ("head",)),
        ("torso", ("torso", "body", "character", "engineer")),
        ("hair", ("hair",)),
        ("emblem", ("emblem", "badge")),
    ],
    "terminal": [
        ("casing", ("casing", "terminal")),
        ("screen", ("screen",)),
        ("SIGNAL text", ("SIGNAL",)),
        ("keyboard/desk", ("keyboard", "desk")),
    ],
}

EDIT_TARGET = {"soldier": ("torso", "#3A5F8A"),
               "engineer": ("torso", "#7A3F55"),
               "terminal": ("screen", "#D8C84A")}


def map_from_groups(svg: str, asset_id: str) -> VectorComponentMap:
    root = ET.fromstring(svg)
    components: list[VectorComponent] = []

    def walk(node, parent: str | None) -> None:
        for child in list(node):
            tag = child.tag.rsplit("}", 1)[-1]
            child_id = child.get("id")
            if tag == "g" and child_id:
                components.append(VectorComponent(
                    id=child_id, group_id=child_id, parent=parent,
                    role=child_id))
                walk(child, child_id)
            else:
                walk(child, parent)

    walk(root, None)
    return VectorComponentMap(
        asset_id=asset_id, version="v1", source_sha256=sha256_text(svg),
        components=components)


def load_operations_asset(asset: str) -> tuple[str, VectorComponentMap | None]:
    base = GEN / "operations"
    raw = json.loads((base / f"{asset}.json").read_text(encoding="utf-8"))
    compiled = compile_operations(
        [GraphicalOperation.model_validate(item) for item in raw],
        asset_id=f"VS03R-OPS-{asset.upper()}", width=512, height=512,
        title=asset)
    if not compiled.ok or compiled.component_map is None:
        raise SystemExit(f"operations {asset} failed: {compiled.diagnostics}")
    write_svg_text(base / f"{asset}.svg", compiled.svg)
    write_svg_text(base / f"{asset}.components.json",
                   compiled.component_map_json)
    render_svg(base / f"{asset}.svg", base / f"{asset}.png", size=512)
    return compiled.svg, compiled.component_map


def load_svg_asset(approach: str, asset: str) -> tuple[str, str | None]:
    base = GEN / approach
    path = base / f"{asset}.svg"
    text = path.read_text(encoding="utf-8")
    validation = validate_svg_text(text)
    preview = base / f"{asset}.png"
    if validation.ok:
        if not preview.is_file():
            render_svg(path, preview, size=512)
        return text, str(preview)
    # A sanitised preview may exist for display only; never a technical pass.
    sanitized = base / f"{asset}-sanitized.svg"
    if sanitized.is_file():
        if not preview.is_file():
            render_svg(sanitized, preview, size=512)
        return text, str(preview)
    return text, None


def requirement_checks(asset: str, svg: str) -> list[dict]:
    lower = svg.lower()
    out = []
    for req_id, needles in REQUIREMENTS[asset]:
        present = any(needle.lower() in lower for needle in needles)
        out.append({"id": req_id, "required": True, "present": present,
                    "evidence": f"matched one of {needles}" if present
                                else "no matching id/text"})
    return out


def choose_target(mapping: VectorComponentMap, asset: str) -> str | None:
    preferred = EDIT_TARGET[asset][0]
    ids = [c.id for c in mapping.components]
    for candidate in (preferred, "torso", "body", "screen", "casing"):
        if candidate in ids:
            return candidate
    return ids[0] if ids else None


def main() -> int:
    EVID.mkdir(parents=True, exist_ok=True)
    store = ArenaStore(ARENA)
    manifest: dict = {"model": MODEL, "approaches": list(APPROACHES),
                      "assets": list(ASSETS), "cells": []}
    previews: dict[tuple[str, str], Path] = {}
    validity: dict[tuple[str, str], bool] = {}
    for asset in ASSETS:
        set_id = f"vs03r-{asset}"
        try:
            candidate_set = store.load(set_id)
        except Exception:
            candidate_set = store.create(set_id, spec={"asset": asset,
                                                       "model": MODEL})
        for approach in APPROACHES:
            if approach == "operations":
                svg, mapping = load_operations_asset(asset)
                preview = GEN / approach / f"{asset}.png"
                technical = True
            else:
                svg, preview = load_svg_asset(approach, asset)
                validation = validate_svg_text(svg)
                technical = validation.ok
                mapping = map_from_groups(svg, f"VS03R-{approach}-{asset}") \
                    if technical else None
            validity[(asset, approach)] = technical
            if preview:
                previews[(asset, approach)] = Path(preview)
            requirements = requirement_checks(asset, svg)
            editability = None
            if technical and mapping is not None:
                map_validation = validate_component_map(svg, mapping)
                if map_validation.ok:
                    target = choose_target(mapping, asset)
                    if target:
                        revision = VectorRevision(
                            asset_id=mapping.asset_id, component_id=target,
                            op="recolour",
                            params={"attribute": "fill",
                                    "color": EDIT_TARGET[asset][1]},
                            rationale="VS-03R bounded recolour benchmark")
                        editability = measure_editability(svg, mapping, [revision])
                        applied = apply_vector_revision(svg, mapping, revision)
                        if applied.ok:
                            rev_path = GEN / approach / f"{asset}-recoloured.svg"
                            write_svg_text(rev_path, applied.svg)
                            render_svg(rev_path,
                                       GEN / approach / f"{asset}-recoloured.png",
                                       size=512)
            artifact = GEN / approach / f"{asset}.svg"
            if not artifact.is_file():
                write_svg_text(artifact, svg)
            candidate = f"{approach}-{asset}"
            add_vector_candidate(
                store, candidate_set, candidate_id=candidate,
                artifact_path=artifact, svg_text=svg,
                compiled=type("Compiled", (), {
                    "ok": technical, "diagnostics": [],
                    "metrics": validate_svg_text(svg).metrics})(),
                approach=approach, model_id=MODEL,
                requirements=requirements, editability=editability or {},
                render_path=str(preview) if preview else "")
            manifest["cells"].append({
                "asset": asset, "approach": approach,
                "technical_valid": technical,
                "requirements": requirements,
                "coverage": (sum(1 for r in requirements if r["present"])
                             / len(requirements)),
                "editability": editability,
                "svg_bytes": len(svg.encode()),
                "svg_sha256": sha256_text(svg),
                "preview": str(preview) if preview else None,
                "model": MODEL,
                "tokens": None,
                "cost_usd": 0.0,
            })
        ranking = rank_advisory(candidate_set)
        store.save(candidate_set)
        manifest.setdefault("rankings", {})[asset] = [
            {"candidate": entry.candidate_id, "score": entry.score}
            for entry in ranking]
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                         encoding="utf-8")

    # Contact sheet 3x3.
    cell, label_h = 330, 30
    sheet = Image.new("RGB", (3 * cell + 24, 3 * (cell + label_h) + 24),
                      (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for row, asset in enumerate(ASSETS):
        for col, approach in enumerate(APPROACHES):
            x = 12 + col * cell
            y = 12 + row * (cell + label_h)
            preview = previews.get((asset, approach))
            if preview and preview.is_file():
                image = Image.open(preview).convert("RGBA")
                image.thumbnail((cell - 16, cell - 16), Image.LANCZOS)
                bg = Image.new("RGBA", (cell - 16, cell - 16),
                               (255, 255, 255, 255))
                bg.paste(image, ((cell - 16 - image.width) // 2,
                                 (cell - 16 - image.height) // 2), image)
                sheet.paste(bg.convert("RGB"), (x, y))
            status = "VALID" if validity[(asset, approach)] else "RAW FAIL"
            draw.text((x + 2, y + cell - 8),
                      f"{asset} / {approach} / {status}",
                      fill=(225, 230, 238), font=font)
    sheet.save(EVID / "contact-sheet.png")
    (EVID / "benchmark.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                         encoding="utf-8")
    print(json.dumps({
        "cells": len(manifest["cells"]),
        "technical_valid": sum(1 for c in manifest["cells"]
                               if c["technical_valid"]),
        "contact_sheet": str(EVID / "contact-sheet.png"),
        "rankings": manifest.get("rankings"),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
