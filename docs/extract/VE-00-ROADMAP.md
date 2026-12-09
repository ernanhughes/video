# VE-00 — Roadmap (VE-01..VE-08 mapped to VH-00..VH-15)

Dependencies: a VE stage may start when its inputs are available as fixtures/contracts; it may NOT claim production readiness until its VH counterpart (where mapped) accepts. Safe parallelism noted per stage. Test policy: focused short suites + `--durations=10`; no long/model/integration by default.

| VE | Spec | Inputs | Maps to VH | Safe parallel with | Acceptance |
|---|---|---|---|---|---|
| VE-01 | Export v1.0 + planning port (compile splitter, beat→shot compiler, translation mapping, camera presets; Elatha/heuristics quarantined) | VE-00 docs; manuscript_ir/story_state/KG fixtures | VH-04 (scene intelligence), VH-09 (book-to-film compiler) | VE-02 (contract tooling) | Recipe-driven ShotManifests from 3+ book fixtures; equivalence tests green; no Writer imports |
| VE-02 | Conditioning port (LiVER proxy + conditioner; painting profiles/compare/dry-run) | VE-00; providers contract | VH-05 (geometry/conditioning), VH-06 (visual synthesis) | VE-01, VE-03 | Proxy/conditioner/style fixtures → provider conditioning dicts; dry-run manifests inspected |
| VE-03 | State + continuity (WorldBlock interchange; initial/final state; continuity_requirements; teleport/attachment rules) | VE-01 export; cinematic.WorldState | VH-04 (worlds), VH-07 (temporal coherence) | VE-02 | Cross-shot teleport/pickup/release tests; multi-shot world continuity artifact |
| VE-04 | Assembly port (packages/layout/animatic ordering; speech manifest + timeline builder; pyttsx3 provider registration) | VE-01..VE-03 | VH-08 (audio), VH-10 (studio) | VE-05 | One end-to-end assembly (ffmpeg) + manifest/timeline round-trip; TTS registered w/ availability≠qualification |
| VE-05 | Backend adapters (Blender governed execution; ComfyUI provider; budget/receipts/cooldown) | VE-01..VE-04; VH-02 spec | VH-02 (Jeveration integration pattern), VH-05 | VE-04 | Real-backend renders behind `VIDEO_ALLOW_GENERATIVE=1` only; receipts + cooldown verified; Blender pin recorded |
| VE-06 | Evaluation loop (evaluators + Shot Arena + Scene MRI + repair; NO unwired-thinking port) | VE-04/VE-05 artifacts | VH-12 (qualification), VH-13 (correction) | VE-05 | PASS/FAIL/NOT_EVALUATED loop with arena/MRI fixtures; no guessing; calibration cautions honored |
| VE-07 | Persistence migration (film/production/world_state → Video stores; backup/validate/rollback) | VE-01..VE-05 | VH-10, VH-14 (learning datasets) | — (serial, last) | Row-count + hash parity; rollback drill; single owner recorded |
| VE-08 | Learning + release (preference datasets: Director Taste/Visual Preference; decision lineage; docs; versioned removal of legacy paths) | VE-06/VE-07 | VH-14, VH-15 (compression — experiments only) | — | Preference dataset exported; lineage→receipts; legacy removal behind acceptance + one-release observe |

## VH ledger cross-reference (status at audit time)
VH-00 baseline PASS (119 passed, ffmpeg probe-verified). VH-01 registry PASS. VH-02 specified, not started. VH-03..VH-15 not started (VH-04 scene intelligence, VH-05 geometry, VH-06 synthesis, VH-07 temporal, VH-08 audio, VH-09 compiler, VH-10 studio, VH-11 30–60s benchmark film, VH-12 qualification, VH-13 correction, VH-14 learning, VH-15 compression). VE stages feed these; none starts an unaccepted foundation (per ROADMAP stop-line rule).

## Parallelism summary
- Wave 1 (now): VE-01 + VE-02 (fixtures/contracts only, no backends).
- Wave 2: VE-03 + VE-04 (needs Wave 1 fixtures).
- Wave 3: VE-05 + VE-06 (needs real-backend authorization + Wave 2 artifacts).
- Wave 4 (serial): VE-07 → VE-08 (migration + release gates).
