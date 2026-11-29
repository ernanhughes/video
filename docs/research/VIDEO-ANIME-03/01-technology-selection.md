# 01 — Technology Selection

## Candidates

| Tech | License | Compute | Blender fit | Verdict |
| ---- | ------- | ------- | ----------- | ------- |
| **MediaPipe Pose Landmarker (full)** | Framework Apache-2.0; BlazePose GHUM model card Apache-2.0 (per Google forum staff + model-card reporting; full text in `09-licensing.md`) | CPU real-time (~0.1 s/frame measured) | Outputs 33 landmarks + per-frame visibility; our retarget consumes JSON — no engine coupling | **SELECTED Tier-1** |
| RTMPose / MMPose | Code Apache-2.0, **but checkpoint commercial terms ambiguous** (open license-clarification issues, Nov 2026) + requires PyTorch stack | GPU-heavy | Same JSON-out pattern possible | **DEFERRED** — license ambiguity + weight; revisit only with cleared checkpoint terms |
| Rokoko (commercial) | Paid SaaS | Light client | Good Blender plugin | **DEFERRED** — budget exclusion |
| MoCapAnything (research) | Code/dataset terms unverified (ANIME-01) | Unknown VRAM | Direct BVH promise | **DEFERRED** — still Tier-2 trial, not needed for first retarget |

## Why MediaPipe full (not lite)

Accuracy over speed for an offline measurement stage: full bundle, 9.4 MB, VIDEO tracking mode, `num_poses=1`, detection/tracking confidence 0.5. Bundle pinned: `models/pose_landmarker_full.task`, SHA-256 `4eaa5eb7…cec4ad`, official `storage.googleapis.com/mediapipe-models` URL recorded in track provenance.

## Known weaknesses accepted upfront

Monocular depth noise (z), occlusion holds, no foot contact, hips-normalized world frame (absolute translation must come from image space). Each is handled explicitly in `04-retargeting-design.md` — none is silently ignored.
