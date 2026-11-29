# 05 — Spatial Semantics Design

The AI never places raw coordinates. It works with typed anchors and validated state transitions; `puppet.py` compiles those into transforms.

## Anchor vocabulary (per prop, prop-local meters)

- `desk-1.surface` top-center + extent (what "on the desk" means).
- `desk-1.spot-cup / spot-book / spot-b` named placements (release targets are data, not numbers in code).
- `cup-1.grasp` / `book-1.grasp` (hand targets; reach aims here).
- `chair-1.sit` seat position + facing yaw (sitting motion not yet authored — anchor precedes animation by design).
- `door-1.hinge` (opening direction recorded; articulation not exercised).

## Relationships (state, not geometry)

- `RESTING(surface)` → `HELD(by)` → `RESTING(surface')` is the only legal object lifecycle; every edge is a checked method, not a comment.
- Narrative ownership (`holder`) is kept distinct from physical proof: the render shows a rigid hold (E04 scope), never claimed as a natural grasp.
- Positions are world-state facts with teleport bounds (5 cm across cuts); holders travel freely.

## Scene-graph position

No graph database was introduced (per constraints). The "graph" is: typed instances + anchors + one state dict per shot boundary, with deterministic boundary checks. This is sufficient for 3-shot continuity and defersrable to ANIME-07 for library-scale querying.
