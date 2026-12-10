# VH-07 — Temporal evaluation (deterministic + model-assisted)

## World-state trace (structural ground truth)

`tools/vh07/world_trace.py` builds per-shot WorldStates from the frozen
spec and checks them with `cinematic.WorldState.check_teleport`. Shot
boundaries are modeled explicitly as cuts (expected discontinuity, not a
fault): all 6 boundaries PASS as cuts. The s3 walk is sampled at 13
interpolated waypoints; max step 48.3 m < journey length 580 m → PASS.
Rule is principled (no step may cover the whole journey), not tuned.

## Frame-difference continuity (measured)

`tools/vh07/temporal_eval.py` on the L0 storyboard (6 fps sampling):
static-shot interiors ~0.02–0.5 mean abs diff; cut boundaries spike 11–17
*except* where panels resemble each other. Zoom shots (s3–s7 Ken Burns)
show continuous motion 2–17 — inseparable from cuts by this metric alone,
which is why the plan (not the pixels) labels the cuts. Honest limit:
pixel diffs detect change, only ground truth classifies it.

## Character count across L1 frames

Haar+NMS reports 0 faces on all 48 walk frames — a detector-domain failure
(photo-trained cascades miss the flat-shaded procedural face), not evidence
of absence. Recorded as NOT_EVALUATED for Haar, not as a pass. Qwen
spot-checks on sampled walk frames are queued with the synthesis batch;
until then, character presence across the walk is established by
construction (single rigged puppet, fixed camera), not by independent
observation. This is exactly the measurement gap that specialist detectors
(MediaPipe/YOLO — downloads not authorised) would fill.
