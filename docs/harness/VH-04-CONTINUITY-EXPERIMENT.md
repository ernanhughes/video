# VH-04 — Continuity experiment (CHAR-001 across three shots)

## Setup

Reference: CHAR-001 v1.0 primary portrait (accepted c00, seed 21).
Depictions: R1 portrait (seed 100), R3 terminal (102), R4 corridor (103) —
independent text-to-image, same described man, no structural conditioning.

## Human review (recorded before metrics)

Coherent same-man impression in all five images (face structure, hair,
uniform). The small silver emblem drifts every time: c00 small emblem →
R1 small emblem-ish → R3 doubled patches → R4 plain flaps → R5 large plate.
Coarse identity holds; the fine distinguishing feature does not.

## Machine evidence

- CLIP cosine vs reference: R1 0.93 (portrait), R5 0.81, R3 0.76, R4 0.72 —
  all above different-person 0.65, all well below near-duplicate 0.995.
- Haar counts: all 1 except profile-angle miss (0) — detector limit.
- Qwen (spot): counts correct; attributes coarse.
- `continuity inspect`: portrait CHARACTER-REFERENCED; R3/R4 correctly
  flagged unregistered-asset (depictions, not references).

## Production

`examples/harness/character-continuity-demo/`: 3 shots, 11.0 s MP4
(1280×720@30, probed), all frames visually verified against sources.
Titles assert shared intent, not proven identity — the doc record carries
the distinction the video cannot.
