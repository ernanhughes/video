# VS-07 — Hybrid visual production results

Recorded 2026-12-13. Branch `vs-07-hybrid-production`. Native-resolution vector
actors over a Blender laboratory, authored shadows, doorway occlusion, improved
coverage and a complete 30-second hybrid film.

Canonical regression: **453 passed, 0 failed, 0 skipped** (445 at VS-06A).
No new model inference, no checkpoint download, no Ollama, no VH-10.

## 1. Production

`productions/awakening-hybrid-v1/film.mp4`

| Item | Value |
|---|---|
| Duration | **30.000 s** |
| Format | 1280×720, 30 fps, H.264/AAC |
| Size | 1,969,106 bytes |
| SHA-256 | `29419981…30dd6c` |
| Native stage | 2560×1440 |
| Environment | Blender 4.5.16 EEVEE laboratory |
| Actors | Maya and Theo, retained vector rigs |
| Dialogue | four exact retained lines |
| Clean rebuild | **PASS**, 542.11 s, no dirty files |

The film uses native 2x evaluation for actors, terminal and Blender background;
close-ups are cropped from the 2560 stage rather than enlarged from a 1280
frame.

## 2. Candidates

| Candidate | Content | Evidence |
|---|---|---|
| H0 | Accepted V5 authored reference | retained |
| H1 | Native vs raster close-up | `reports/native-vs-crop.png` |
| H2 | Vector actors + retained raster lab | `candidates/h2-raster-shot/film.mp4` (3 s) |
| H3 | Vector actors + Blender lab | `candidates/h3-blender-shot/film.mp4` (4 s) |
| H4 | Complete native hybrid film | `film.mp4` (30 s) |
| H5 | Jeveration synthesis | **NOT_EVALUATED** |

Native detail metric: edge variance **371.59 native** vs **190.28 raster crop**
(same actor/pose/terminal). This is a detail measure, not a quality score.

## 3. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **A. Coverage** | **PASS** | s4/s6 native close-ups, listener reactions, two-shot returns, terminal insert |
| **B. Native camera** | **PASS** | 2x native stage; matched native-vs-crop comparison; H4 complete |
| **C. Hybrid integration** | **PASS** | H3/H4 vector actors over Blender RGB; H2 vector + raster plate |
| **D. Spatial composition** | **PASS (bounded)** | ground line 562, authored contact shadows, door-frame occlusion mask, depth pass |
| **E. Matched comparison** | **PASS (bounded)** | H1 same pose/actor/terminal/framing; H0 vs H4 not matched because direction/art differ |
| **F. Motion** | **PARTIAL** | braced 34 px retreat remains root translation; precise limitation recorded |
| **G. Director** | **PASS** | held-out 3/3 supported accepted, 6/6 invalid rejected; no silent substitution |
| **H. Artistic synthesis** | **NOT_EVALUATED** | no new inference; exact blocker recorded |
| **I. Complete film** | **PASS** | 30 s audiovisual H4, media-probed |
| **J. Evaluation** | **PARTIAL** | technical evidence + blind package; no observer |
| **K. Reliability** | **PASS** | clean H4 rebuild + 453 tests |

**Artistic quality: NOT QUALIFIED. Audience preference: NOT_EVALUATED.**
**Physical contact, natural gait and lip-sync remain unclaimed.**

## 4. What improved

- Actors, terminal and background are evaluated at 2x; close-ups are visibly
  sharper than the accepted raster crops.
- The Blender lab adds perspective, wall/floor lighting, shadows and spatial
  separation that the flat vector plate lacked.
- Dialogue coverage uses native close-ups and reaction framing.
- Authored contact shadows and a door-frame occlusion mask reduce the
  pasted-on look.
- H4 preserves exact dialogue, autonomous terminal causality and both actors.
- The director action resolver was tested on held-out valid/invalid
  instructions, not only the known five warnings.

## 5. Remaining defects

- Vector actors are still planar cutouts; no true 3D orientation, fingers or
  cloth.
- The 2D actors do not receive Blender light/shadows physically; contact
  shadows are authored ellipses.
- The Blender room is simple primitives, not a detailed art-directed set.
- Foreground occlusion is one authored door-frame mask, not full collision.
- The retreat is not contact-constrained reverse stepping.
- Close-up crops can reveal cutout seams and flat faces.
- H5 generative synthesis was not run; no protected-region test exists.
- No parallax experiment was executed; camera motion is 2D push-in/native crop.
- Human preference and artistic quality remain unmeasured.

## 6. Resource summary

Blender plate: ~41.5 s RGB, 1.96 s depth, 0.72 s mask. H4 initial build 645.06 s;
close-up repair/project 262.66 s; clean rebuild 542.11 s. H2/H3 are short
experiments. No model cost. Full suite ~? (recorded in RESOURCE-PROFILE).

## 7. Recommendation

Accept VS-07 as a **real hybrid production** with a native camera path and
Blender integration, not as an artistic qualification. The next investment
should be a more art-directed persistent environment, proper actor-ground
shadow integration and broader coverage—before full-frame generative synthesis.
Do not start VS-08 or VH-10 automatically.
