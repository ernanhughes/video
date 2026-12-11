# VS-06 — Proposal: complete vector production and comparison

Status: **PROPOSED — NOT STARTED.** No VS-06 code, asset, render or model run
was produced in the VS-05 branch.

## 1. Objective

Produce one complete short scene (20–30 s) through the accepted vector pipeline
and compare it with the existing ANIME/Blender actor and a raster baseline. The
question is not “can the vector actor move?” — VS-05 answered that — but “does a
complete vector production hold up in narrative, staging and cost, and where
does it still lose to the other representations?”

## 2. Why this scope

VS-05 leaves four production questions unresolved:

1. The side-step gait is contact-consistent but not a natural walk.
2. Screen contact is geometric, not a finger/pressure model.
3. Staging overlaps the actor, terminal and environment desk.
4. Emotional clarity has not been observer-tested.

More rig infrastructure will not answer these. A complete scene with a fixed
shot list will expose which deficiencies matter and which are invisible at
delivery scale.

## 3. Proposed scene

Same script for every representation:

- one lab interior, one engineer, one floor terminal;
- three shots: approach → reach/contact → reaction;
- one spoken line from the committed SAPI line (or a licensed neutral line);
- 24 s target, 1280×720, 30 fps, audio;
- fixed camera list, fixed durations, fixed captions.

Representations:

| Track | Source |
|---|---|
| Vector | VS-05 rig, IK, contact gate and performance code |
| Blender/ANIME | existing accepted ANIME actor and motion work |
| Raster baseline | existing raster pipeline/artwork, same shot list |

No new checkpoint download, paid inference, Ollama or VH-10 work is authorised
by this proposal. Any model experiment needs a separate cost/approval note.

## 4. Work packages

1. **Production integration** — move the VS-05 actor into the canonical
   `VideoProject` shot list without changing the accepted contracts; keep the
   VS-05 baseline immutable.
2. **Comparative render** — render the same script through the vector,
   Blender/ANIME and raster tracks; preserve all inputs and receipts.
3. **Deficiency triage** — measure the four VS-05 gaps at delivery scale:
   gait readability, contact plausibility, staging overlap, expression clarity.
4. **Evaluation** — blind side-by-side with an explicit, documented protocol;
   if no independent observer is available, report `NOT_EVALUATED` rather than
   inventing a score.
5. **Reliability** — clean-clone rebuild of the vector track, hash comparison,
   full regression.

## 5. Acceptance gates

| Gate | Requirement |
|---|---|
| **VS-06A** Script/contract | One canonical `VideoProject`; shot list and durations identical across tracks |
| **VS-06B** Vector production | 20–30 s vector film with audio, validated project, reproducible render |
| **VS-06C** Comparison | Side-by-side and per-track evidence at identical durations; no hidden rescaling |
| **VS-06D** Deficiency report | Each VS-05 gap classified as fixed, acceptable at delivery scale, or blocking |
| **VS-06E** Reliability | Clean-clone rebuild + full tests for the vector track |
| **VS-06F** Evaluation | Observer protocol executed, or `NOT_EVALUATED` stated plainly |

## 6. Out of scope

- new generative model qualification;
- a new character/rig abstraction;
- replacing `VideoProject`, `CharacterRef`, `PoseTrack`, `WorldBlock` or
  `WorldState`;
- physical simulation, finger rigs or production-grade cloth;
- VH-10 work.

## 7. Risks

- **Scale mismatch:** VS-05 stages the actor much larger than VS-04; the
  comparison must normalise camera scale or disclose it.
- **Gait credibility:** the side-step may fail at 24 s even though it passes
  endpoint contact metrics.
- **Staging collision:** the terminal/desk overlap may dominate the frame.
- **Observer availability:** without an independent viewer, emotional claims
  remain authored-only.

## 8. Decision requested

Approve VS-06 as a **comparative production stage** with the scope above, or
defer it until the VS-05 gait/staging deficiencies are repaired in a smaller
VS-05R. Do not auto-start either path.
