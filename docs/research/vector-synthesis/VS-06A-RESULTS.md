# VS-06A — Production quality and director execution

Recorded 2026-12-13. Branch `vs-06a-production-quality`, based on accepted
VS-06 (merged at `2cf7704`). Six complete candidate films, one model-directed
film, a director closure, comparison media and a blind review package.

Canonical regression: **445 passed, 0 failed, 0 skipped** (437 at VS-06).
No new model inference was used for the candidates; the retained free-model
proposal was completed with typed actions and executed deterministically.

## 1. Candidate films

All are approximately 30 s, 1280×720, 30 fps, audio, retained under
`productions/awakening-vector-v1a/candidates/`.

| Candidate | Change | Duration | SHA-256 (short) |
|---|---|---|---|
| V1 | Accepted VS-06 | 30.0 s | `d8c3c40a…56216a` |
| V2 | Cinematic direction: s4/s6 re-coverage | 30.0 s | `a327a8b7…8c763c` |
| V3 | Performance: acting, gaze, gestures, braced retreat | 30.0 s | `a0a8ab3c…d936` |
| V4 | Art/compositing: grade, bloom, vignette, glow | 30.0 s | `335f42fa…57449f` |
| V5 | Combined: V3 + direction + art | 30.0 s | `81e62616…1fb1dd` |
| V6 | Model-directed: typed actions, model recipes, pauses | 30.0 s | `51129050…85ae4` |

V2 direction keeps the accepted audio. V3 uses comparable framing and actor
scale. V4 keeps framing/motion. V5 combines V3 footage with the V2 cut plan and
the V4 grade. V6 executes the retained model proposal.

Inspect: `productions/awakening-vector-v1a/reports/report.html`  
Contact sheet: `reports/candidate-contact-sheet.png`  
Blind package: `review/review.html` (status **NOT_EVALUATED**).

## 2. Director closure

The retained `opencode/seaglass-alpha-free` proposal previously produced five
`motion_without_source_action` warnings. VS-06A mapped its motion fields to
existing `ActionDirective` records:

| Beat | Model motion | Typed action |
|---|---|---|
| beat-2 | walk | walk, theo |
| beat-3 | walk | walk, theo |
| beat-4 | turn | turn, maya → theo |
| beat-5 | look | look, maya → terminal |
| beat-6 | reaction | reaction, theo → maya |

Result: **0 warnings, 5/5 actions resolved, coverage 1.0**. The model's five
cameras/static choices, seven performance recipes, and four pauses are executed
in V6. Pauses shift internal dialogue/terminal timing, not the 30 s total.
Authored software substitutions (walk trajectories, ActionDirective mapping)
are recorded and not credited to the model.

V6 is a complete model-directed film, not stills. It removes Maya's contact in
s1 because the model chose attentive listening for beat 1; the model did not
request a press. This is a direction difference, not a hidden authored action.

## 3. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **A. Evidence retention corrected** | **PARTIAL** | V1–V6 complete films, proposals, specs and hashes retained; the missing pre-correction VS-06 film cannot be reconstructed and is documented |
| **B. Director warnings diagnosed** | **PASS** | five warnings traced to missing typed-action translation; 5/5 resolved; 0 warnings |
| **C. Full model-directed production** | **PASS** | V6 complete 30 s audiovisual film; 7/7 cameras, 7/7 recipes, 5/5 actions, 4/4 pauses executed |
| **D. Direction candidate** | **PASS (technical)** | V2, same audio, 10 sub-shots (6 s4 + 4 s6) instead of one each |
| **E. Performance candidate** | **PASS (technical)** | V3, trace: 178 expression frames and 720 gaze frames changed; braced retreat |
| **F. Art-direction candidate** | **PASS (compositing only)** | V4 grade/bloom/vignette/glow; no new drawn artwork |
| **G. Combined film** | **PASS** | V5, 30 s, rebuilt byte-identically |
| **H. Independent assessment** | **NOT_EVALUATED** | blind package prepared, no observer available |
| **I. Component attribution** | **PARTIAL** | technical deltas measured; perceptual preference not measured |
| **J. Rebuild and regression** | **PASS** | V3/V5 clean rebuild PASS; 445 tests |

**Artistic quality: NOT QUALIFIED. Human preference: NOT_EVALUATED.**
**Physical contact: NOT GRANTED. Natural gait: NOT GRANTED. Full lip-sync:
NOT CLAIMED.**

## 4. Technical attribution

| Candidate | Mean absolute pixel delta vs V1 (10 samples) | Non-visual evidence |
|---|---|---|
| V2 direction | 9.498 | 10 sub-shots (6 s4 + 4 s6); same audio |
| V3 performance | 1.207 | 178 expression frames, 720 gaze frames, 9 mouth frames changed |
| V4 art | 5.911 | same framing; grade/overlay only |
| V5 combined | 13.724 | V3 + direction + art |
| V6 model | 1.991 | 685 expression, 720 gaze, 222 mouth frames changed; 0 warnings |

These are technical differences, not preference scores. V3's low pixel delta
shows that acting changes can be visually subtle even when channel traces
change substantially. V2's high delta shows direction has the largest visible
impact of the isolated candidates.

## 5. What improved / what did not

Improved:

- the director proposal is now fully executable at the typed-action level;
- V6 is an actual complete model-directed film;
- s4/s6 have coverage and reaction cuts in V2/V5;
- performance channels are more active and the retreat has a visible braced
  step;
- art candidate has stronger atmosphere and hierarchy;
- every candidate is retained with a hash and comparison.

Did not improve / not claimed:

- cutout geometry, fingers, cloth, true body turn;
- physical contact or collision;
- natural walking;
- lip-sync;
- independent quality or audience preference;
- direction of the **visual** model beyond the retained proposal; no new model
  call was necessary.

## 6. Resource measurements

Candidate build times (last measured): V2 80.24 s, V3 238.42 s, V4 131.58 s,
V5 179.76 s, V6 178.24 s. Clean V5 rebuild: 326.26 s. Director proposal
execution was 84.13 s in VS-06; no new inference in VS-06A. Full suite: 445
tests, ~75 s.

Model cost: free route, no billed amount reported; tokens unknown. No new
checkpoint downloads, no paid inference, no Ollama.

## 7. Recommendation

The largest isolated visible change came from **direction**, not from more
character technology. The performance candidate is technically different but
subtle; the art candidate improves atmosphere without solving cutout flatness.
The next production investment should be coverage/staging plus a native
high-resolution camera path (not 2D upscale), with hybrid art synthesis after a
matched comparison. Do not start VS-07 or VH-10 automatically.
