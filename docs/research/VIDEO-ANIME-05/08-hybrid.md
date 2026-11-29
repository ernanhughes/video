# 08 — Hybrid Finishing (Arm C)

## Method (frozen inputs: `tools/anime05/arm_c_prompts.md`, resampled I/O)

Wan2.1-VACE-1.3B-Diffusers, local path, bf16 + CPU offload, 832×480 @16 fps
native, 20 steps, guidance 5.0, seed 11. Inputs derived from frozen B1M
renders: RGB resampled 24→16 fps (S1/S3: 72→48+1pad=49f; S2: 96→64+1pad=65f;
1-frame pads documented in `07-conditioning.md`), masks nearest-neighbor.
Runner: `tools/anime05/gen_vace.py` (records model, prompt, mask mode,
load/gen seconds, peak VRAM, mp4 sha256).

- **C1**: all-white mask (regenerate everything, guided by source video + style prompt).
- **C2**: Blender character matte as mask (background must verify pixel-identical
  post-pass; character region restyled).

No pose/depth conditioning is consumed (VACE takes video+mask+prompt only);
pose-video export exists as a deferred-consumer artifact, reported as
infrastructure, not as a successful conditioning claim.

## Results (pending; fills as jobs land)

- C1-S1 / C1-S2 / C1-S3: …
- C2-S1 / C2-S2 / C2-S3 (+ background-preservation check): …
