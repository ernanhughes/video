# VH-06 — Paired benchmark results (WP-J)

Same images, all approaches, one table. Scores are task instruments,
not quality verdicts; human review column is separate by design.

## Emblem detection (template NCC, threshold 0.4)

| Image | Score | Found at | Correct? |
|---|---|---|---|
| c00 reference | 1.000 | [285,395] exact | yes (sanity) |
| R1–R5 genuine | 0.386–0.448 | background regions | NO — all mislocated |
| bench003 (different) | 0.383 | background | n/a (correctly low) |
| bench002 (empty lab) | 0.431 | [138,163] | FALSE POSITIVE |
| corrected R1/R3v2/R4 | 0.996–0.999 | paste sites exact | yes |

Edge-map NCC: self 0.987; everything else 0.18–0.24. No separation.

## CLIP cosine vs reference

| Image | Original | Corrected | Note |
|---|---|---|---|
| R1 | 0.931 | 0.951 | +0.019, exact pixels help slightly |
| R3 | 0.756 | 0.786 | human placement; still far from 1.0 |
| R4 | 0.715 | 0.737 | small move |
| R5 | 0.806 | 0.802 | no move — scene dominated, emblem tiny |
| different person | 0.650 | — | below all same-person |
| empty lab | 0.547 | — | floor of the range |

## Human review (independent, per case)

R1: natural. R3-auto: wrong object. R3v2: right region, slight double.
R4: positioned, edges visible. R5: broken (double emblem). R2: correctly
skipped. Anime finish: composition kept, protection destroyed.

## Held out

bench004, sunflower-s1, plus R2-angle (occlusion case) — never measured,
never tuned against. The 0.995 near-duplicate rule predates all results.
