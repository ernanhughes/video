# 08 — Hybrid Finishing (Arm C)

## Method (frozen inputs: `tools/anime05/arm_c_prompts.md`, resampled I/O)

Wan2.1-VACE-1.3B-Diffusers, local path, **fp16 + manual placement**
(transformer + VAE on GPU, T5 fp32 on CPU — the ANIME-05 throughput recipe;
bf16 + CPU-offload projected 13+ h/shot and was killed), 832×480 @16 fps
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

## Results

### C1-S1 (plain V2V, 49f/20 steps, ~21 min, peak 9.5 GB)

Deterministic: identity_proxy 0.952 (palette shift dominates the histogram —
proxy confounded, see below), flicker 0.0073 (≈2× B, 10× better than A),
sharpness 80.6 (≈B), drift low. Agent: art 3, ident 3, motion 3, instr 3/5
(cafe+girl+walk+framing yes; cup/books smudged), objcont 2, ctrl 2, econ 2,
repro 3.

Reading: C1 preserves what A cannot — composition, costume placement, camera,
temporal stability — and applies a genuine style transfer (flatter, saturated
anime grade). It spends the gain on background wash and small-prop loss
(cup/books smudge; faces soften). Finishing works structurally; detail
fidelity is the open defect. The identity_proxy number measures palette, not
identity — structural identity is judged visually/VLM, not by histogram.

- C1-S2 / C1-S3: pending.
- C2-S1 / C2-S2 / C2-S3 (+ background-preservation check): pending.

### C1-S2 (plain V2V, 65f/20 steps, ~26 min, peak 9.7 GB)

Deterministic: flicker 0.0064, sharpness 99.9, drift low — same stability
class as C1-S1. Agent: art 3, ident 3, motion 3, instr 2/6 (girl+desk+reach
present; cup never lifts, no carry, no release), objcont 1, ctrl 2, econ 2,
repro 3.

Key finding: arm choreography transfers (reach down, return) but object-state
transitions do NOT — the cup sits static through the carry window. V2V
finishing preserves *motion* while dropping *interaction semantics*; the cup
is treated as background texture. This bounds C1's continuity claim precisely:
composition yes, contact no.
