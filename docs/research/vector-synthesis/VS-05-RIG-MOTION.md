# VS-05 — Rig, IK and locomotion

This note records the mechanical part of VS-05. It is deliberately separate
from the emotional/performance claims in `VS-05-PERFORMANCE.md`.

## 1. Refined rig

The accepted engineer from VS-03R/VS-04 is preserved byte-for-byte as
`v2/assets/source-engineer.svg` (SHA-256 `a9cc5c89…1d6a93`). The VS-05 rig is a
derived 2D cutout:

- original torso, belt, neck, head, hair and face are reused;
- arms are split into upper arm + forearm groups with elbow pivots;
- legs are split into thigh + shin groups with knee pivots;
- shoes are independent foot groups with ankle pivots;
- eyes use sclera + independent pupils for gaze;
- smile, tense and open mouth variants were added.

The limb silhouettes were redrawn from the source palette/proportions, not
extracted by skeletonisation. The source is the provenance record; the derived
rig is not claimed to be a pixel-identical deformation of it.

Hands remain part of the forearm groups and the neck remains under the
torso/head groups: there are no independent wrist, finger or neck joints.
Those were not fabricated because the source artwork does not provide separate
hand/finger/neck geometry.

### Joint hierarchy

| Joint | Parent | Pivot | Limits (deg) |
|---|---|---|---|
| `actor-root` | — | translation | — |
| `hips` | `actor-root` | 256, 300 | — |
| `leg-left-thigh` | `hips` | 232, 300 | −32 … 32 |
| `leg-left-shin` | `leg-left-thigh` | 226, 380 | −55 … 5 |
| `foot-left` | `leg-left-shin` | 220, 456 | −45 … 45 |
| `leg-right-thigh` | `hips` | 280, 300 | −32 … 32 |
| `leg-right-shin` | `leg-right-thigh` | 286, 380 | −55 … 5 |
| `foot-right` | `leg-right-shin` | 292, 456 | −45 … 45 |
| `torso-joint` | `hips` | 256, 300 | −12 … 12 |
| `arm-left-upper` | `torso-joint` | 196, 192 | −120 … 95 |
| `arm-left-fore` | `arm-left-upper` | 176, 256 | 0 … 145 |
| `arm-right-upper` | `torso-joint` | 316, 192 | −120 … 95 |
| `arm-right-fore` | `arm-right-upper` | 336, 256 | −145 … 0 |
| `head-joint` | `torso-joint` | 256, 165 | −22 … 22 |

`validate_rig` checks group existence, missing parents, duplicate ids, cycles,
pivots outside the 512×512 canvas, reversed/out-of-range limits, and the safe
SVG profile. `evaluate_pose` rejects any pose that exceeds a joint limit rather
than silently clamping it.

## 2. Two-link IK

`src/video_harness/vector_ik.py` solves a planar two-link chain:

- explicit segment lengths and rest directions;
- elbow-up / elbow-down selection;
- reachable, beyond-maximum and inside-minimum cases reported separately;
- optional upper/lower joint limits;
- residual and violation list;
- no stretching: an unreachable target is clamped for display and marked
  unreachable.

Right-arm reach used in the film:

```
origin       (316, 192)
lengths      67.05 / 63.15   (max 130.20)
target       (400, 285)      (distance 125.33 = 96.3 %)
elbow        (346.26, 251.83)
residual     0.00 px
violations   none
```

Tests cover reachable, beyond-maximum, inside-minimum, joint-limit conflict,
near-singular extension, and parent translation invariance
(`tests/test_vector_ik.py`).

## 3. Contact pose

The contact target is a point on the terminal screen, not the terminal centre:

- terminal pinned at `final_x + 250`, scale 0.62, base on the same 470 px
  ground line;
- actor target local `(400, 285)` → world `(862.006, 285)`;
- terminal-local `(241.94, 213.61)`, inside the screen;
- contact tolerance 2 px; accepted only at full authored blend;
- accepted frame: shot-local 102 (3.4 s).

The hand is an ellipse on the forearm. Contact is geometric (target reached),
not a fingertip/force model. The terminal revision and press record are gated
by the accepted IK result; `WorldState` pickup/release is not used for a press.

## 4. Contact-constrained approach

The walk cycle is 1.6 s, split into two 0.8 s stance intervals:

- stance thigh `−14° → +14°`;
- swing thigh follows a quintic ease from `+14° → −14°` so toe-off and landing
  are continuous with the stance pose;
- swing knee `−25° · sin³(πp)` lifts the shoe;
- the foot joint counter-rotates by `−(thigh + shin)` so the sole stays level;
- the root X is derived from the planted foot; the root Y is derived from its
  ankle height. Both are re-derived every frame.

Measured over 120 frames:

| Measure | Value |
|---|---|
| Final X | 462.006 px |
| Stance intervals | 5 |
| Horizontal slide | 0.000 px |
| Vertical planting error | 0.000 px |
| Maximum swing lift | 10.942 px |
| Maximum ground penetration | 0.060 px |
| Root speed mean / max | 90.5 / 95.57 px/s |

These numbers are internally consistent because the root is solved from the
planted endpoint. They demonstrate contact consistency, not natural gait.
Per-frame values are retained in `v2/trace.json` (120 walk frames, 120 reach
frames, 36 speech frames), not only in the aggregate manifest.

## 5. Locomotion limitation

The footfall sequence from `manifest.json` is:

```
left   358.096
right  501.830   (+143.7)
left   502.876   (+1.0)
right  646.610   (+143.7)
left   647.656   (+1.0)
```

The actor advances continuously, but alternating contacts land wide then
almost together. This is a consequence of using one rotation axis for both
legs in a front-facing wide stance. It reads as a stylized side-step/shuffle,
not a heel-toe walk. A future stage needs a lateral step-together controller or
a proper 2.5D foot plant; that work is **not** claimed here.

VS-04 did not record foot-contact metrics; its own results note that feet could
slide or float. VS-05 is therefore the first measured baseline (0 px endpoint
slide), not a numerical improvement over an unknown VS-04 measurement.

## 6. Tests

New tests in VS-05:

- `tests/test_vector_ik.py` — solver cases;
- `tests/test_vector_actor_v2.py` — 14-joint rig, limits, gaze/mouth, text
  layout revision;
- `tests/test_vector_performance.py` — contact gate, mouth mapping, WAV
  envelope.

Full suite at VS-05: **418 passed**.
