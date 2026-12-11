import json
from pathlib import Path

from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text,
                                  validate_component_map, write_svg_text)

run = Path("build/vs02r/runs/simple-bf16")
svg_path = run / "raw.svg"
svg = svg_path.read_text(encoding="utf-8")
ids = ["background", "ground-shadow", "legs", "torso", "utility-belt",
       "neck-and-head", "helmet", "backpack", "boots"]
roles = {
    "background": "background",
    "ground-shadow": "shadow",
    "legs": "legs",
    "torso": "torso",
    "utility-belt": "belt",
    "neck-and-head": "head",
    "helmet": "helmet",
    "backpack": "backpack",
    "boots": "boots",
}
mapping = VectorComponentMap(
    asset_id="UNLIMITED-SVG-SOLDIER", version="v1",
    source_sha256=sha256_text(svg),
    components=[
        VectorComponent(id=gid, group_id=gid, role=roles[gid],
                        parent="torso" if gid in (
                            "utility-belt", "backpack", "neck-and-head")
                        else None)
        for gid in ids
    ])
validation = validate_component_map(svg, mapping)
print("map valid", validation.ok, validation.errors)
write_svg_text(run / "components.json", mapping.model_dump_json(indent=2) + "\n")

revisions = [
    VectorRevision(asset_id=mapping.asset_id, component_id="torso",
                   op="recolour",
                   params={"attribute": "fill", "color": "#3A5F8A"},
                   rationale="recolour uniform torso"),
    VectorRevision(asset_id=mapping.asset_id, component_id="backpack",
                   op="visibility", params={"visible": False},
                   rationale="remove backpack"),
    VectorRevision(asset_id=mapping.asset_id, component_id="legs",
                   op="transform", params={"transform": "rotate(-8 512 720)"},
                   rationale="independent leg rotation"),
]
current = svg
current_map = mapping
results = []
for revision in revisions:
    result = apply_vector_revision(current, current_map, revision)
    results.append({
        "component": revision.component_id, "op": revision.op,
        "ok": result.ok, "errors": result.errors,
        "diff": result.diff,
        "original_sha256": result.original_sha256,
        "revised_sha256": result.revised_sha256,
    })
    if not result.ok:
        break
    current = result.svg
    current_map = current_map.model_copy(
        update={"source_sha256": result.revised_sha256})
    out = run / f"revised-{revision.component_id}.svg"
    write_svg_text(out, result.svg)
    render_svg(out, run / f"revised-{revision.component_id}.png", size=512)

(run / "editability.json").write_text(
    json.dumps({"map_validation": validation.model_dump(),
                "revisions": results}, indent=2) + "\n",
    encoding="utf-8")
print(json.dumps({"map_ok": validation.ok,
                  "revision_ok": [r["ok"] for r in results],
                  "outside": "see editability.json"}, indent=2))
