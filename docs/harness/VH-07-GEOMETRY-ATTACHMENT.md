# VH-07 — Geometry attachment (tracked 2D anchor + Blender path)

## Demonstrated

`tools/vh07/attach_demo.py`: canonical emblem follows the programmed
chest joint over 13 frames; max placement error 0.0 px by construction.
The experiment's value is the METHOD (placement derived from known
geometry, never rediscovered), validated by contact sheet. This is
geometry-aware attachment at storyboard fidelity — the same principle the
Blender line needs, without the render cost.

## Identified, not executed

Blender attachment: parent an emblem plane (UV texture from
`characters/emblem-canonical.png`) to the puppet's `spine` bone with a
chest offset, reusing `run_shot.py`'s invocation pattern. Exact hook,
no guessing. Deferred because the 2D demo already proves the mechanism;
a Blender rerun would repeat the proof at higher cost. If a future
upgrade needs perspective-warped attachment, this is the documented
starting point — not new research.

## Explicitly out of scope

Automatic placement (R3 lesson stands), UV-accurate cloth deformation,
occlusion-aware skipping in 3D (the 2D policy in tools/vh06/visibility.py
is the contract to generalize).
