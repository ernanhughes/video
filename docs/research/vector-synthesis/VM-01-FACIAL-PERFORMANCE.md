# VM-01 — Facial performance

## 1. Channels added

`VectorPose` now carries four reusable facial channels:

- `eye_open` — 0.0–1.25; changes sclera height and pupil size;
- `eyebrow_height` — -8 to +8 px;
- `eyebrow_tilt` — -20° to +20°, mirrored per side;
- `mouth_curve` — -1.0 (tense) to +1.0 (smile).

Existing channels remain: head/torso/arm rotation, gaze offset, expression
label, mouth open, emblem visibility.

`evaluate_pose` applies the channels to existing SVG components. No new face
rig or mesh was introduced.

## 2. Reusable recipes

`src/video_harness/performance_recipes.py` now includes:

- `analytical_composure`;
- `growing_unease`;
- `concealed_disagreement`;
- `controlled_tension`;
- `discomfort`.

The recipe manifest version is `vs06-recipes/0.2`. Intended emotion is
authored; perceived emotion is not measured by the module.

## 3. Matched clips

Three Julia close-ups use the same d02 audio and timing:

- `clips/corridor-facial-analytical_composure.mp4`
- `clips/corridor-facial-growing_unease.mp4`
- `clips/corridor-facial-concealed_disagreement.mp4`

Comparison: `reports/facial-performance-comparison.png`.

Observable differences:

- analytical: level brows, normal eyes, still mouth;
- unease: wider eyes, raised inner brows, slight mouth downturn;
- disagreement: narrowed eyes, lowered brows, tense mouth, gaze aversion.

## 4. Limits

- Amplitude mouth remains the speech representation; this is not lip-sync.
- No jaw, lip, cheek or eyelid deformation beyond the SVG component edits.
- No micro-expression timing, blinking or physiological stress model.
- No observer has established that the intended emotions are perceived.
- Perceived emotion: **NOT_EVALUATED**.
