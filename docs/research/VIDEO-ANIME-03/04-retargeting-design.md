# 04 — Retargeting Design

## Bone mapping (anatomical; MediaPipe left → Aria left)

thigh/shin from hip→knee→ankle; upper_arm/forearm from shoulder→elbow→wrist; spine from hip-mid→shoulder-mid; head = spine direction (see rejected alternative). Hips bone held at identity; all lean lives in spine (explicit choice).

## Rotation math (exact, tested)

Blender bones point along local +Y; final direction = R_rest · q · Y. Setting
`q = R_rest⁻¹ · q_total · R_rest` with `q_total` = minimal rotation from rest
direction to target direction aims the bone exactly (`test_bone_quat_aims_bone`
reconstructs the target). Subject space (x right, y DOWN, z depth) → Aria space
(x right, y depth, z up) via (x, y, z) → (x, z, −y).

## Gating and smoothing

- Visibility gate 0.4 per joint; gated frames hold the last good direction per bone (holds counted, never interpolated as truth).
- EMA α=0.35 on direction vectors, renormalized.
- Measured: legs/spine/head 0 holds; left upper_arm 33/72, left forearm 47/72 (occluded far arm in back-3/4 view — the honest cost of this camera angle).

## Root motion

MediaPipe world landmarks are hips-normalized (absolute translation absent), so root comes from image space: smoothed hips-x trajectory, shape-preserving, mapped to ±0.55 m (0.37 m/s stroll). Root y/z fixed at rest. Rationale: image pixels carry no metric scale; span chosen for framing + natural speed, direction preserved (subject moves image-left → Aria stage-left). No procedural bob added — nothing unmeasured enters the asset.

## Rejected: nose-based head pitch

Mapped facial depth to a ~30° forward hunch (measured). Monocular head pitch from a back view is unobservable; head follows spine. Documented as limitation, not tuned away.
