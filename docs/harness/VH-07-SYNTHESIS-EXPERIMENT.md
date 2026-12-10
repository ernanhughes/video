# VH-07 — Synthesis experiment (structured conditioning vs free finishing)

Setup: 3 L1 walk keyframes (start/mid/end) x {hed, depth} via the persistent
Jeveration worker (one 25 s load, 41–60 s per inference, all receipts in
run log; outputs under build/vh07/synth-exp/images/).

## What happened

All 6 succeeded. Both conditioners preserve: single character, standing
pose, arm positions, frame position (kf-start stays left-cropped, kf-end
right-placed). Both reinterpret: materials (wood/clay/white), colors,
small details (knit cap, shoes, background gradient).

## Contrast with the VH-06 negative result

VH-06's anime finishing destroyed the protected emblem because style
transfer reinterprets everything including the overlay. Here, edge/depth
maps constrain geometry while leaving appearance free. The difference is
the conditioning, not the model: structured inputs preserve structure;
free finishing does not.

## What this does NOT establish

- No protected emblem was present on the puppet, so nothing here tests
  feature preservation under synthesis. The emblem test remains VH-05/VH-06.
- No temporal coherence: keyframes are independent inferences. Frame n and
  frame n+1 share a prompt, not a state. Do not claim motion consistency.
- 512 px outputs; the L1 frames are 1280x720 crops of a 512 pipeline.

## Verdict

Structured generative enhancement is viable as an OPTIONAL finishing
pass for geometry-stable shots: it keeps pose/count/placement while
varying look. The deterministic renders remain the canonical artifacts;
synth outputs are advisory variants with receipts, never replacements.
