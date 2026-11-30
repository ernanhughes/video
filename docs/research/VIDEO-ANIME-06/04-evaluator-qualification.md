# 04 — Check Qualification on Labelled Examples

Source footage: ANIME-05 candidates (no regeneration). Labels assigned from
the ANIME-05 visual record; the check suite was not tuned per candidate after
seeing results (thresholds fixed in `03`).

| Case | Label | Expected | Observed |
| ---- | ----- | -------- | -------- |
| B1-S1 establish | good | all applicable pass | resolution/presence/framing/lighting/object pass |
| R2 push-in | good variant | pass | pass (presence NOT_EVALUATED: no matte) |
| R1 winter | good variant | pass | pass (lighting 0.10) |
| R7 blue rug | unseen revision | pass | pass |
| B1-S2 | defect: head cropped on full-body-intent shot | framing fail | framing FAIL 0.0 |
| B1-S3 | valid close-up | no false framing failure | framing NOT_EVALUATED (declared partial) |
| A-S1 | defect: no character/cafe (direct gen) | lighting + object fail | lighting FAIL 29.47; object FAIL 0.0 |
| C1-S2 | defect: interaction lost | framing fail; cup static | framing FAIL; follow check requires attachment window to evaluate |

Summary: 4/4 valid alternatives not falsely failed; 3/3 labelled defects
caught by at least one check; several properties NOT_EVALUATED for lack of
mattes/state — reported as such.

Limitations measured, not hidden: the checks validate *declared* intent
(framing mode, expected regions, held windows). They are not an aesthetic
judge, and they cannot detect e.g. wrong facial expression or bad acting.
