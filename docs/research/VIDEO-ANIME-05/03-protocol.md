# 03 — Frozen Experimental Protocol (v1.0, 2026-11-28, pre-generation freeze)

Amendments to ANIME-01 §10: (1) café scene replaces the sit/window/speak scene for 05A (sitting, doors, speech unimplemented — recorded gap, not worked around); (2) hybrid 2× time target retained as a REPORTED metric with independent feasibility/quality economics (per authorization §5); (3) Arm D added as exploratory; (4) resolution feasibility tier 480p for generative arms (12 GB VRAM), distinguished from the 720p benchmark.

## Benchmark 05A (mandatory)

Narrative: Aria approaches the café table, picks up the cup, carries it, releases it onto the table.
Shots: S1 establishing/walk (3 s), S2 mid interaction (4 s), S3 close-up release (3 s). 10 s total, 720p, 24 fps (generative arms: feasibility tier 480p, same durations/shots).
Identical beats, same Aria reference image (ANIME-02 contact sheet frame), same style target ("warm low-poly 3D animation still, daylight café interior").

## Benchmark 05B (stretch / gap assessment)

Original narrative (enter, sit, cup, window, speak). Executed as a checklist against each arm's demonstrated capabilities; unsupported actions recorded, NOT implemented for the comparison.

## Arms

- **B0**: ANIME-04 W1/W2/W3 renders as-is (engineering baseline, frozen inputs).
- **B1**: B0 + deterministic presentation pass (lighting/material/framing only; identity, motion, geometry untouched).
- **A**: local T2V (Wan2.1-T2V-1.3B, Diffusers, 480p feasibility tier), text + Aria reference description; NO B renders/skels/depth as input. 1 seed/shot + 1 variance seed; retry budget 3 per shot; all failures retained.
- **C1**: VACE-1.3B V2V over B0 renders + style prompt (minimal conditioning).
- **C2**: VACE-1.3B with Blender character mask (background preserved exactly; character restyled).
- **D**: exploratory 2D (time-boxed; DEFER allowed with reasons, must not block A/B/C verdicts).

## Held-out revisions (frozen pre-eval)

R1 winter coat · R2 slow dolly/side view · R3 movement −20% speed · R4 cup→book · R5 dusk lighting · R6 new environment · **R7 (unseen): rug color to deep blue** (selected 2026-11-28, no prior implementation).
Applied to each QUALIFIED arm; record intended/actual/unintended changes, regeneration scope, human+compute time, cost, structural validation, visuals.

## Budgets

Per-shot retry budget 3 (A/C). No cherry-picking: every candidate retained with seed/params. Total generative download budget: one model family at a time; 14B checkpoints excluded a priori (VRAM).

## Evaluators (to be recorded, not invented)

Agent structured inspection (labeled non-human) + deterministic metrics + VLM scores IF a local VLM qualifies; human preference PENDING unless provided. VLM–agent κ reported; κ<0.4 → VLM advisory only (ANIME-01 rule adapted).
