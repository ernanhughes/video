# 10 — Decision: CONDITIONAL GO

## Verdict

**CONDITIONAL GO** to VIDEO-ANIME-02 (one persistent character, one motion, one headless Blender render, $0, <2 GB installs). **Not** a green light for Unreal adoption, MoCapAnything integration, Live2D pipeline, or paid generation.

## Why conditional, not full GO

- The factoring insight is sound and fits the repo thesis (source before pixels, small generation surface, deterministic validation first, generated media as assets, local revision). `video` at R2a (26/26 tests, hybrid Remotion+FFmpeg) is a credible foundation, and `youtube-videos` gives proven gate/provenance patterns to copy.
- But three load-bearing claims are unproven on our box: (a) VRoid→Blender→EEVEE headless path is cheap and robust, (b) extracted/retargeted motion looks acceptable for anime acting, (c) hybrid finish beats the 3D base within 12 GB/time budget. ANIME-02/03 exist to falsify these cheaply.
- MoCapAnything is CVPR-grade research, not infrastructure; UE 5.9 MCP is real but operationally heavy; "DINO mocap" as described is a category error. None blocks ANIME-02.

## Conditions (must hold for GO to continue past ANIME-02)

1. ANIME-02 gate passes: headless 720p render + clip validates + costume-swap re-renders only that shot, within time/VRAM budget.
2. No canonical IR change in ANIME-02 — sidecars + `source` references only. Any new `LayerKind` needs a separate justification.
3. License + provenance recorded for every mesh, motion, and checkpoint before use.
4. MediaPipe baseline runs before any MoCapAnything work; MoCapAnything needs a reproduced demo + error/VRAM/time/license note.
5. No UE install, no paid mocap, no hosted video spend without separate approval.
6. Human + deterministic continuity metrics defined before the A/B/C comparison runs (per `07`).

## NO-GO triggers (stop and report)

- VRoid→Blender import/rig unusable after reasonable converter effort, or EEVEE headless render misses budget by >3×.
- Retargeted motion (MediaPipe + Mixamo) judged unusable for sit/reach/talk by two independent human raters.
- Hybrid finish cannot preserve identity/continuity within budget.

## Immediate next actions (ANIME-02, discovery-sized)

1. Install Blender LTS portable (pinned) + verify `blender -b --version`, one EEVEE frame, `--python-exit-code` failure propagation.
2. Author/export one VRoid test character (record license), convert to Blender, document breaks.
3. Import one Mixamo walk, retarget, 2 s 720p headless clip; composite as `video` layer via existing Remotion/FFmpeg paths; `validate`.
4. Write the ANIME-02 report (commands, versions, hashes, VRAM/time, breaks, clips) — then decide ANIME-03 scope.
