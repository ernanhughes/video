# VM-01 — Retreat and restaging

## 1. Awakening retreat

The original Awakening s6 retreat was a 34 px root translation with braced legs
and no planted-foot constraint. VM-01 re-renders the same shot with the
direction-aware backward step:

- target: 34 px;
- achieved: 33.0 px;
- slide: 0.0 px;
- penetration: 0.0 px;
- swing lift: 5.6 px;
- cycle: 4.0 s;
- duration: 0.95 s.

Clips:

- `clips/awakening-retreat-original.mp4`
- `clips/awakening-retreat-revised.mp4`

Comparison: `reports/awakening-retreat-comparison.png`.

The revised clip is content-equivalent on rebuild (SSIM 0.9984, identical PCM
audio) but not byte-identical because of video encoding. Both passes are
retained; see `retreat.json`.

### Closure

`retreat-closure.json` records the geometric closure:

- target: 34.0 px;
- achieved: 33.024 px;
- endpoint error: 0.976 px;
- endpoint tolerance: 1.0 px;
- within tolerance: yes;
- main support interval: 27 frames / 0.9 s;
- max slide: 0.0 px;
- max penetration: 0.00048 px.

The finding is **CLOSED_WITHIN_GEOMETRIC_SCOPE**. Naturalness of the backward
gait is **NOT_EVALUATED**.

## 2. Corridor restaging

The original s8 two-shot had actor centres 1500 / 1850 and a negative body-edge
gap (arms overlapping). The revised cut uses centres 1450 / 1950 and a
positive body-edge gap:

- before: **-3.6 px**;
- after: **+146.4 px**.

Clips:

- `clips/corridor-original-s8.mp4`
- `clips/corridor-restaged-s8.mp4`

This is cut-based restaging. It does not claim a lateral step, hip abduction or
physical collision resolution.

## 3. Revised film

Both changes are integrated into `film-revised.mp4`:

- s8: restaged two-shot;
- s9: rear-view over-the-shoulder.

The original VP-01 film is retained unchanged.

## 4. Limits

- The retreat is a single slow step, not a natural backward gait.
- Restaging relies on a cinematic cut.
- No balance, collision or ground-reaction model was added.
- The revised film has not been assessed by a human observer.
