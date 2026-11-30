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

### C2-S1 (masked, 49f/20 steps, ~13 min, peak 9.5 GB)

Background preservation: mean abs diff 2.79/255 in unmasked regions =
VAE round-trip + codec, NOT repainting. Mask mechanism works as designed.
Deterministic: flicker 0.0113, sharpness 113.5 (ABOVE B's 81.5 — restyle
adds detail), drift low; identity_proxy 0.81 (palette confound again).
Agent: art 4 (cleaner anime shading, no wash), ident 4 (bob/blue top
enhanced, same placement), motion 3, instr 4/5, objcont 3 (cup still
static — mask doesn't restore interaction semantics), ctrl 2, econ 2,
repro 3.

C2 is the strongest hybrid evidence: deterministic background + visible
character upgrade + preserved motion. Remaining defect class: object-state
transitions (cup) — orthogonal to finishing, belongs to the base render.

### C2-S3 (masked closeup, 49f/20 steps, ~16 min, peak 9.5 GB)

Background: 2.6/255 (mechanism holds 3/3). Hand reaches into frame, cup and
books preserved at the release spot; torso partially in frame with teal top
intact (no gray collapse — closeup framing avoids the S2 contact-region
failure mode). Deterministic: flicker 0.0157 (highest C2 — closeup + hand
motion), sharpness 141.4 (highest measured — restyle detail), drift low.
Agent: art 3, ident 3, motion 2, instr 3/4, objcont 2, ctrl 2, econ 2, repro 3.

C2 verdict: WHERE-masking is solved (bg stable 2.6–3.0 across all shots);
WHAT-quality is shot-dependent (clean on walk/closeup, flat on reach).
Interaction semantics (cup lift/carry) survive in NO arm — including C2.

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

### C1-S3 (plain V2V, 49f/20 steps, ~39 min, peak 9.6 GB)

Deterministic: flicker 0.0076, sharpness 54.1, drift low. Agent: art 2
(heavy yellow cast), ident 2 (cup/books present but soft; face out of frame
by shot design), motion 2 (hand enters frame), instr 3/4, objcont 2,
ctrl 2, econ 2, repro 3. Composition and staging survive; grade is
heavy-handed.

- C2-S1 / C2-S2 / C2-S3 (+ background-preservation check): all done — see sections above.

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

### C2-S2 (masked interaction, 65f/20 steps, ~29 min, peak 9.7 GB)

Background: 2.99/255 — mechanism holds on the harder shot. Character: REGRESSED
vs C2-S1 — flat gray torso (blue top ignored), stick-thin dark arms; hair/face
placement preserved. Deterministic: flicker 0.0083, sharpness 109.3, drift low.
Agent: art 2, ident 2 (hair/face ok; costume color wrong, arms degraded),
motion 3, instr 2/6 (choreography yes; cup static), objcont 1, ctrl 2,
econ 1 (~30 min worst yet), repro 3.

Finding: masked-finishing quality is SHOT-DEPENDENT. S1's upright walk
restyled cleanly; S2's reach (arms forward, hand-cup-desk contact, torso
pitch) collapses to flat fill. The mask constrains WHERE, not HOW WELL —
complex contact regions exceed the 1.3B prior at 20 steps. C2-S2 is a
qualified partial, not a mechanism failure (background + choreography
intact), but it caps C2's interaction-shot claim.
