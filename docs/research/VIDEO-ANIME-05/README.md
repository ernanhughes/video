# VIDEO-ANIME-05 — Comparative Production Qualification

**Decision: GO to ANIME-06** (see `18-decision.md`). No commit, no push.
**Budget: $0.** All local; heaviest downloads ~60 GB one-time.

## Verdicts

| Arm | Result | One line |
| --- | ------ | -------- |
| A direct (AnimateDiff) | NOT QUALIFIED | 0/7 beats; fast but unusable for directed narrative |
| B structured 3D | QUALIFIED | control/continuity winner; prototype ceiling |
| C1 plain V2V | QUALIFIED WITH LIMITATIONS | transfers composition/motion; drops interaction |
| C2 masked | QUALIFIED WITH LIMITATIONS | bg pixel-stable; upgrade clean except reach shots |
| D billboard 2D | QUALIFIED WITH LIMITATIONS (exploratory) | identity + cheapest; acting/props unproven |

Original hypothesis: **supported with a boundary** — structure wins control/continuity/revision; finish (C2) restores the look while keeping the structure. The router, not any single arm, is the production answer.

## Map

01 baseline · 02 tech matrix · 03 protocol (+03b steps amendment, +03c Arm-A amendment) · 04 rubric · 05 structured baseline (+05b 05B gap) · 06 direct generation · 07 conditioning exports · 08 hybrid (+08b throughput narrative, +08c fp16 fix) · 09 exploratory 2D · 10 revisions · 11 reproducibility · 12 agreement (+12b agent scores) · 13 economics · 14 regression · 15 negatives · 16 limitations · 17 architecture · 18 decision.

Evidence in `evidence/` (22 files: candidate sheets, revision sheets, VLM scores JSON).

Open inputs for the next stage: human preference judgments; stronger VLM judge or deterministic gates; 20-step vs quality tradeoff on C; sitting/speech still unimplemented.
