# VH-07 — Results (recorded 2026-12-09)

Branch: `vh-07` (from merged `main@1348dff`). Authorization unchanged.
No new downloads (MediaPipe/YOLO need them — explicitly declined), no
training, no paid inference. One bounded synthesis experiment (6
inferences) + 3 temporal spot-checks; everything else is CPU.

## Benchmark film (WP-B) + Level 0 (WP-C)

`productions/awakening-v1/spec.json` v0.1: 30.0 s, 7 shots, 2 characters,
dialogue with speakers, terminal state machine, continuity rules. Timing
fitted to measured SAPI speech (s2 3 s, s4 8 s; total preserved at 30 s —
recorded, not hidden). `tools/vh07/storyboard.py` renders 7 PIL panels +
4 SAPI WAVs (Zira/David, offline) into a canonical VideoProject: **30.0 s
MP4, 1280×720@30 + audio, probed, dialogue verified present in the s4
window, frame inspected.** Level-0 is frozen as the immutable reference.

## Level 1 animation (WP-D)

Reused `run_shot.py` + procedural puppet wholesale (no research edits):
48 frames in ~10 s wall, GPU peak 3.7 GB, MP4 + contact sheet + run report
with digests. Walk is slow-traveling (~30 px/2 s) with articulated limbs —
continuous movement demonstrated at animatic fidelity; cross-room entry
speed explicitly out of reach for this gait (recorded limit, exact hook:
gait stride in `puppet.py:apply_walk`).

## Component attachment (WP-E)

Tracked-2D-anchor demo: emblem follows the programmed chest joint over
13 frames, max error 0.0 px. Blender attachment identified precisely
(parent to `spine` bone + UV texture) but not executed — the 2D demo
already proves geometry-derived placement; a Blender rerun would repeat
the proof at higher cost.

## Conditioning (WP-F) + temporal (WP-G)

Deterministic package per shot (edges, 3 masks, manifest+digests);
unsupported list explicit (no depth/normals/motion/protected masks).
World-trace: 6/6 cut boundaries PASS, s3 walk max step 48 < 580 journey.
Frame diffs: cuts spike 11–17 vs static interiors ~0.02–0.5; zoom shots
need the plan to label cuts (documented limit). Haar: 0/48 on renders
(photo-trained detector gap — NOT a pass). Qwen spot-checks on frames
1/24/48: counts 1 / abstain / 1, subjects person-or-empty each frame —
2/3 explicit presence, 1 abstention, zero false multi-counts. Model and
deterministic verdicts agree the walk contains one figure throughout;
semantic detail remains advisory.

## Synthesis (WP-H), multi-model (WP-I), comparison (WP-J), video (WP-K)

6/6 bounded inferences via the persistent worker (one 25 s load, 41–60 s
each): structure kept, appearance reinterpreted; protected-component test
inapplicable (no emblem on puppet) — the VH-06 negative stands for
protected features. Component roles recorded per shot: generator
(Jeveration, WP-H keyframes only), renderer (Blender/puppet + ffmpeg),
observer (Qwen spot-checks), deterministic checks (world trace, diffs,
Haar) — no model claimed intelligent, no software claimed creative.
Comparison sheet (L0 panel / L1 frame / conditioning / synth variants /
attachment) + static lab report retained. Production: L0 30 s MP4
(reference) + L1 walk MP4 (variant); no claim of a finished film.

## Acceptance mapping (per §19)

A: storyboard rendered, refs persistent, media-probed. B: continuous
movement demonstrated, existing rigging reused, scene state persistent,
artifact retained. C: geometry-derived placement demonstrated; R2-style
occlusion N/A here (no occlusion in walk); comparison vs VH-06 retained.
D: deterministic artifacts + provenance; unsupported explicit. E:
structural continuity measured; visual limits documented; no fabricated
identity/quality. F: bounded experiment done; bypass retained; no
mandatory model. G: comparable productions retained; inspection via
report; suite green (see final run below).
