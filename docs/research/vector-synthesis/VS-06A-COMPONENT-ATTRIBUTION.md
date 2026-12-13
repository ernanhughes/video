# VS-06A — Component attribution

Technical evidence: `attribution.json`. Perceptual preference:
**NOT_EVALUATED**. No global quality score exists.

## 1. Isolated candidates

| Candidate | Modification | Technical outcome | Cost | Regressions / uncertainty |
|---|---|---|---|---|
| V2 direction | 10 sub-shots (6 s4 + 4 s6) instead of one each | mean pixel delta 9.498; clear speaker/listener reframing | 80 s | 2D crop softness; closer framing may feel over-cut |
| V3 performance | acting/gaze/gestures + braced retreat | 178 expression, 720 gaze, 9 mouth frames changed; pixel delta 1.207 | 238 s | changes are subtle at wide scale; retreat still root translation |
| V4 art | grade/bloom/vignette/glow | pixel delta 5.911; same geometry | 132 s | grade cannot add depth; possible haze |
| V5 combined | V3 footage + V2 cut plan + V4 grade | pixel delta 13.724 | 180 s | combined risks compounding over-cut/over-grade |
| V6 model | retained model proposal executed with typed actions | 0 warnings; 5/5 actions; 685 expression / 222 mouth frames changed | 178 s + prior 84 s model call | model omitted contact; concern replaces concealed fear; pauses shift timing |

## 2. Technical vs perceptual vs artistic

- **Technical improvement:** V6 director warnings closed; V5 clean rebuild;
  all films valid/30 s.
- **Geometric/mechanical improvement:** V3 braced back-step is more legible but
  still not contact-constrained.
- **Perceptual improvement:** not measured. No observer.
- **Artistic preference:** not measured. Pixel deltas are not preference.
- **Narrative improvement:** none; narrative/dialogue remain frozen.

## 3. Component conclusion

Direction has the largest isolated visible delta and the clearest narrative
benefit: it controls what the audience sees during dialogue. Performance
changes are trace-measurable but visually subtle in the current wide framing.
Art grade changes atmosphere but cannot fix cutout geometry.

This supports a next investment in **coverage/staging plus native resolution
camera paths**, not another dozen rig joints. Hybrid art synthesis remains a
strong candidate for environment/detail quality, but should be measured
against these candidates with matched framing.

## 4. Uncertainty

- No human preference.
- No measure of comprehension or emotional legibility.
- Pixel deltas confound framing, grade and motion.
- V6 cannot isolate model intelligence from the authored typed-action mapping.

These uncertainties are recorded rather than converted into a ranking.
