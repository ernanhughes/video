# VH-06 — Results (recorded 2026-12-09)

Branch: `vh-06` (from merged `main@1348dff`). One bounded generative
inference (synthesis-filter probe, ~2 min GPU); everything else is CPU
OpenCV/PIL, deterministic tools, and human review. No new downloads
(MediaPipe tasks and YOLO need them — explicitly declined), no training,
no paid inference.

## Component architecture (WP-A)

`VisualComponent` contract + store + CLI (`video components
list|inspect|register`): id, version, category, optional character link,
digest-bound source, fractional coordinates, named anchors,
placement/visibility/occlusion policies, appearance + evaluation
requirements, provenance. Three categories through one contract, no second
asset catalogue: emblem (CHAR-001, 55×65 RGBA crop + feathered edge,
disclosed non-vector), terminal-screen (label crop, bench002),
door-panel (surface crop, bench004). Details:
`VH-06-COMPONENT-CONTRACT.md`.

## Region-specific observation (WP-B)

`video evaluate image --region x0,y0,x1,y1`: deterministic PIL crop,
then the unchanged blind prompt. Validated live: emblem-region crop
yields "logo (blue and white), text" with no hallucinated person;
whole-image vs region behave correctly. Whole-image CLIP stays the wrong
instrument for local features (0.02 moves on correction).

## Spatial integration (WP-C/D) + occlusion (WP-E)

Reference-relative placement works iff framing matches (R1/R4 error
0.001); R3 auto lands on the hand; R2 profile correctly skipped. Template
matching cannot auto-place (false positives on empty lab at 0.43).
Homography path implemented, synthetic-tested (<1px), NOT applied to
footage (no measured surface — disclosed). Occlusion rule enforced in
code with VISIBLE/PARTIAL/OCCLUDED/OUT_OF_VIEW actions; R2 is the passing
case. Details: `VH-06-SPATIAL-INTEGRATION.md`.

## Conflicting features (WP-F)

Telea inpainting removes the R5 plate (unrelated region byte-identical);
remnant on first mask, complete on enlarged mask — both retained.
NS implemented, untested beyond smoke (Telea suffices). No masked
generative editing exists in the installed stack (verified in source).

## Photometric integration (WP-G)

Feather (exact) vs seamlessClone (blended, tone-shifted) vs
lighting-match (middle): no winner; feather is the production default,
alternatives recorded per artifact. Details:
`VH-06-PHOTOMETRIC-INTEGRATION.md`.

## Synthesis filter (WP-H)

One anime finishing pass over corrected R1: composition kept, protected
emblem reinterpreted (destroyed as exact pixels). Verdict: no supported
finishing op preserves protected components; deterministic bypass
retained. Details: `VH-06-SYNTHESIS-FILTER-EXPERIMENT.md`.

## Paired comparison (WP-J)

Original vs flat vs human-placed vs inpainted vs seamless vs finishing,
per case, with independent human review kept separate. CLIP re-measure:
corrected images hit 0.996–0.999 (validates the manipulation detector);
R1-fixed +0.019 vs original, R5 unchanged (scene-dominated metric).
Full table: `VH-06-BENCHMARK-RESULTS.md`. Sheet: `build/vh04/vh06-comparison.png`.

## Video (WP-K)

`emblem-fix-demo`: same 3 shots/timing as the VH-04 demo, corrected
assets (R1 auto, R3 human-placed, R4 feathered), contain framing
disclosed after the cover-crop audit; 11.0 s MP4, probed, frames verified.
R5 excluded with reasons; R2 occlusion noted, not rendered.

## Human decisions on record

Human placement (R3 at 0.381,0.596, scale 0.9) because automation cannot;
human acceptance of remaining defects (edges, R5 exclusion, R4 visibility);
human ranking (c00) standing against machine order (c02 first by CLIP).

## Identity attach (WP-H, live)

`candidates observe --set arena-bench001-v1 --with-identity --character
CHAR-001`: per-candidate clip (1.000/0.916/0.936/0.923) + Haar faces=1
stored in assessments and shown by `compare`. Advisory ranking unchanged
(pass_rate tie); CLIP order disagrees with human choice — recorded as
complementarity, the central VH-06 finding in one table.

## Acceptance mapping (per §15/§17)

A: reusable component contract with 3 categories. B: region observation
works. C: placement measured, auto-placement fails honestly, occlusion
handled. D: homography implemented, unapplied with reason. E: policy +
R2 case. F: removal works with disclosed limits. G: three-way comparison,
no winner claimed. H: filter evaluated, bypass retained. I: 3 categories
demonstrated. J: paired table, no invented judgments, no collapsed score.
K: corrected video + sheet + provenance. All existing suites green;
CHAR-001 stays unqualified.
