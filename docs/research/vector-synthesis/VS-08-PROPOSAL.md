# VS-08 — Proposal: intelligent diagnosis and correction

Status: **PROPOSED — NOT STARTED.** VS-07 does not auto-commence VS-08.

## 1. What VS-07 established

- A complete hybrid film is possible with vector actors over a Blender lab,
  native 2× close-ups, authored shadows and door occlusion.
- Native camera detail is measurable (edge variance 371.59 vs 190.28).
- Hybrid integration improves atmosphere but does not fix planar cutout
  geometry.
- The retreat remains root translation, not reverse foot IK.
- H5 generative synthesis was not evaluated.
- No human preference exists.

## 2. Objective

Build a bounded diagnosis/correction loop over the retained production
candidates:

1. detect visible defects automatically or semi-automatically;
2. identify the responsible component (artwork, rig, motion, camera,
   compositing, director);
3. propose one bounded correction per defect;
4. render a candidate and compare against the accepted film;
5. reject corrections that damage protected information.

## 3. Work packages

1. **Defect taxonomy** — reuse `defects.json` fields; add frame intervals and
   component labels.
2. **Native inspection** — use the native 2× stage to inspect seams, masks,
   shadows and text, rather than judging compressed 1280 output.
3. **Correction candidates** — at most three:
   - reverse contact stepping / support phase for the retreat;
   - actor-ground shadow integration using masks/foot positions;
   - improved close-up coverage or a Blender prop refinement.
4. **Protected-information checks** — actor identity, terminal text, anchors,
   occlusion, dialogue.
5. **Human review** — if an observer is available; otherwise
   `NOT_EVALUATED`.

## 4. Acceptance gates

| Gate | Requirement |
|---|---|
| **VS-08A** Diagnosis | At least three defects with frame evidence and component attribution |
| **VS-08B** Bounded corrections | ≤3 corrections; full before/after films retained |
| **VS-08C** Protected information | Identity/text/anchor/occlusion checks pass or correction rejected |
| **VS-08D** Motion | Reverse stepping measured or exact limitation retained |
| **VS-08E** Hybrid quality | At least one correction improves integration, not just pixels |
| **VS-08F** Evaluation | Human review or explicit NOT_EVALUATED |
| **VS-08G** Reliability | Clean rebuild and green suite |

## 5. Out of scope

- new model training;
- wholesale generative video;
- VH-10;
- new character/world/timeline abstractions;
- claims of artistic superiority without observers.

## 6. Recommendation

Prioritise the retreat/support phase and actor-ground shadow integration before
another generative synthesis experiment. The next stage should correct actual
visible defects, not add another representation.
