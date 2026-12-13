# VM-01 — Direction-aware motion

## 1. Implementation

`simulate_walk` in `src/video_harness/vector_motion.py` now accepts a signed
`direction`:

- `direction=1` — forward contact-constrained walk;
- `direction=-1` — backward contact-constrained walk while the actor's artwork
  facing remains unchanged.

The gait phase is reversed with the movement direction, so the planted foot
still defines the support interval. The result records `direction`, and every
`WalkFrame` carries it. No new motion framework was introduced.

## 2. Reverse retreat

The Awakening F-03 retreat was re-attempted with the existing 34 px target:

- cycle: 4.0 s (one slow cautious step);
- duration: 0.95 s;
- displacement: **-33.0 px**;
- planted-foot slide: **0.0 px**;
- penetration: **0.0 px**;
- mean root speed: -34.8 px/s.

The original Awakening clip is retained. The revised clip is
`productions/vm-01/clips/awakening-retreat-revised.mp4`. The camera framing,
dialogue and target endpoint are unchanged.

## 3. Lateral limitation

The 14-joint rig has no hip-abduction/roll channel. A true lateral step would
require a new joint degree of freedom and side-view foot placement. Rather than
slide the feet and claim a side-step, the Corridor two-shot uses **cut-based
restaging**:

- before: actor centres 1500 / 1850, body-edge gap -3.6 px;
- after: actor centres 1450 / 1950, body-edge gap +146.4 px.

The restaged clip is `clips/corridor-restaged-s8.mp4`. This is a legitimate
cinematic cut, not a claim of lateral stepping.

## 4. Tests and evidence

- `tests/test_vector_motion.py` covers forward and backward contact.
- `tests/test_vm01_performance.py` covers retreat metrics and restaging.
- `productions/vm-01/retreat.json`
- `productions/vm-01/corridor-clips.json`
- `reports/awakening-retreat-comparison.png`

## 5. Limits

- Backward stepping is sagittal; it is not a 3D turn.
- The retreat is a slow single-step motion, not a natural backward gait.
- True lateral stepping remains unsupported.
- No physical collision or balance simulation was added.
