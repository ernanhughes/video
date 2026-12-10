# VH-07 — Proposal: pose-aware continuity and minimal laboratory

(Re-sequenced: written as VH-06 proposal before the owner brief; the
deterministic-synthesis programme it anticipated became VH-06 as executed.
Content below now targets VH-07. See VH-06-RESULTS.md for what shipped.)

## Placement is now the bottleneck

VH-05 proved exact pixels can be composited but placement must be explicit,
and explicit placement is currently human. The next step is machine-measured
placement: where is the chest, at what angle, occluded or not?

## Work items (proposed, not committed)

1. **Pose-aware placement**: MediaPipe Tasks (face + pose) or YOLO-class
   detectors REQUIRE model downloads — currently unauthorized. Revisit
   with a bounded download request OR stay with Haar + CLIP + Qwen and
   formalize their combination (currently ad-hoc per experiment).
2. **Geometry-aware compositing**: perspective warp of the canonical asset
   to torso plane (estimate from shoulder landmarks); lighting match
   (mean-luminance transfer in the patch region); occlusion masks from
   depth (Depth-Anything, already hub-cached) or segmentation.
3. **Minimal Video Laboratory** (per programme direction): a generated
   local HTML report (no framework) indexing productions, characters,
   candidate sheets, receipts and qualification tables from existing JSON.
   Read-only over current artifacts; no new backend.
4. **Emblem removal**: replacement compositing needs erasure first.
   Candidate: classical inpainting (OpenCV Telea/NS, zero new deps) as a
   bounded experiment against the R5 double-plate case. If it fails,
   record and defer to generative inpainting (needs a capable model).

## Non-goals

No new character models, no Wan/VACE integration without measurements,
no training, no paid inference. Each item ships with a negative-result
option: a measured "not worth it" beats an unbuilt promise.
