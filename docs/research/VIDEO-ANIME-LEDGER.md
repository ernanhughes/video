# VIDEO-ANIME Programme Ledger

Independent hypotheses, tracked separately so a failure in one does not taint the others. Status is evidence-backed only.

| Stage | Hypothesis | Status | Evidence |
| ----- | ---------- | ------ | -------- |
| ANIME-01 | Structured animation (persistent assets + deterministic render + selective generation) improves consistency/control/economics vs pure generation | **CONDITIONAL GO** (dossier) | `VIDEO-ANIME-01/` |
| ANIME-02 | Our software can programmatically control a persistent character headlessly on the RTX 2060 | **GO** | `VIDEO-ANIME-02/` — puppet, 4 shots, integration, replay, 35 tests |
| ANIME-03 | Video-extracted motion drives the puppet (MediaPipe baseline; MoCapAnything trial) | **GO** | `VIDEO-ANIME-03/` — 193-frame track, 72f retarget, 4 shots, 51 tests |
| ANIME-04 | Environments, props, attachments, cinematography compose from the same sidecars | **GO** | `VIDEO-ANIME-04/` — cafe@v1, pick-up/release, IK trial, 3-shot continuity, 72 tests |
| ANIME-05 | Comparative production qualification (A/B/C/D + held-out revisions) | **GO** | `VIDEO-ANIME-05/` — A: NQ (0/7); B qualified; C1/C2 qualified w/ limits; D exploratory; 73+ tests |
| ANIME-06 | Evaluation, search and correction under a zero-new-inference budget | **COMPLETE** | `VIDEO-ANIME-06/` — checks qualified, framing defect fixed 0.0→0.0125, search 12/50/200, provider gate default-off, 88 tests |
| ANIME-07 | Reusable production knowledge reduces the cost of a new scene | **COMPLETE** | `VIDEO-ANIME-07/` — catalogue (15), recipes (2), knowledge (5), A/B reuse (−52% literals), guided search (0% unsuitable), versioning demo, 98 tests |
| ANIME-08 | Complete short film from the library | **COMPLETE WITH LIMITATIONS** | `VIDEO-ANIME-08/` — The Forgotten Book, 32 s/9 scenes/720p24, 2 revisions, 106 tests, $0 |

Progress: **8 of 8 stages complete.** Rule: no stage starts without explicit authorization; no commit/push without separate authorization.

Operating constraint carried forward (ANIME-06 amendment): new generative video inference is disabled by default; provider interface accepts replay/simulated evidence only until a fast provider is separately authorized. GPU use is limited to bounded Blender rendering (seconds/minutes).

Ledger qualifications carried forward: visual quality is prototype-grade, not anime-convincing (ANIME-04/05/08); multi-run IK bake variance unmeasured; interactions remain rigid/staged; Kenney assets came via a mirror (strengthen before redistribution); aitest harness intermittently reports zero executed tests (bypass documented, counts verified); 05B narrative needs sitting/speech unimplemented; human preference evidence does not exist; film automation is partial (screenplay/framing authored by hand).
