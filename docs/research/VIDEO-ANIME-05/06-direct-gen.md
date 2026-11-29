# 06 — Direct Generation (Arm A)

## Method (frozen inputs: `tools/anime05/arm_a_prompts.md`)

Wan2.1-T2V-1.3B-Diffusers, local path, bf16 + CPU offload, 832×480 (feasibility
tier), guidance 6.0, 20 steps (amendment A1), seeds 7 (+21 variance on S2),
retry budget 3/shot. NO B renders/skeletons/depth as input (protocol purity).
Runner: `tools/anime05/gen_wan.py` (records model path, prompt, seed, params,
load/gen seconds, VRAM after load, peak VRAM, mp4 sha256).

## Environment data points

- Smoke (17f/5 steps): load 25 s, gen 201 s, peak VRAM 11.65 GB → fits 12 GB
  with offload, throughput-bound (~2 s/frame-step).
- Killed 30-step S1 attempt ×2 (runner restarts, 0 output): environment risk,
  motivated amendment A1.

## Results (pending S1 completion; this section fills as jobs land)

- A-S1 (49f establish): …
- A-S2 (81f→65f? interaction): … — NOTE: VAE grid needs (N−1)%4==0; S2 uses
  65 frames (64 resampled + 1 pad) matching the C-run convention.
- A-S2 variance (seed 21): …
- A-S3 (49f closeup): …
