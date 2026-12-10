# VH-05 — Results (recorded 2026-12-09)

Branch: `vh-05` (from merged `main@fe61155d`). No new models, no downloads,
no training. Five Jeveration regens reused from VH-04 as the baseline; all
other work is deterministic software (OpenCV) plus human review.

## Canonical emblem (WP-4)

`characters/emblem-canonical.png` (55×65 RGBA) + `.json` provenance:
photographic crop of the accepted c00 emblem (bbox 285,395–340,460),
full-bleed with feathered edge, corners-disclosed. NOT a vector tracing.
Placement reference: center (0.610, 0.834) in 512 space.

## Measurement (WP-5/6/10)

NCC template matching (grayscale, scale pyramid): self 1.000 at the exact
bbox (sanity); all regens 0.38–0.45; negatives 0.38–0.43 (empty lab 0.431
FALSE-finds; different-people 0.383 NOT-FOUND). No separation, wrong
locations: intensity matching cannot distinguish drifted emblems from
background. Edge-map NCC: self 0.987, regens 0.18–0.24, negatives 0.21 —
same verdict, cleaner signal. Genuine emblems are unmatchable to the
canonical crop: drift exceeds what correlation tolerates.

Corrected images re-measured 0.996–0.999 at the paste locations
(measurement validates correction) with placement errors 0.001
(reference-relative) vs 0.329 (human-placed R3) — both recorded.

## Approach comparison (WP-7/9)

- **A generative**: drift in every image (placement varies, internal
  device changes, R5 plate inflation). Natural integration. Baseline.
- **B local generative correction**: NOT SUPPORTED. The installed
  Jeveration exposes hed/depth/colorize/style transfers only — no masked
  region edit. Verified in `pipeline.py` (`image_to_image` tasks); no
  workaround attempted, no download authorized.
- **C deterministic composite**: exact pixels by construction.
  - Placement: reference-relative auto-placement works ONLY when framing
    matches (R1, R4). R3 auto landed on the hand; recorded FAILURE.
    Human-specified placement fixes R3 (slight doubling remains).
    Auto-detection via template matching is unusable (wrong locations).
    Placement is therefore a required explicit input, not an automation.
  - R5 double-emblem: compositing over the generated plate without removal
    looks broken — replacement requires erasure (inpainting), which
    Approach B cannot supply. Excluded from the corrected video, reported.
  - R2 profile: correctly skipped (occluded) — the occlusion rule works.
  - Integration: pasted-on edges/lighting mismatch visible in all four
    (R1 least, R4 most). No perspective adaptation attempted.

## CLIP manipulation check

Corrected vs original cosine to reference: R1 0.931→0.951, R5 0.806→0.803.
Whole-image CLIP is nearly blind to the emblem fix — it measures scene
similarity, not feature identity. Do not use it as the emblem judge.

## Human review (independent, WP-11)

R1-fixed: natural. R3-fixed-v2: correct region, slight doubling, acceptable
at video scale. R4-fixed: position right, edges visible. R5: broken
(double emblem) — excluded. R2: n/a (occluded). Originals all read as the
same man; corrected versions preserve that while restoring the exact mark.

## Corrected video (WP-12)

`emblem-fix-demo`: R1/R3v2/R4 corrected frames, same timing as the
continuity demo; 11.0 s MP4, probed, frames verified. Continuity inspect:
all three correctly flagged unregistered-assets (new depictions, not the
reference). Framing lesson applied mid-stream: cover-fit center-crop drops
the emblem band for portraits (verified by pixel audit) — emblem shots use
`contain` (letterbox disclosed). Earlier demos (VH-02/VH-04) likely crop
the emblem the same way; their claims never depended on emblem visibility.

## Answers to the brief (§16)

1. Yes — as a versioned raster asset with provenance; vector declined honestly.
2. Shape (shield outline), interior device, tab, colors, proportions,
   placement, orientation — recorded in `emblem-canonical.json` + report.
3. Every regen drifts: shape, internal detail, size, occasionally count.
4. B unsupported — no evidence either way; not claimed.
5. Yes: 0.996+ at paste sites vs 0.4 background.
6. R1 yes; R3 approximately; R4 edges visible; R5 no.
7. Yes: profile occlusion (handled by skipping), pose shifts (handled by
   explicit placement), plate overlap (unresolved).
8. C for exactness where placement is known; A for naturalness everywhere
   else. No global winner — the combination is the technique.
9. Zero GPU/model cost for correction (CPU OpenCV, seconds); measurement
   similarly free. All GPU spend was the pre-existing VH-04 baseline.
10. The corrected video shows the exact emblem where placed; integration
    defects remain visible and disclosed.
11. Placement automation, plate removal, lighting/perspective adaptation,
    vector canonical, temporal stability across moving shots.
12. Yes — as `tools/vh05/` + `characters/emblem-canonical.*`: small,
    tested (4 unit tests), receipted, honest about limits.
