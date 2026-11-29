# VIDEO-ANIME-04 — Persistent Worlds, Props, Spatial Semantics and Interactions

**Decision: GO to ANIME-05** (see `15-decision.md`). No commit, no push performed.
**Budget: $0.** No paid inference, no Unreal, no new engine.

## What was demonstrated

Aria now acts inside a persistent, reusable room assembled from professional CC0 assets, with deterministic object state, rigid prop attachment, a staged pick-up/release sequence, a bounded IK foot-contact correction, and a 3-shot continuity chain integrated into the existing VideoProject pipeline.

| Experiment | Result |
| ---------- | ------ |
| E01 External environment assembly | **PASS** — cafe@v1 from 8 Kenney CC0 GLBs + 2 owned fixtures, establishing shot |
| E02 Character integration | **PASS** — walk anim in room, no penetration, ground-aligned |
| E03 Contact correction (IK) | **PASS (bounded)** — slide 0.36→0.007 m, ROM preserved, FK retained |
| E04 Prop attachment | **PASS** — cup follows hand; rigid hold, not natural grasp |
| E05 Pick-up and release | **PASS** — 6-step staged sequence, state-logged |
| E06 Independence (book swap, dusk) | **PASS** — same structure, different prop/lighting |
| E07 Cinematic continuity (3 shots) | **PASS** — deterministic boundary checks + integration render |
| E08 Negatives | **PASS** — 14 seeded-failure checks green |
| E09 Replay + economics | **PASS** — recorded below |

## Map

1. `01-baseline.md` — verification (51→72 tests, versions, pytest-harness note)
2. `02-asset-report.md` — acquisition, licensing, hashes, fallbacks
3. `03-environment-spec.md` — cafe@v1 representation
4. `04-contracts.md` — object/interaction contracts
5. `05-spatial-semantics.md` — anchors, relationships, scene graph position
6. `06-contact-ik.md` — IK investigation
7. `07-implementation.md` — record + debug history
8. `08-results.md` — per-experiment measurements
9. `09-visual-evidence.md` — evidence references
10. `10-continuity.md` — continuity validation report
11. `11-reproducibility.md` — replay + determinism
12. `12-economics.md` — costs
13. `13-regression.md` — test results
14. `14-limitations.md` — honest limits
15. `15-decision.md` — GO to ANIME-05

Evidence in `evidence/`. Ledger: `../VIDEO-ANIME-LEDGER.md` (4 of 8).
