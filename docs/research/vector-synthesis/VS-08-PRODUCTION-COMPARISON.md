# VS-08 — Production comparison

## 1. Original vs corrected

| Item | Original H4 | Corrected |
|---|---|---|
| Film | `awakening-hybrid-v1/film.mp4` | `awakening-hybrid-v2/film-corrected.mp4` |
| SHA-256 | `29419981…30dd6c` | `424654a4…b0285b` |
| Duration | 30.0 s | 30.0 s |
| Size | 1,969,106 | 1,971,439 |
| Shadow | root-centred | foot-relative |
| Foreground | door mask only | door + desk front |
| Retreat | root translation | unchanged (correction A rejected) |
| Actor art | unchanged | unchanged |

Comparison: `reports/comparison-h4-vs-corrected.mp4`; before/after:
`reports/before-after.png`.

## 2. What changed

- Foot shadows follow the visible feet rather than the root.
- Desk-front occlusion grounds Maya's lower body without covering the terminal
  hand (clearance 137.5 px).
- No actor identity, costume, emblem, dialogue or terminal text changed.

## 3. What did not change

- The shoulder seam remains; the cap attempt was rejected.
- The retreat remains root translation.
- No new camera/artwork/generative pass.
- No human preference.

## 4. Verdict

The corrected film is a **bounded technical improvement** in two compositing
defects. It is not established as artistically better. Mean pixel change is not
used as a quality score.
