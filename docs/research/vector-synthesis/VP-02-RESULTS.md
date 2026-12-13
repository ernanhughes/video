# VP-02 — One Good Day

Recorded 2026-12-13. Branch `vp-02-third-production`. Independent 74-second
adaptation from *LATENT* by Ernan Hughes. Canonical regression: **516 passed**
(504 at VM-01 merge; 12 new VP-02/renderer tests).

**Selected corrected film:** `productions/vp-02/film-corrected.mp4`  
SHA-256 `4a7853003c07e629fed4702bc7a28fa93d97deec595532bbbcc64b5200088ae5`
74.0 s, 1280×720, 24 fps, 2,147,785 bytes.

Initial candidate retained: `film-initial.mp4`, SHA-256
`8d13ca2d…f648ae39`, 2,132,040 bytes.

## 1. What was produced

A two-character kitchen scene. Patrick sits alone at the table before dawn.
Sheila enters with the dogs' leads and a paper bag. Their exchange moves from
tired banter to Patrick's plea for one ordinary day. Sheila writes a list on an
old envelope, hands Patrick the pen, and fixes the envelope to the fridge under
a sheep magnet. The scene ends with a single laugh and Sheila looking away.

- 12 shots, 74.0 s, 24 fps.
- 13 retained dialogue lines, 42.247 s of speech.
- Two new actors with front, rear-three-quarter and rear views.
- New persistent 2560×1440 kitchen.
- Visible pen/envelope interaction.
- Rear-view over-the-shoulder compositions in s3 and s12.

## 2. Source

*LATENT* by Ernan Hughes, kitchen “One Good Day” scene. Pinned commit
`aadc5ff59d3d7f28f671a98e4f936c39536a6a6d`; excerpt SHA-256
`f642e773…4c9736`. Retained at `source/latent-kitchen.md`.

The pen handoff is a cinematic adaptation; the source has Sheila write and fix
the envelope. “no saving the world before dinner” is shown on the envelope but
not spoken. Interior monologue, dog business and the canal walk are omitted.

## 3. Capability transfer

| Class | Count |
|---|---:|
| Direct reuse | 10 |
| New configuration | 4 |
| New artwork | 3 |
| New general capabilities | **0** |
| Scene-specific implementation | 2 |
| Unsupported | 5 |

The film reuses the accepted rig, views, walk/step_back, facial channels,
SVG/compositing, compiler, SAPI and VideoProject. It adds no new general
animation framework.

## 4. Compiler

The generic compiler produced an 18-shot, 81.647 s panel animatic with actual
retained dialogue audio. The first render exposed a real caption bug: an
apostrophe in “You're” broke FFmpeg `drawtext` quoting. Text layers now use a
UTF-8 `textfile=`, fixing apostrophes, colons and long captions.

## 5. Director

One free Mimo call returned valid JSON: 12 shots, 74.0 s, no unsupported
actions. Four authored substitutions are recorded: Sheila enters stage-left,
the profile two-shot becomes a front two-shot, s11 is a stylized visible
insert, and s12 uses Patrick's rear foreground.

## 6. Interaction

WorldState records five ownership/placement transitions:

- paper bag → counter;
- envelope → Sheila;
- pen Sheila → Patrick;
- envelope → fridge;
- pen Patrick → Sheila.

The visible s11 insert shows Sheila writing, the pen handoff, Patrick writing
and the return. This is a stylized close-up, not full-body hand IK.

## 7. Diagnosis and correction

Two findings were corrected:

| ID | Finding | Correction |
|---|---|---|
| F-01 | pen read as a long line; hands/handoff unclear | larger hands, short diagonal pen, closer handoff |
| F-02 | Patrick's rear foreground dominated the fridge shot | smaller foreground scale and wider camera |

Initial and corrected candidates are retained.

## 8. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **VP-02A Independent literary source** | **PASS** | *LATENT*, pinned commit, different from Techno Prophet |
| **VP-02B Narrative fidelity** | **PASS** | 13 lines, speaker order, omissions recorded |
| **VP-02C New actors and views** | **PASS** | 2 actors, 6 views, rigs valid |
| **VP-02D New environment** | **PASS** | 2560×1440 kitchen + foreground mask |
| **VP-02E Generic compiler animatic** | **PASS** | 18 shots, 81.647 s, audio |
| **VP-02F Expanded cinematic direction** | **PASS** | rear-view OTS, close-ups, insert, restage |
| **VP-02G Meaningful interaction** | **PASS with qualification** | visible pen/envelope insert; not full-body contact |
| **VP-02H Complete film** | **PASS** | 74.0 s, 1280×720, 24 fps, audio |
| **VP-02I Capability transfer** | **PASS with limits** | 0 new general capabilities; 2 scene-specific |
| **VP-02J Diagnosis/correction** | **PASS** | 2 findings corrected |
| **VP-02K Permanent regression** | **PASS** | VP-01 and Awakening unchanged |
| **VP-02L Clean reconstruction** | **PASS with qualification** | recomposition byte-identical; selected clip rerenders content-identical (SSIM 1.0) |
| **VP-02M Artistic assessment** | **NOT_EVALUATED** | blind package retained |

**Overall: PASS with qualifications.** The film and interaction are actual;
natural acting, full-body contact and audience response are not established.
**Artistic quality: NOT_QUALIFIED. Perceived emotion and human preference:
NOT_EVALUATED.**

## 9. Limits

- The pen insert uses stylized hand shapes, not full-body hand IK.
- No profile view, 3D rotation, lip-sync, deformable face, cloth/hair
  simulation or physical collision.
- True lateral stepping unsupported; s10 is cut-based.
- Selected clip rerenders are SSIM 1.0 but not byte-identical.
- No human observer has assessed the film.
- VP-03, VS-09, VS-10 and VH-10 were not started.
