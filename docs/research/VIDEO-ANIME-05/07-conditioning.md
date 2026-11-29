# 07 — Conditioning Export Specification (E03)

Implemented BEFORE any generative use (consumer-gated per protocol §8).

## Exports (from the existing Blender scene, no new renderer)

1. **RGB base** — the B1 beauty render itself (feeds C1 V2V).
2. **Character mask** — `render_matte()`: Aria meshes + fixture cup forced to white emission, everything else black, lights off, `Standard` view transform (emission 1.0 → pixel 255; verified min 0 / max 255), 4 spp. Cup is character-white (held prop); Kenney books stay background. Alignment: same scene/frames, same camera — spatially and temporally exact by construction.
3. **Camera + pose** — `camera.json` (location, rotation, lens, sensor, resolution) + `pose_video.py`: FK skeleton (true rest matrices) projected through the real camera into a stick-figure video. Consumer: deferred pose-conditioned finishing (Fun-Control class); built now so the export path is proven before any model depends on it.

## Coordinates/conventions (recorded for consumers)

- Armature == world (identity transform); Z-up meters; camera looks along −Y... (Blender camera looks along −Z in its local space; extrinsics in camera.json are world matrices).
- Mask white (255) = regenerate (character); black (0) = preserve exactly.
- Matte is per-shot, per-frame (`matte_%04d.png`), 1:1 with `frame_%04d.png`.

## Resampling contract for 16 fps models

VACE native grid needs (N−1)%4==0 at 16 fps. B1 sources are 24 fps: S1/S3 take 73 frames → 49f@16; S2 takes 96 → 64 + 1 padded frame = 65f. Masks resampled identically (nearest). Padding/duplication is logged in the candidate record, not hidden.
