# VE-00 — Migration Plan (strangler, wrappers, no dual permanent owners)

Principles: inventory → baseline tests → target in Video → equivalence → redirect via boundary → verify both → observe → remove only on acceptance. Persistence migration needs backup/validation/rollback. No direct cross-repo imports, no circular deps, no second incompatible abstraction (ShotManifest, WorldState/WorldBlock, Catalogue/recipes, Provider contracts, Registry identity/qualification are the anchors).

## Phase 0 — baselines (no migration)
1. Record focused short-suite baselines for touched domains + neighbours (`pytest --durations=10`; pytest.ini excludes integration/slow/model/long by default). Never run long/model/integration by default.
2. Freeze catalog-claim corrections: film "fail at init" → "fail at first render"; world "heavy imports at construction" → "lazy imports inside `__init__`"; thinking scoring → "not registered (RuntimeError)".
3. Stand up Narrative Export v1 reader in Video (JSON fixtures only; no Writer imports).

## Phase 1 — leaves first (low risk)
- **LiVER proxy + conditioner** → Video conditioning builder (VH-05). Wrapper: `build_proxy_only` fixture → Video builder equivalence test. Backend dispatch replaced by Provider routing. Remove Writer dep on acceptance.
- **Painting profiles/compare/dry-run + hierarchy** → Video style layer (VH-06). Wrapper: style JSON round-trip test. Strategies re-targeted to style tasks; strategy bodies audited first.
- **Camera presets + translation mapping + beat→shot compiler + deterministic compile splitter** → Video planning (VH-04/VH-09). Wrapper: recipe-driven `materialize()` producing ShotManifests; Elatha seed dropped; keyword heuristics quarantined behind tests or dropped.

## Phase 2 — bridges (medium risk, persistence involved)
- **Scene→film sync / materialize / packages / layout / animatic ordering** → Video film-assembly (VH-08..VH-10). Each needs: backup of `memory.film`/`memory.production`/layout JSONs, schema mapping (Writer DTO → ShotManifest/WorldBlock/receipts), validation (row counts, hash spot-checks, render one package end-to-end), rollback (restore backup + flip wrapper back). Only one owner after acceptance: Video assembly; Writer tables become read-only history or are archived per retention policy.
- **Asset storage** → converge on Video library + receipts. Wrapper: receipt bridge (Writer asset row → Video receipt) during transition.
- **Speech manifest + timeline builder + pyttsx3 provider** → Video audio (VH-08) behind Provider contracts. Manifest format versioned; TTS provider registered in harness registry with availability/qualification split.
- **World builders/guidance/adapter/evaluation** → converge on `WorldBlock` interchange (VH-04). Writer builders become adapter source; evaluation merges into Video evaluators.

## Phase 3 — execution backends (high risk, last)
- **Blender runner** → Video governed execution. Replace hardcoded 300s with `ResourceBudget`; add atomic publish, containment, receipts, cooldown (copy `video_models/execution.py` semantics). Keep payload-builder math; drop `run_scene.py` coupling where Video sidecar differs.
- **ComfyUI path** → one `Provider` (VH-02 pattern: isolated adapter, argv-only, timeout, receipts). Lazyise client; validate workflows at registration, not per-render.
- **Thinking loop** → Video evaluator-driven loop (VH-12/13). No port of unwired services. ECK kernel reuse only as a separately qualified step with its own acceptance gate.

## Wrappers (temporary, each with removal criterion)
| Wrapper | Direction | Removal criterion |
|---|---|---|
| Narrative Export v1 reader | Writer JSON → Video planning | Export schema accepted + 3+ book fixtures round-trip |
| Provider shim (comfyui/pyttsx3/blender) | Video request → legacy backend | Harness-registered adapter independently qualified |
| Receipt bridge | Writer asset/lineage row → Video receipt | Receipt parity test + backup validated |
| Layout/pack translator | Writer layout/package → Video assembly | One end-to-end film assembled + evaluated in Video |

## Dual-owner ban
During transition a capability may have a Writer implementation + Video target behind a wrapper, but exactly one is authoritative for new work. New features go to the target. The legacy path is frozen except for critical fixes. Removal requires: equivalence tests green, artifact inspected, backup validated, acceptance recorded (VH-style verdict). Observe one release before deleting legacy code.

## Test policy (binding)
Focused short suites for touched domain + neighbours; `--durations=10`; mark anything >2s `long`; never run long/model/integration by default; `test_capability_resolution_corpus` (~2 min) never a smoke test; full suite only for release/acceptance gates.

## Blockers register
- ComfyUI availability + workflow inventory + checkpoint licensing (VH-02 follow-ups).
- Blender version pin (Video `.tools/blender-4.5.16` vs Writer default 5.1 path) — pin per recipe.
- Persistence mapping sign-off (film/production/world_state → Video stores).
- TTS voice licensing for VH-08.
- `VIDEO_ALLOW_GENERATIVE=1` authorization for any real inference (default OFF).
