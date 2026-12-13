# VS-06A — Performance candidate comparison

## 1. Candidate

`candidates/v3-performance/film.mp4` — 30 s, 1280×720, same camera framing and
actor scale as the accepted film, same retained dialogue/audio.

Changes are acting-only:

- stronger speaker gestures: Maya raises a hand during her first explanation;
  Theo lifts the service tablet while answering;
- listener behaviour: head turns, gaze shifts and reaction timing;
- larger concern/guarded-listening overlays;
- visible braced back-step in s6 (alternating knee bends plus root retreat);
- stronger final concern/concealed-fear contrast.

## 2. Trace evidence

Compared with V1 over 810 common frames:

| Channel | Changed frames |
|---|---|
| Expression | 178 |
| Gaze | 720 |
| Mouth (>0.05 delta) | 9 |
| Contact | 0 (same visible contact in s1) |

Mean absolute pixel difference vs V1: **1.207** on 10 sampled frames. The low
pixel value is important: acting changes can be substantial in channel traces
while remaining physically subtle in a wide two-shot.

## 3. Retreat

The s6 retreat now has a braced alternating step with knee bend. It is still a
bounded 34 px root translation, **not** contact-constrained reverse foot IK.
Foot planting is not claimed. The source still says only “step back”; no new
story action was added.

## 4. Matched comparison

`reports/comparison-v3-performance.mp4` holds the accepted camera, scale,
timing and audio constant and compares V1 vs V3. V3 is a complete film, not a
clip.

## 5. Limits

- No genuine lip-sync or finger articulation.
- The acting may be too subtle at normal viewing size; this is a hypothesis.
- The back-step is still bounded root motion.
- Human preference is **NOT_EVALUATED**.

## 6. Verdict

**PASS (technical performance candidate).** The candidate is a real, separate,
complete performance render with changed acting channels. No perceptual
improvement or natural-gait claim is made.
