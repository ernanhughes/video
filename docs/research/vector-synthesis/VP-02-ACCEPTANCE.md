# VP-02R — Production closure and acceptance

Recorded 2026-12-13. Scope: `vp-02-third-production` at `8380176`, based on
`main` at `7b997fd`.

## 1. Verdict

**ACCEPTED_WITH_QUALIFICATIONS.** All 22 scoped acceptance checks pass. The
production is suitable for integration as the third accepted narrative
baseline. It is **not** artistically qualified: no independent human observer
has assessed it, and full-body contact, lip-sync and continuous 3D orientation
remain unsupported.

This is a production-owner self-acceptance, not an independent review.
Independent artistic and audience assessment: **NOT_EVALUATED**.

## 2. What was verified

| Area | Result |
|---|---|
| Branch ancestry and scope | One commit on `main@7b997fd`; 244 files, all production evidence, docs, tools, tests, plus one scoped compiler fix |
| Source provenance | *LATENT* by Ernan Hughes, pinned commit `aadc5ff5…`, excerpt SHA-256 `f642e773…` |
| Dialogue | 13 lines, verbatim performance text, speaker order preserved |
| Runtime | 74.0 s, inside the 60–90 s requirement |
| Film media | H.264/AAC, 1280×720, 24 fps, 2,147,785 bytes |
| Actors and views | Patrick and Sheila; 6 views; all rigs validate |
| Environment | New 2560×1440 kitchen, foreground mask, persistent asset digests |
| Compiler | 18 shots, 81.647 s, actual dialogue audio, scene-batched render |
| Director | One free Mimo call, 114.94 s, valid JSON, 12 shots, 74.0 s, no unsupported requests, 4 authored substitutions |
| Interaction | 5 world-state transitions; envelope final surface `fridge`; pen final holder `sheila` |
| Candidates | Initial and corrected films retained and distinct |
| Corrections | F-01 s11 insert, F-02 s12 composition; only s11/s12 rerendered |
| Protected information | PASS, 12/12 |
| Recomposition | BYTE_IDENTICAL to selected film |
| Selected shot rerenders | CONTENT_IDENTICAL, SSIM 1.0, source PNGs identical |
| Compiler rebuild | BYTE_IDENTICAL |
| Regression | 516 passed (504 at VM-01; 12 new VP-02/renderer tests) |
| Permanent baselines | VP-01 `7ce83c0c…` and Awakening `424654a4…` unchanged |

Machine-readable evidence: `productions/vp-02/acceptance.json`.

## 3. Branch scope

`main...vp-02-third-production` contains one commit and 244 changed files.
Expected production, documentation, tools and tests account for the change.
The only shared runtime change is the caption fix in
`src/video_runtime/ffmpeg_renderer.py`, which replaces inline `drawtext` text
with a UTF-8 `textfile=` so apostrophes, colons and long captions render
correctly. It is covered by two renderer tests. `.gitignore` only unignores
the retained VP-02 media. No unrelated production or baseline artifact was
modified.

## 4. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| VP-02A Independent literary source | **PASS** | *LATENT*, pinned commit, different book from VP-01 |
| VP-02B Narrative fidelity | **PASS** | 13 verbatim lines, order and speaker preserved; omissions recorded |
| VP-02C New actors and views | **PASS** | 2 actors, 6 validated views |
| VP-02D New environment | **PASS** | 2560×1440 kitchen plus foreground mask |
| VP-02E Generic compiler animatic | **PASS** | 18 shots, 81.647 s, actual dialogue audio |
| VP-02F Expanded cinematic direction | **PASS** | Rear-view OTS, close-ups, insert, `restage_cut` |
| VP-02G Meaningful interaction | **PASS with qualification** | Visible pen/envelope insert; not full-body hand IK |
| VP-02H Complete film | **PASS** | 74.0 s, 1280×720, 24 fps, audio |
| VP-02I Capability transfer | **PASS with limits** | 0 new general capabilities; 2 scene-specific implementations |
| VP-02J Bounded diagnosis/correction | **PASS** | 2 findings corrected; initial retained |
| VP-02K Permanent regression | **PASS** | VP-01 and Awakening unchanged; 516 tests |
| VP-02L Clean reconstruction | **PASS with qualification** | Recomposition byte-identical; selected rerenders content-identical |
| VP-02M Artistic assessment | **NOT_EVALUATED** | No human observer; blind package retained |

## 5. Retained media

| Artifact | SHA-256 |
|---|---|
| `film-corrected.mp4` (selected) | `4a7853003c07e629fed4702bc7a28fa93d97deec595532bbbcc64b5200088ae5` |
| `film-initial.mp4` | `8d13ca2df9ba1cc6335ece120058193ee7113174c323804c51dbb25af648ae39` |
| `film-recomposition.mp4` | same as selected |
| `compiled/film-panel.mp4` | `d83c6af6e34606caac8fc2049074eaf1e4ebf42f296a73012f48211889e39572` |
| `shots/corrected/s11.mp4` | `a2cb3ab3281d4f72f11cd81582986b0ee59af0025f33c85d13dd6924760677e7` |
| `shots/corrected/s12.mp4` | `ab8f4ea77fc67c917c041a49ff6345713f20f8c26468c3721693b8afa4ca1338` |

Frame inspection was performed on the contact sheet and the initial/corrected
insert and fridge stills. This establishes that the media decode and contain
the intended compositions; it does not establish perceived quality.

## 6. Qualifications and known limits

- The s11 pen insert uses stylised hand shapes, not full-body hand IK or
  physical contact.
- The s12 over-shoulder shot remains a layered 2D composition.
- Alternate views are discrete 2D views, not continuous 3D rotation.
- True lateral stepping is unsupported; s10 uses `restage_cut`.
- No lip-sync, deformable face, cloth/hair simulation or physical collision.
- Selected shot MP4 rerenders are SSIM 1.0 content-identical, not
  byte-identical; the encoded film recomposes byte-identically.
- No human has assessed the film. Artistic quality is **NOT_QUALIFIED** and
  audience preference is **NOT_EVALUATED**.
- Independent held-out qualification was not performed; VI-01A remains
  closed with limitation.

## 7. Merge decision

Merge `vp-02-third-production` into `main` as the third accepted narrative
baseline, carrying the qualifications above. After merge, `main` becomes the
Phase 04 integration baseline. Do not represent VP-02 as artistically
qualified, and do not use VP-02 evidence to claim general cinematic quality.
