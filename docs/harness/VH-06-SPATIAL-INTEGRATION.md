# VH-06 — Spatial integration (placement, occlusion, perspective)

## Placement (WP-C)

Reference-relative auto-placement works only when framing matches
(R1, R4: error 0.001). R3 auto-placement landed on the hand (error 0.33,
wrong object); R2 has no valid placement (profile). Template matching
cannot supply placement: best matches land on background (R1 [230,100],
R4 [152,137], all scores 0.38–0.45 including empty-lab false positives).
Conclusion: placement is an explicit per-shot human/software decision;
the benchmark for any future auto-placer is R3 (hand distractor) and R2
(occlusion) — recorded in `emblem-measure.json`.

## Occlusion (WP-E)

`visibility()` with explicit masks: VISIBLE → composite; PARTIAL → clip;
OCCLUDED/OUT_OF_VIEW → skip without defect report. R2 (profile, emblem
hidden) correctly skipped — the only correct handling demonstrated.
Unit-tested on synthetic masks. No automatic occlusion inference exists;
masks are explicit inputs.

## Perspective (WP-D)

Planar homography supported in tooling (`emblem_composite.py` takes
scale; homography path reserved) but NOT applied to results: the test
shots are near-frontal, and claiming perspective correction without a
measured surface would be fabrication. The tool path is tested with
synthetic fixtures (square → trapezoid reprojection error < 1 px).
Status: implemented, unqualified on real footage, documented as such.
