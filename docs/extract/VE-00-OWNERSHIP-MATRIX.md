# VE-00 — Ownership Matrix

Decision key: RETAIN (stays in Writer, literary/infra) · MIGRATE (move algorithm/logic, re-target contracts) · ADAPT (port behind Video contracts with changes) · SHARE (temporary boundary, converge to one owner) · RETIRE (drop; Video already better) · CONCEPT (idea reuse only, no code port).

Literary canon is non-negotiable: `story_state` canon/threads, `knowledge_graph`, `book`/`codex_manager`, `narrative` graph, `metadata` contracts, `manuscript_ir` spans/hashes, chapter/scene-definition CRUD all RETAIN. Video never mutates canon; it consumes the Narrative Export.

## Scope A

| Capability | Owner today | Proposed owner | Decision | Reason |
|---|---|---|---|---|
| Blender runner + payload + presets + templates | Writer (`writer-external` + blender engine) | Video execution + planning | ADAPT | Keep payload math/preset data; replace runner with governed execution (budget/receipt/cooldown); fix hardcoded 300s. |
| Film orchestration (ComfyUI path, variants, lineage) | Writer film engine + `writer_film` | Video providers + receipts | ADAPT | Route via Provider/budget/router; keep workflow-inject + lineage fields; drop eager construction + Elatha seed. |
| LiVER proxy + conditioner | Writer liver | Video conditioning (VH-05) | MIGRATE | Cleanest candidate; backend dispatch replaced by Provider. Proxy-only path is the template. |
| Painting profiles/compare/dry-run + strategies | Writer painting + `writer_film/painting` | Video style layer (VH-06) | ADAPT | Migrate profile/compare/dry-run + hierarchy; re-target strategies to style tasks; verify strategy bodies first. |
| Thinking score/repair (unwired) + ECK kernel | Writer thinking + `writer_ai.eck` | Video evaluators + VH-12/13 | CONCEPT (+ kernel ADAPT later) | Scoring services are None (RuntimeError). Port the loop pattern only, behind Video evaluator contracts. Kernel reuse is a later, separately qualified step. |

## Scope B (per service)

| Service | Label | Proposed owner | Decision |
|---|---|---|---|
| MarkdownSceneParser, SceneDefinitionService/Aggregate/Generation/Import, validators, autofills | literary | Writer | RETAIN |
| SceneDefinitionExportService | generic-reusable | Both (pattern) | SHARE → Video owns its exporter |
| SceneToFilmTranslationService | narrative→cinematic bridge | Video (mapping) / Writer (source) | ADAPT (mapping migrates; source stays) |
| SceneToFilmSyncService | cinematic | Video | ADAPT (re-target to Video store; no dual-write) |
| SceneMaterializationService | cinematic | Video | ADAPT (materialize export → ShotManifests) |
| SceneProductionPackageService | cinematic | Video film-assembly | ADAPT (needs persistence migration) |
| SceneAnalysisService | cinematic | Video diagnose/plan | ADAPT |
| SceneShotPlanningService + BeatToShotCompiler | cinematic | Video planning | MIGRATE (algorithm) |
| SceneKeyframeGenerationService | cinematic | Video providers | ADAPT |
| AssetService | infra | Video library/receipts | SHARE → converge on Video |
| SceneAnimaticService | cinematic | Video rendering | ADAPT (ordering only; renderer stays Video) |
| BlenderCameraPresetService | cinematic | Video planning | MIGRATE (data + resolver) |
| SceneAggregateToBlenderSceneService | cinematic | Video planning | ADAPT (quarantine keyword heuristics) |
| SceneLayoutService | cinematic | Video assembly | ADAPT (paths/status/gates pattern) |
| Scene-graph delegation | execution/content split | Writer (execution) / Video (events data) | SHARE (data only) |
| World builder/semantic/guidance/adapter/evaluation | cinematic | Video VH-04 (converge on WorldBlock) | SHARE → Video `WorldBlock` interchange |
| Timeline service/tracks/clips | cinematic | Video `models` IR | RETAIN Video IR; ADAPT builder logic only |
| SceneTimelineBuilderService | cinematic | Video | ADAPT |
| SpeechGeneration/Manifest + pyttsx3 provider | cinematic | Video providers (VH-08) | ADAPT |
| SceneDefinitionAggregateService (speech read) | literary | Writer | RETAIN (read via export) |
| Blender readiness validator (define) | cinematic gate | Video pre-render checks | CONCEPT/ADAPT (pattern) |

## Scope C (upstream — all RETAIN in Writer; Video gets read-only export)

`narrative`, `metadata`, `story_state`, `knowledge_graph`, `episode` (excluded except thread context), `manuscript_ir`, `sdd`, `intent`, `compiler`, `text_structure`, `wiki`, `book`/`codex_manager`, literary world canon. No per-domain moves. See VE-00-NARRATIVE-EXPORT-CONTRACT.md.

## Scope D (overlap verdicts)

already-better-in-Video: continuity checks, timeline IR, renderers, provider gating, evaluators, library/recipes, registry/qualification, execution governance. better-in-Writer (algorithm only): shot/beat planning, translation mapping, proxy conditioner, arena/lineage patterns. complementary: ComfyUI path, keyframes, animatic ordering, packages, layout, world builders, speech, painting. duplicate: package vs film-assembly, layout vs receipts (converge, don't duplicate). obsolete: `ContinuityEngine.apply` string filter, keyword environment heuristics (quarantine/drop), Elatha seed, unwired thinking call path. incomplete: painting strategy bodies, speech TTS quality, liver backend path, film failure-path tests. unverified: Writer blender/perf tests, most intelligence engine bodies, production artifacts for liver/painting.

## Scope E (intelligence — all CONCEPT except where noted)

Shot Arena, Shot Evolution, Production Decision Lineage, Director Taste, Visual Preference, Film Watchthrough, Scene MRI, Production Diagnosis, Knowledge Consolidation, Cinematic CBR — concept reuse; generic loop/store/score/select code may be adapted, literary scorers/lenses stay. No wholesale migration.
