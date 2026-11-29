# 03 — Environment Representation Specification

`cafe@v1` (`Environment` in `cinematic.py`): units meters, Z-up, `floor_z: 0`, bounds ±3 m, versioned instances `{instance_id, prop_ref (id@version), position, yaw, scale}`, lighting preset block, mandatory provenance.

## Layout (meters, Aria faces −Y)

- `floor-1` fixture plane 8×6 at origin; `rug-1` under the desk zone.
- `desk-1` (Kenney desk ×1.8) min-corner (−0.66,−0.95,0): top 0.69 m, spans x −0.66..0.66, y −0.95..−0.24.
- `cup-1` / `book-1` on desk; `chair-1` beside it with sit anchor (defined, sitting not animated — dressing + semantics only).
- Window wall (5× wallWindow) behind the character; side walls; doorway wall with hinge anchor (defined, not articulated).
- Instances carry per-instance scale (walls ×1.6); no geometry is edited.

## Renderer separation

The sidecar stores ids, transforms, refs, anchors, lighting. GLB bytes, import ops, empties, materials, and constraints live in `puppet.build_world`. The `.blend` is transient; the manifest is durable. ANIME-07 will deduplicate shared env/prop dicts into a library; per-shot embedding is the deliberate interim.
