# VE-00 — Writer Cinematic Capability Inventory (read-only audit)

Date: 2026-12-09. No Writer source was modified. All claims cite paths + line snippets actually read.
Scope: `C:\Projects\writer` (packages `writer-runtime`, `writer-film`, `writer-external`, `writer-ai`, `writer-core`) vs `C:\Projects\video` (`src/video_runtime`, `src/video_harness`, `src/video_models`, `tools/anime02-08`, `docs/harness`, `docs/research`).

Legend for qualification column (see VE-00-QUALIFICATION.md): S0 source-exists · S1 apparent-implementation · S2 executable (importable/instantiable, deps present) · S3 qualified (automated test + real artifact inspected).

---

## A. Primary extraction candidates

### A1. blender — `BlenderDomainEngine`
- Source files:
  - `packages/writer-runtime/writer_runtime/domains/blender/engine.py` (243 lines, full read)
  - `packages/writer-external/writer_external/blender/services/blender_runner_service.py` (Popen + `timeout_seconds`, poll thread; `__init__` default `timeout_seconds: Optional[int] = 300`, lines 28–45)
  - `packages/writer-external/writer_external/blender/services/{blender_payload_builder,blender_environment_service,blender_preset_loader_service,blender_prop_preset_service,blender_prop_resolution_service,scene_template_service,blender_camera_preset_service,scene_to_blender_scene_service,scene_aggregate_to_blender_scene_service,scene_blender_readiness}.py`
  - `packages/writer-external/writer_external/blender/schemas/blender.py` (`BlenderSceneDTO`, `BlenderActorDTO`, `BlenderCameraDTO`, `BlenderEnvironmentDTO`, `BlenderLightingDTO`, `BlenderPropDTO`, `BlenderReadiness*`)
  - `packages/writer-external/writer_external/blender/scene/**` (builder/actors/camera/environment/animation/render/sound), `scene_pack/**` (loader/translator/builders), `run_scene.py` (subprocess entrypoint), `scene/utils/*`, `debug/*`
- Public API: `render_scene(scene, payload_path, log_path, layout_payload)`, `render_scene_file(path)`, `load_scene_from_json(path)`, `load_template(...)`, `render_template(...)`.
- Internal imports: `writer_external.blender.schemas.blender`, `writer_external.blender.services.*`, `writer_runtime.domains.base_engine.BaseDomainEngine`.
- Runtime registration: domain `blender`; constructed with `runtime.config` (`blender_path`, config root `Path("config/blender").resolve()`, engine lines 40–86). No facade file observed; engine used directly via `runtime.blender`.
- Catalog entry (`capabilities/catalog.py:826-832`): "Drives Blender subprocess rendering jobs for film assets (hardcoded 300s timeout)." Roles ACTUATOR/GENERATOR, deterministic=False. **Verified**: engine line 77 `timeout_seconds=300` hardcoded at call site; runner default is also 300 (runner line 34). No config knob is threaded through — to change it you edit the engine.
- CLI/HTTP/UI callers: none found under `writer_runtime` CLI surface in this sweep (needs follow-up grep of `apps/` / `cli/`); `doctor` domain health-checks blender path + scene template (`domains/doctor/engine.py:226-253`).
- Other runtime callers: `runtime.scene.render_blender_preview_for_scene` → `runtime.blender.render_scene` (`domains/scene/engine.py:303`); `runtime.scene.build_blender_scene_for_scene` builds the DTO; `runtime.speech.preview` → `runtime.scene.render_blender_preview_for_scene` (`domains/speech/engine.py:149`).
- Persistence models/tables: none directly (payload JSON + log + frames on disk under `output_dir`; `layout_payload` persisted via `SceneLayoutService.write_layout_json` / `save_package_manifests`). No ORM table for blender jobs observed.
- Config: `blender_path` (default `"blender"`, TOML override `C:/Program Files/Blender Foundation/Blender 5.1/blender.exe`), `blender_config_path` (`config/blender`), `film_asset_dir`, `scene_template` (`writer_core/config/__init__.py:300-303, 493-499, 539-542`).
- Model deps: none (no provider call; subprocess only).
- External exe deps: Blender executable + `run_scene.py` script path resolved as `packages/writer-external/writer_external/blender/run_scene.py`.
- Tests: Video side has `tests/test_anime02.py` (Blender failure propagation); Writer side: no dedicated `tests/**/test_*blender*.py` found in glob sweep (only film/scene/layout tests listed). Mark as gap.
- Docs: engine docstring (2 lines); `writer-external` scene/README not verified; catalog entry above.
- Production artifacts: rendered frame PNG/JPGs, `blender_command.txt`, payload JSON, render log under output dir (`blender_runner_service.py:74-86`).
- Reverse deps: scene, speech (preview), agent_terminal tool registry (`runtime.scene.preview_blender`, `runtime.scene.get`).
- Circular risk: low. `scene` → `blender` (one direction). `blender` imports only `writer_external` + base engine. No provider imports.
- Import-time deps: light (pydantic DTOs, services). `run_scene.py` is only referenced as a path string, not imported.
- Qualification: S2 (executable if Blender present; Video ANIME-02 already executes Blender 4.5.16 backend). S3 in Video, not in Writer harness.

### A2. film — `FilmDomainEngine` + `writer_film` full package
- Source files:
  - Engine: `packages/writer-runtime/writer_runtime/domains/film/engine.py` (588 lines, full read).
  - `packages/writer-film/writer_film/comfyui/client.py` (`ComfyUIClient(base_url=..., timeout=30)`, `submit_workflow`, `wait_for_completion(... max_wait_seconds=300)`, `download_image`, `extract_first_image_result`).
  - `engine/continuity_engine.py` (`ContinuityEngine.apply(prompt, shot, project) -> str`, 7 lines).
  - `pipeline/film_pipeline.py` (`FilmPipeline.render_scene`, `render_scene_with_motion`).
  - `services/asset_service.py` (`AssetService(memory, asset_root)`; `save_image_asset`/`save_video_asset` mkdir + write + `memory.film.add_asset`).
  - `services/film_service.py` (`FilmService(memory, continuity_engine, workflow_service, comfy_client, asset_service, render_prompt_resolution_service, lineage_service, debug_dir="debug_render")`; `render_shot`, `render_from_prompt`, `render_shot_variants`, `select_variant`, lineage recording, workflow debug dump).
  - `services/film_compile_service.py` (deterministic paragraph/sentence-beat splitter, `compile_scene(scene_id, max_shots=8)`, no LLM).
  - `services/film_lineage_service.py` (`FilmLineageService(memory, sidecar_enabled=True, embed_metadata_enabled=False)`; `record_render_lineage(...)`, workflow hash, asset output resolution).
  - `services/workflow_service.py` (`WorkflowService(workflow_dir, debug_dir="debug_workflows")`; `load_workflow` raises `FileNotFoundError` if missing; `inject_prompt`).
  - `services/{render_prompt_resolution_service,scene_analysis_service,scene_animatic_service,scene_keyframe_generation_service,scene_production_package_service,scene_shot_planning_service,shot_animation_service,workflow_service,film_service,clip_scorer,variant_selection_service,actor_rig_resolver}.py`
  - `services/scene_definition/*` (26 files: `markdown_scene_parser`, `scene_definition_{service,aggregate,generation,import,export,builder,defaults}`, `scene_materialization_service`, `scene_to_film_{translation,sync}`, `scene_timeline_service`, `scene_timeline_builder_service`, `scene_source_{autofill,validation}`, `scene_execution_{draft_generation,pack_validator}`, `scene_intelligence_service`, `scene_beat_{generation,fallback}`, `scene_blocking{,_yaml}`, `scene_performance_yaml_service`, `scene_speech_yaml_service`, `scene_config_schema_validator`, `beat_to_shot_compiler`, `models.py`)
  - `services/{world/*,speech/*,painting/*,liver/*,performance/*}`, `layout/*`, `config/scene_template_{loader,dto}`, `dto/*`, `prompts/prompt_builder.py`, `workflows/workflow_builder.py`
- Public API (engine verbs): `compile_scene`, `render_shot`, `render_from_prompt`, `render_shot_variants`, `select_variant`, `render_scene`, `render_scene_with_motion`, `animate_shot`, `animate_shot_batch`, `build_scene_animatic`, `plan_scene_shots`, `analyze_scene`, `build_scene_production_package`, `generate_scene_keyframes`, `list_{shots,assets_for_shot,generation_jobs_for_shot,scenes,render_variants_for_shot}`, `select_render_variant`, `seed_elatha_demo`, `get_stats`, `render_scene_with_thinking` (delegates scoring/repair to `runtime.thinking`, which is currently unwired — see A5).
- Internal imports: `writer_core.db.schemas.film_results`, `writer_film.*`, `writer_runtime.registry.Runtime`.
- Runtime registration: `domain_factory_specs.create_film_domain` → `FilmDomainEngine` + `FilmDomainFacade` (lines 132–137), via `create_engine_facade_domain`.
- Catalog entry (`catalog.py:1244-1250`): "Orchestrates ComfyUI/Blender film-asset generation; all services constructed eagerly, so missing ComfyUI/asset dirs fail at init." **Partially verified, one correction**: engine `__init__` (lines 58–113) does construct `ContinuityEngine/WorkflowService/ComfyUIClient/AssetService/RenderPromptResolution/FilmService/Compile/Pipeline/Animatic/ShotPlanning/Analysis/ProductionPackage/Keyframe/ShotAnimation` eagerly with no try/except — verified. But constructors themselves do NOT touch the network or filesystem (ComfyUIClient only stores URL; WorkflowService only stores paths; AssetService only stores path). Failure is deferred to first use (`WorkflowService.load_workflow` raises `FileNotFoundError`; `ComfyUIClient.submit_workflow` raises on connection; `AssetService.save_*` mkdir on write). So "fail at init" is overstated; correct to "fail at first render, with construction always succeeding". Also note `seed_elatha_demo` hardcodes demo content (Elatha) inside the engine — a design flaw not to migrate.
- CLI/HTTP/UI callers: `runtime.prompt.call` → used by scene orchestration; `prompt/engine.py:275` calls `runtime.film.render_from_prompt`; agent_terminal tool registry references film via scene/speech/timeline tools (no direct `runtime.film` tool found in sweep).
- Other runtime callers: scene (`film_service` injected into `SceneDomainEngine`), liver (`film_service` optionally injected), thinking-orchestrated `render_scene_with_thinking`, prompt engine.
- Persistence: `writer_core/db/schemas/film.py` (FilmProject/Scene/Shot/Asset/Character/Location/ContinuityProfile/GenerationJob/RenderVariant/VariantScore/Ranking/StyleProfile/Procedure/ContinuityState/Trace/AssetLineage DTOs), `film_results.py` (render/compile/select DTOs), `film_scene_generation.py`; stores via `memory.film` (+ `memory` for lineage). Assets on disk under `film_asset_dir` (`config.film_asset_dir`, default `assets`, TOML default `c:/Projects/writer/assets`).
- Config: `film_comfy_url` (default `http://127.0.0.1:8188`), `film_workflow_dir` (`config/workflows/film`), `film_asset_dir` (`assets`), `film_default_image_workflow` (`cinematic_still_sdxl.json`), `film_default_variants_per_shot` (1).
- Model deps: ComfyUI server (external HTTP), checkpoints referenced by workflow JSON (checkpoint name extracted best-effort in `film_service._extract_checkpoint_name`). No direct provider SDK in Writer (Worker-owned execution law holds).
- External exe deps: ComfyUI server process; Blender only indirectly via scene bridge.
- Tests: `tests/runtime/film/test_film_pipeline_integration.py`, `test_film_generation_job_integration.py`, `test_film_generation_job_failure_integration.py` (integration — excluded by default per pytest.ini). Focused short tests for touched domain only; do not run long/model/integration by default.
- Docs: engine docstrings; `FilmCompileService` strategy comment (deterministic, no LLM, safe rerun).
- Production artifacts: image assets (PNG), video assets (WEBP/MP4), `debug_render/` workflow payload dumps, generation-job rows, render-variant rows, lineage sidecars.
- Reverse deps: scene, liver, prompt, speech (via scene), thinking orchestration.
- Circular risk: medium. `film/engine` → `runtime.thinking` (in `render_scene_with_thinking`); `scene/engine` → `film_service`; `prompt/engine` → `runtime.film`. Extracting film without thinking/scene/prompt boundaries risks a cycle; boundary must be provider + DTO based.
- Import-time deps: heavy. Importing `FilmDomainEngine` pulls `writer_film` + `requests` (via comfy client) at module import. Construction pulls config paths. Recommend lazyising ComfyUI client (connect on first use) in Video target.
- Qualification: S1–S2. Source + apparent implementation verified; executable only with ComfyUI + workflows + asset dir present. No real artifact generated in this audit (no inference run). Unqualified until equivalence tests + artifacts exist.

### A3. liver — `LiVERDomainEngine` + `writer_film/services/liver/*`
- Source files: `domains/liver/engine.py` (100 lines, full read); `writer_film/services/liver/{liver_video_generation_service,scene_proxy_builder,render_pass_conditioner}.py` (+ `__init__.py`).
- Public API: `generate_from_text(source_text, project_id, scene_id, shot_id, workflow_path, base_prompt, seed, proxy_id, trace_id, meta)`, `build_proxy_only(...)`, `get_proxy(proxy_id)`, `list_project_proxies(project_id)`, `get_stats`.
- Internal imports: only `LiVERVideoGenerationService`, base engine. Service imports `writer_core.db.schemas.liver`, `Memory`, proxy builder, conditioner. Backend-agnostic: `film_service: Any = None`.
- Runtime registration: liver domain; `film_service` resolved as `getattr(getattr(runtime, "film", None), "film_service", None)` (engine lines 31–34) — no hard dependency.
- Catalog entry (`catalog.py:1440-1445`): "Bridges to film_service for optional Blender rendering; degrades gracefully when film_service is absent." **Verified**: service lines 126–149 — if `film_service is not None` attempt render with try/except → message; else message "No film backend configured. Proxy and conditioned prompt are ready." Proxy + conditioning still persist via `memory.liver_scene_proxy.update_proxy`. `build_proxy_only` never touches backend.
- Callers: no in-runtime callers found in sweep (likely CLI/docs only). Reverse deps: none.
- Persistence: `writer_core/db/schemas/liver.py` (`LiVERVideoGenerationResultDTO`, proxy DTOs); store `memory.liver_scene_proxy`.
- Config/model/exe deps: none beyond optional film backend.
- Tests/docs/artifacts: none observed in sweep (gap — needs targeted search before migration).
- Circular risk: none (leaf + optional dep).
- Import-time deps: light (no network, no FS at construct).
- Qualification: S2 for proxy path (pure CPU, no backend); S1 for full `generate_from_text` with backend (needs ComfyUI). Cleanest extraction candidate.

### A4. painting — `PaintingDomainEngine` + `writer_film/services/painting/*`
- Source files: `domains/painting/engine.py` (297 lines, full read); `writer_film/services/painting/{paint_strategy_resolver,anime_paint_strategy,cartoon_paint_strategy,realistic_paint_strategy,mega_style_paint_strategy,style_profile_builder_service,style_similarity_service,style_embedding_service,shot_render_package_builder,__init__}.py`; schemas `writer_core/db/schemas/painting.py` (PaintStyleProfile/Task/Result/DryRun/Comparison DTOs); ORM `writer_core/db/orm/painting.py` (`PaintStyleProfileORM`); store `PaintStyleProfileStore`.
- Public API: `register_style`, `build_style_profile`, `get_style`, `compare_styles`, `render_shot`, `apply_style_to_render_package` (supports `dry_run` → `DryRunManifestDTO`, no frames written), `resolve_effective_style` (shot > scene > project hierarchy).
- Internal imports: `writer_core.db.schemas.painting`, `PaintStrategyResolver`, `StyleProfileBuilderService`, `StyleSimilarityService`. NOTE: engine does NOT extend `BaseDomainEngine` (plain class) and is built by `lazy_factories.create_painting_domain` (lines 77–104) with `style_store = create_store_for_domain(...)` which may return None.
- Catalog entry (`catalog.py:1752-1758`): "without a style_store, styles persist only in-memory and are lost on teardown." **Verified**: engine lines 46–48 docstring + `register_style` (74–77), `get_style` (83–89), `resolve_effective_style` returns None when store is None (177–178). `lazy_factories` confirms store-optional wiring.
- Strategies verified: `anime` (`AnimePaintStrategy`), `cartoon`, `realistic`, `mega_style` (`MegaStyleInspiredPaintStrategy`) — resolver lines 29–34; `register()` allows extension. `mega_style` has validation for conflicting realistic descriptors (lines 86–91).
- Callers: none found in runtime sweep (likely CLI/research only). Check `apps/` before migration.
- Persistence: `PaintStyleProfileORM` + store when present; else engine-local `_in_memory_styles` dict. `resolve_effective_style` does full `list_by_project` scans (O(n) — fine for small corpora, flag for large).
- Config: none (backend_name passed per-task).
- Model deps: style embedding service (local); paint strategies in this snapshot are metadata/dry-run level — `render()` returns DTOs, no diffusion call observed in headers (verify each strategy body before claiming render semantics).
- Tests: none found in sweep (gap).
- Reverse deps: none. Circular risk: none.
- Import-time deps: light (no network/FS at construct).
- Qualification: S2 for profile/compare/dry-run paths; S1 for actual frame painting (strategy bodies not fully audited — must read before migration).

### A5. thinking — `ThinkingDomainEngine`
- Source file: `packages/writer-runtime/writer_runtime/domains/thinking/engine.py` (204 lines, full read).
- Public API: `run_scene_task(task)`, `score_render_result`, `build_render_repair_plan`, `apply_render_repair_plan`, `build_prompt_smoke`, `echo`, `get_stats`.
- Internal imports: lazy `writer_ai.eck.domains.film.{critic,executor,prompt_builder,repair,scene_strategy}` + `writer_ai.eck.kernel.{policy.acceptance,service}` inside `_ensure_scene_kernel` (lines 53–59). No top-level provider imports (law holds).
- **Unwired services verified**: `__init__` sets `variant_scoring_service/repair_selection_service/repair_application_service = None` (lines 45–47); `_ensure_services` (95–98) raises `RuntimeError("Thinking render repair services are not registered.")`. The intended wiring is present only as commented-out code (lines 140–169: `FilmVariantScoringService`, `FilmRepairSelectionService`, `FilmRepairApplicationService`, scorers) — never executes. `render_scene_with_thinking` in film engine therefore cannot succeed today (it calls `runtime.thinking.score_render_result` → RuntimeError). Do not migrate the broken call path; migrate the pattern (score → plan → repair → rescore) behind Video's own evaluator/provider contracts.
- Kernel lazy path verified: `_ensure_scene_kernel` builds `ShotPromptBuilder/SceneToShotsStrategy/AnimeSceneExecutor/SceneCritic/AcceptancePolicy/SceneRepairExecutor/KernelService(memory, generator, executor, critic, acceptance, repair, config)` on first `run_scene_task`.
- Catalog entry (`catalog.py:2110-`): thinking entry exists (not fully read; verify text before quoting).
- Callers: film engine's `render_scene_with_thinking` (broken as above).
- Persistence: via `KernelService(memory, ...)`; no dedicated thinking tables observed.
- Config: `config` passed to KernelService.
- Tests: none observed in sweep (gap).
- Circular risk: high if migrated naively (film ↔ thinking). Video target must own the loop (planner → provider → evaluator → repair) with one-directional deps.
- Qualification: S1 (source exists, kernel path apparent, scoring path confirmed unwired). S0 for scoring/repair (explicitly not registered).

---

## B. Shared ownership (per-service classification)

### B1. scene — `SceneDomainEngine` (`domains/scene/engine.py`, 1035 lines, full read)
Engine `__init__(runtime, film_service)` — note: required positional `film_service` (line 81), unlike liver's optional injection. Services owned:

| # | Service (source) | Label | Persistence | Config | External deps | Notes |
|---|---|---|---|---|---|---|
| 1 | `MarkdownSceneParser` (`writer_film/.../scene_definition/markdown_scene_parser.py`, `template_config`) | literary | none (parse only) | `scene_template` YAML (`config/scene_source_templates/default.yaml`; runtime default `c:/Projects/writer/config/scene_source_templates/techno_prophet.yaml`) | none | Chapter MD → sections. Literary-owned; export read-only contract only. |
| 2 | `SceneDefinitionService` (memory) | literary | `memory.scene` (scene defs/versions) | none | none | CRUD for defs. Retain in Writer. |
| 3 | `SceneDefinitionAggregateService` | literary | `memory.scene` (aggregate = scene+version+characters+locations+beats+overlays+validation) | none | none | `get_latest` is the canonical read Video needs (via export contract, not import). |
| 4 | `SceneDefinitionGenerationService` | literary | `memory.scene` | none | model via runtime.prompt (Worker-owned) | AI-enriched generation. Retain; Video consumes output only. |
| 5 | `SceneDefinitionImportService` (parser+scene+generation) | literary | `memory.scene` | none | none | `import_chapter_file`. Retain. |
| 6 | `SceneDefinitionExportService` (aggregate) | generic-reusable | file out (caller path) | none | none | `export_scene`, `append_scene_block_to_file`. Share pattern; Video needs its own exporter for ShotManifest/film assembly. |
| 7 | `SceneToFilmTranslationService` (memory+aggregate) | narrative→cinematic bridge | reads `memory.scene`, returns payload (film_scene/characters/locations) | none | none | `translate_scene/translate_latest`. **Migrate the mapping logic** (adapt to Video WorldBlock/ShotManifest), keep literary source in Writer. |
| 8 | `SceneToFilmSyncService` (memory+translator+film_service) | cinematic | writes film store (`memory.film`) | none | ComfyUI via film_service | `sync_scene/sync_latest_scene`. Migrate-or-adapt (Video needs sync from narrative export → its own store). Dual-write risk: must pick one owner post-migration. |
| 9 | `ResearchSceneSourceValidationService` (parser+template) | literary | none | template YAML | none | `validate_file/patch_missing_scene_nodes`. Retain. |
| 10 | `SceneSourceAutofillService` + `SceneSourceTemplateAutofillService` | literary | file (autofill writes only with `write=True`) | template | none | Retain. |
| 11 | `SceneMaterializationService` (memory) | cinematic | `memory.scene` + film store (materialize) | none | none | `materialize/materialize_scene_definition`. Adapt (Video materializes export contract → ShotManifests, not Writer tables). |
| 12 | `SceneProductionPackageService` | cinematic | `memory.production` (`count_packages`, package rows) | none | none | Package lifecycle (create/get/list/lock/unlock/delete). Adapt behind Video's own package/film-assembly model (cf. tools/anime08). Do not port table-for-table without migration plan. |
| 13 | `SceneAnalysisService` | cinematic | `memory` (analysis) | `analysis_model`, `max_beats` params | model via runtime | `analyze_and_create_package`. Adapt as Video diagnose/plan (VH-04/VH-13). |
| 14 | `SceneShotPlanningService` (+ `BeatToShotCompiler`) | cinematic | reads packages/film store | `target_shots`, `expansion_mode` | none (deterministic path) + model path via analysis | `plan_shots_for_scene`. **Best-in-Writer planning logic**; migrate planning algorithm, re-target output to `ShotManifest` (see §D). |
| 15 | `SceneKeyframeGenerationService` (memory+film_service) | cinematic | film store (keyframes/variants) | workflow_path, variants_per_shot, limit/offset | ComfyUI | `generate_keyframes_for_scene`. Migrate behind Video Provider contract (VH-02/VH-06). |
| 16 | `AssetService` (memory, asset_root) | infra | `memory.film` + disk (`film_asset_dir or assets/film`) | `film_asset_dir` | FS | Generic asset persistence. Reusable pattern; Video already has library + receipts (`library.py`, `video_models/receipts.py`). Do not duplicate stores. |
| 17 | `SceneAnimaticService` (memory+asset+asset_root) | cinematic | disk (animatic video) + film store reads | fps, duration_ms, output_filename, overwrite | ffmpeg-equivalent (verify impl) | `build_animatic/build_animatic_for_scene`. Overlaps Video `ffmpeg_renderer` + tools/anime08 `assemble_film`. Adapt, don't duplicate renderer. |
| 18 | `BlenderCameraPresetService` (`writer_external`) | cinematic | presets under `config/blender` | blender config | none | Camera presets. Migrate data + resolver; re-target to Video `CameraConfig`. |
| 19 | `SceneAggregateToBlenderSceneService` (environment_service+camera_preset) | cinematic | none (builds DTO) | environment preset inference (`_infer_environment_preset_from_translation`: office/village/street keyword heuristic, lines 707–742; camera bias heuristic lines 744–769) | none | **Heuristics are a design flaw**: keyword matching (`office/village/street`), default `street`, camera bias `two_shot/static/wide/over_shoulder`. Migrate only behind explicit tests + Video recipe/catalogue; do not enshrine keyword hacks as canonical. |
| 20 | `SceneLayoutService` (memory+aggregate+speech_manifest) | cinematic | layout JSON + package manifests on disk | `film_asset_dir/scene_definitions/.../speech` | FS | `build_latest/build_from_aggregate/update_render_status/save_package_manifests/write_layout_json`. Adapt as Video's assembly/packaging (VH-10). Layout `preview_dir` is authoritative render destination (`render_blender_preview_for_scene` ignores `output_dir` param with DeprecationWarning, lines 255–279). |
| 21 | Scene-graph delegation (`runtime.scene_graph`: `build_seed_graph_for_scene/plan_scene_events/validate_scene_graph/execute_scene_via_bus/get_scene_graph`) | generic-reusable (execution) / literary (content) | graph store | bus required (`scene_graph` requires `bus`) | in-process bus | Thin pass-through (lines 972–994). Keep graph in Writer; Video consumes planned events via export. |

Engine also contains orchestration with known flaws: `plan_scene_for_workflow` swallows translation/planning exceptions into `{}`/fallback single-shot preview (`_build_fallback_workflow_shots`, lines 995–1035); `render_scene_from_plan` builds prompts by string concatenation and calls `runtime.prompt.call` per shot (lines 818–847) — migrate pattern, not code.

### B2. world — `WorldDomainEngine` (`domains/video_world/engine.py`, 159 lines, full read; registered name `world` per catalog `world` entry and mission brief)
Five services (all lazy-imported inside `__init__`, lines 34–48 — NOT at module import; catalog line 2250-53 "heavy imports at construction" is stale):
1. `SceneWorldStateBuilderService` (memory) — cinematic. Builds world state from scene/shot/actor/prop dicts + source_refs/meta. Persistence `memory.world_state`.
2. `SceneSemanticLayerService` — cinematic/narrative bridge. No memory in constructor. Semantic enrichment.
3. `RenderGuidanceBuilderService` — cinematic. `build(world_state)` → guidance DTO.
4. `BlenderWorldStateAdapterService` — cinematic. `to_blender_payload(world_state, guidance, base_payload)`. The correct seam: guidance/payload builder, not scene mutation.
5. `WorldRenderEvaluationService` (memory) — cinematic. `evaluate(world_state, artifact_id, rendered_metadata)`; `list_evaluations`.
- Public API: `build_scene_world_state`, `get_scene_world_state`, `list_world_states`, `build_render_guidance`, `enrich_blender_payload`, `evaluate_render`, `list_evaluations`, `get_stats`. `required_memory_stores = ("world_state",)`.
- Persistence: `memory.world_state` (`world_state.py` schemas; world states + evaluations). No literary canon here — this domain is explicitly "additive — does not replace or modify existing Blender, film, scene, or timeline engines" (file header lines 1–6).
- Literary world canon actually lives in: `story_state` (canon state, `CanonStatus` author_confirmed/candidate/etc., truth vectors), `knowledge_graph` (KG ontology/nodes/edges), `book`/`codex_manager`, `narrative` graph. **Canon stays in Writer**; Video imports only the read-only export (see VE-00-NARRATIVE-EXPORT-CONTRACT.md).
- Overlap: Video `cinematic.WorldState/WorldBlock` (pickup/release/teleport checks, attachments, reach overlays) is the production contract; Writer world-state is a builder/guidance/evaluation layer over `memory.world_state`. Classify as complementary; converge on Video's `WorldBlock` as the interchange, keep Writer's builder logic as an adapter source (VH-04).

### B3. scene_graph — `SceneGraphDomainEngine` (`domains/scene_graph/engine.py`, V1 header lines 1–29)
Services: Planner, Builder, Validator, Scheduler, ExecutionAdapter, Trace, Episode, Scorer, Variant, Selection, Tuner. `required_runtime_domains = ("bus",)`. Methods: build_seed_graph/plan_events/validate/execute_via_bus + ECK V1 variant/episode/score/compare/trial. Deterministic structural scoring ("v1 has no LLM-based..." per catalog 1939-41). Label: generic-reusable execution + literary content. Video needs only the event/ordering output via export; execution bus stays in Writer.

### B4. timeline — `TimelineDomainEngine` (`domains/timeline/engine.py`, 65 lines + facade)
Thin `**kwargs` pass-through to `SceneTimelineService(memory)` (`create/upsert/get/list_timeline|track|clip`). Label: cinematic (clip/timeline assembly) but persistence-backed (`memory` timelines/tracks/clips). Overlaps Video `models.py` (VideoProject/Layer: text/image/video/shape/audio/chart/simulation/generated + animations/transitions) and `rendering.py`/`ffmpeg_renderer`. Classify: Video `models.py` is the canonical timeline; Writer timeline service contributes clip-boundary logic + `SceneTimelineBuilderService` (used by speech). Migrate builder logic, retain Writer timeline tables in Writer.

### B5. speech — `SpeechDomainEngine` (`domains/speech/engine.py`, 168 lines; protocol `domains/speech/protocol.py`)
Services: `SceneDefinitionAggregateService` (literary read), `SpeechGenerationService` (cinematic), `SpeechManifestService` (infra), `SceneLayoutService` (+speech_manifest_service, cinematic packaging), `SceneTimelineBuilderService` (cinematic). Methods: `generate(scene_definition_id, force)`, `rebuild_timeline`, `get_manifest` (reads `film_asset_dir/scene_definitions/<id>/v<ver>/speech` manifest), `preview` → `runtime.scene.render_blender_preview_for_scene`. Providers: `services/speech/providers/{base,pyttsx3_provider}.py` (pyttsx3 = offline TTS). Label: speech generation + manifest + timeline-builder are cinematic and migratable behind Video Provider contracts (VH-08); aggregate/layout reads stay literary/cinematic-shared. Coercion helpers (`coerce_bool/int/float`) are generic-reusable.

### B6. define — `DefineDomainEngine` (`domains/define/engine.py`, 119 lines)
Thin delegate to `scene_engine` for validate/patch/autofill/import/get_latest/translate_latest + `SceneBlenderReadinessValidationService.validate_scene` (returns `BlenderReadinessResult` with `missing_aggregate` fail-closed branch, lines 89–118). Label: literary (validation) + cinematic readiness gate. Readiness-gate pattern is reusable for Video (pre-render checks); literary validation stays.

---

## C. Upstream narrative sources (integration surfaces only)

No direct cross-repo imports allowed. All integration is via a versioned read-only export contract (see VE-00-NARRATIVE-EXPORT-CONTRACT.md). Field lists below distinguish `HAVE` (exists in DTO/store today) from `NEED` (must be added to the export; do not fabricate).

| Source | Shape today (no engine.py where noted) | HAVE fields | NEED (new extraction) |
|---|---|---|---|
| `narrative` (`domains/narrative/engine.py`, 565 lines) | Engine: loader/parser/scene_detector/entity_extractor+resolver/event_extractor/relationship_extractor/graph_builder+validator/interpreter/intent_planner/prompt_builder/exporter/snapshot_store/diff + narrative-map builder/exporter + document-diagnostic builder/exporter/delta. | project/chapters/scenes/entities/events/relationships/graph/analysis/intents/prompts/metrics(entity/event/edge/scene/chapter counts, avg_tension)/validation issues; narrative-map DTOs. | source manuscript ID, book/chapter IDs, revision/digest, scene IDs, purpose, characters+descriptions, dialogue, objectives, emotional context, locations, objects, relationships, ordered events, initial/final state, continuity requirements, provenance. Map builder output is the closest ready surface; scene-level purpose/objectives/state are NOT first-class — must be added. |
| `metadata` (`domains/metadata/engine.py`, 1300+ lines) | Engine: discovery/checker/findings/compile_book/contracts/check/check_book/suppressions/lexicon/improvement/technical_declaration. | documents compiled packs (constraints/drift/beats/entities/revision_actions/open_questions/motifs), contracts, check reports, suppression audit, lexicon export. | scene-scoped continuity requirements + purpose + emotional context (metadata is chapter/check oriented; scene projection needed). |
| `story_state` (NO engine.py; `facade.py` + `dtos.py` + `store.py` + services `book_state_compiler/query/reporting`) | Facade over book-state compiler/query; DTOs: `EntityType` (character/object/location/place/group/concept/system), `CanonStatus` (candidate/author_confirmed/rejected/superseded/stale/archived/confirmed/merged), `PropositionType`, `TruthVector`, `EpistemicScope`; query outputs to `queries_dir` MD. | characters/objects/locations/relationships/threads (query types: thread_lifecycle/catalog/summary/overview/digest/compare/activity_range), canon status, truth/epistemic scoping. | scene IDs, purpose, dialogue, objectives, emotional context, ordered events, initial/final state deltas, continuity requirements, source manuscript/book/chapter IDs + revision/digest, provenance. Closest to literary canon — primary source for export. |
| `knowledge_graph` (NO engine.py; `facade.py` dataclass + `indexer/canonicalizer/subgraph/annotation/store`) | `index_sentence/index_sentence_knowledge_unit`, subgraph builder, sentence annotation (runtime-backed). | entities/domains/anchors/annotations, KG nodes/edges/ontology, provenance dict (incl. project_path). | scene binding, purpose/objectives/state, continuity requirements. |
| `episode` (`domains/episode/engine.py`, 47 lines) | `EpisodeService` + `EpisodeManager` over `memory.episode` (`get_by_id/list_by_goal_id`). Goal-stream scoped. | episodes by goal_stream, suggested view, reflection episodes. | NOT a scene source; exclude from narrative export except as optional thread context. |
| `manuscript_ir` (NO engine.py; `facade.py` + `dto.py` + `compiler/project_compile/semantics/findings/...`) | `ManuscriptChapterIRDTO` (schema `writer_manuscript_ir.v1`: chapter_id/project_id/book_id/chapter_path/source_hash/source_length/paragraphs→sentences with spans/hashes), snapshots, state-flow, downstream verification, calibration. | source manuscript ID (chapter_path + source_hash), book/chapter IDs, revision/digest (source_hash + schema_version + snapshots), exact spans, sentence/paragraph text. | purpose, characters+descriptions, dialogue attribution, objectives, emotional context, locations, objects, relationships, ordered events, initial/final state, continuity requirements. Provenance-preserving base layer — export foundation. |
| `sdd` (`domains/sdd/engine.py`) | Spec-driven chapter pipeline: context_builder/voice/continuity/character/goal_check/repair_suggester + run/decision stores. | continuity/character/voice/goal bands, repair suggestions, run decisions. | scene projection (SDD is chapter-spectext oriented). |
| `intent` (`domains/intent/engine.py`) | Encoder/scorer/drift/plantrace/evidence/evaluation/intervention + `IntentEngineStore`. | intents, ambiguity/drift reports, plan traces. | scene purpose/objectives mapping. |
| `compiler` (`domains/compiler/engine.py` + `ManuscriptIRService`) | Chapter/book IR, sentence symbols, diagnostics, rewrite packets. | chapter IR, symbols, diagnostics. | scene-scoped export projection. |
| `text_structure` (`domains/text_structure/engine.py` + facade/protocol) | Structure engine (headers not fully audited). | structure info (verify before quoting). | scene segmentation contract. |
| `wiki` (NO engine.py; `facade.py` → service `build/status/select_context`) | `select_context(project_id/book_id/chapter_path...)` (per workflow_graph recipes). | selected wiki context for a chapter. | scene-keyed selection (currently chapter-keyed). |
| `book` / `codex_manager` | Book engine (sections/chapters/compile), codex profiles/executors. Literary canon holders alongside story_state. | book/chapter/section structure. | canonical character/location/object descriptions for export. |

Structural finding: several "domains" in the mission brief are not engines (`story_state`, `manuscript_ir`, `knowledge_graph`, `wiki` have no `engine.py`; they expose facades/stores/services). The export contract MUST NOT assume engine verbs; it reads DTOs/stores/snapshots.

---

## D. Video overlap (Writer capability vs Video capability)

Video anchors (must not duplicate): `cinematic.ShotManifest` + `WorldState/WorldBlock` + `PoseTrack/AriaAnim`, `library.Catalogue/recipes`, `providers` contracts (replay/simulated/guarded, `VIDEO_ALLOW_GENERATIVE=1`), `harness registry/discovery/capabilities`, `video_models` (jeveration isolated adapter + governed execution + receipts), `rendering` (ffmpeg/remotion), `models` (VideoProject IR v0.3), `evaluators`, `planning/revision/validation`, `tools/anime02-08` (reusable, never imported by runtime), `docs/research` + `docs/harness` (VH-00..VH-03, CAPABILITY-INVENTORY, ROADMAP).

| Writer capability | Video counterpart | Verdict | Recommendation |
|---|---|---|---|
| Blender subprocess runner (payload build, 300s, verify, logs) | `tools/anime02` (puppet/run_shot Blender sidecar) + `video_models/execution.py` (governed isolated-process: argv-only, timeout w/ tree kill, atomic publish, containment, receipts, cooldown) | complementary, Writer flaw (hardcoded timeout, no budget/receipt/cooldown) | **adapt**: re-target payload building to `ShotManifest/WorldBlock/CameraConfig`; replace runner with Video execution semantics (budget + receipt + cooldown). No second Blender abstraction. |
| ComfyUI film path (workflow load/inject/submit/poll/download/lineage) | `providers.py` (GenerationRequest/Result, budget-gated, inference DISABLED by default) + `video_models/jeveration.py` (isolated adapter, task map text_to_image/hed/depth/colorize/anime/ghibli/watercolor/dense) | complementary | **adapt behind Provider**: ComfyUI becomes one `Provider`; keep workflow-inject + lineage recording, but route through Video router/budget/receipts. Never shell out from runtime. |
| Shot/beat planning (`FilmCompileService` deterministic splitter; `SceneShotPlanningService` + `BeatToShotCompiler`) | `library` recipes + `materialize()`; `planning.py`; tools/anime07 (`build_library/plan_with_library/search_guided/compare_ab/version_cup`) | better-in-Writer (algorithm) / better-in-Video (contract) | **migrate algorithm, adapt contract**: port splitter + beat→shot compiler to produce `ShotManifest`s via `Catalogue` recipes. Add tests; drop Elatha hardcoding. |
| Continuity (`ContinuityEngine.apply`, 7-line string filter) | `cinematic.WorldState.check_teleport` + `WorldBlock` validators + tools/anime08 `continuity.py` + tools/anime04 contact/IK | better-in-Video | **retire** Writer string filter; keep the call-site seam (prompt conditioning hook) only. |
| Keyframe/shot animation (ComfyUI motion workflows) | `cinematic.PoseTrack/AriaAnim` + tools/anime03 (extract/retarget/rig_math) + VH-07 (keyframes/interp/video models, not started) + `providers` (image_to_video/conditioned_generation/frame_interpolation caps) | complementary | **adapt**: keyframe selection + motion params migrate behind Provider; pose/retarget stays Video-native. |
| Animatic assembly | `rendering.py` + ffmpeg/remotion renderers + tools/anime08 `assemble_film/build_film` | better-in-Video | **retain Video renderer; adapt** scene-animatic ordering/selection logic only. |
| Production package | tools/anime08 film assembly (`film_project.json`, `screenplay.md`, build/assemble/evaluate) + `library` | duplicate-ish, Video-anchored | **adapt**: package lifecycle → Video film-assembly model; needs persistence migration (backup/validate/rollback). |
| Scene→Blender aggregate + camera presets + environment inference | `cinematic.CameraConfig/LightingConfig/Environment/WorldBlock` + tools/anime02 manifests + tools/anime04 worlds | duplicate with flaws (keyword heuristics) | **adapt with tests**: presets + adapter math migrate; keyword heuristics quarantined behind recipe tests or dropped. |
| Layout (paths/manifests/status) | `video_models/receipts.py` + `library` catalogue + VH-10 studio | complementary | **adapt**: layout-path authority pattern + readiness gates migrate; storage format converges on Video receipts/catalogue. |
| World-state builder/guidance/adapter/evaluation | `cinematic.WorldState/WorldBlock` (pickup/release/teleport/attachments/reach) + VH-04 scene intelligence | complementary | **share→converge**: keep Writer builders as adapter source; `WorldBlock` is the interchange. Evaluate-then-converge in VH-04. |
| Timeline service/tracks/clips + `SceneTimelineBuilderService` | `models.VideoProject/Layer` + `rendering` + VH-08 audio | better-in-Video (representation) | **retain Video IR; migrate** builder boundary logic only. |
| Speech generation/manifest (pyttsx3 offline) | `capabilities` audio.* (tts/sound/music/lip_sync) + tools/anime08 `generate_audio` + VH-08 (not started) | complementary | **adapt** behind Provider: pyttsx3/offline TTS as one provider; manifest pattern migrates. |
| Painting/style profiles + strategies + dry-run | `capabilities` image.style_transfer + jeveration style tasks (anime/ghibli/watercolor) | complementary | **adapt**: profile/compare/dry-run migrate; strategies re-target to Provider style tasks. Do not port diffusion internals (none observed). |
| LiVER proxy + render-pass conditioner | `providers` conditioning dict + jeveration I2I hed/depth + dense predict + VH-05 geometry/conditioning | complementary | **migrate** (cleanest): proxy + conditioner port as a conditioning builder; backend dispatch replaced by Provider routing. |
| Thinking score→repair loop (unwired) | `evaluators.py` (PASS/FAIL/NOT_EVALUATED) + tools/anime06 (search/run_checks/make_revision/render_winner) + VH-12/13 | better-in-Video | **retain Video loop; concept-reuse only** from Writer (no code port of unwired services). |
| Film lineage/sidecars | `video_models/receipts.py` + registry qualification/identity | complementary | **adapt**: lineage fields (workflow hash, checkpoint, seed, trace) merge into Video receipts; no parallel lineage store. |

Global rule (per mission): do not propose a second incompatible abstraction where Video already has one (ShotManifest, WorldState/WorldBlock, Catalogue/recipes, Provider contracts, Registry identity/qualification).

---

## E. Intelligence patterns (concept reuse only)

| Writer pattern | Source (spot-verified) | Audiovisual equivalent | Reusable generic vs domain-specific |
|---|---|---|---|
| Sentence Arena (run/target/candidates/review/patch/training/events + ORM/store) | `domains/sentence_arena/engine.py` (`run_arena/run_target`), `dto.py`, `orm.py`, `store.py`, `services/candidate_scorer.py` | **Shot Arena**: candidate shots per prompt/recipe, blind review, patch bundles, training examples | Generic: arena run/score/select/store/ORM pattern. Domain-specific: sentence scorers, patch semantics — do not port. |
| Sentence evolution | `domains/sentence_evolution/engine.py` (exists; body not audited) | **Shot Evolution**: recipe/param mutation across generations | Generic: variant-trial loop. Specific: sentence fitness — do not port. |
| Decision lineage | `domains/decision_lineage/engine.py` | **Production Decision Lineage**: shot/recipe/param decision log → receipts | Generic: lineage append/query. Specific: literary decision taxonomy — adapt. |
| Taste / Preference | `domains/taste`, `domains/preference` (capture service, lazily init) | **Director Taste / Visual Preference**: pairwise shot selects → preference dataset | Generic: capture/store. Specific: taste features — rebuild for visual. |
| Readthrough | `domains/readthrough/engine.py` | **Film Watchthrough**: timed screening notes keyed to shot/timeline | Generic: note capture. Specific: literary lens — rebuild. |
| MRI (observe-then-align, metadata-blind) | `domains/mri/engine.py` + `facade.py` (`observe_chapter/observe_passage/align_chapter/run_chapter`), `dto.py` lenses/observations/alignments, `services/*` (alignment, evidence, semantic adjudication, repair) | **Scene MRI**: observe render blind (no prompt peek), then align to shot intent | Generic: blind-observe → align → adjudicate → repair pipeline. Specific: textual lenses — rebuild visual lenses. |
| Editorial / Sleep / CBR / Statistics / Author evidence / Training / MoE | `domains/editorial`, `sleep`, `cbr`, `statistics`, `author_evidence`, `training`, `moe` engines (existence verified via domain list; bodies not audited) | **Production Diagnosis / Knowledge Consolidation / Cinematic CBR / Visual stats / Director evidence / Preference datasets / Mixture routing** | Generic: diagnose→repair, case retrieve, stats aggregate, evidence log, dataset build, routed experts. Specific: literary features — do not port wholesale. |

Rule: generic loop/store/score/select/lineage code may be reused; literary scorers, lenses, taxonomies stay literary.

---

## Appendix — evidence index (all read, not inferred)

Writer: `domains/{blender,film,liver,painting,thinking,scene,video_world,timeline,speech,define,episode,narrative,sdd,intent,compiler,text_structure,scene_graph,codex_manager,book}/engine.py` (or facade/dto/store where no engine exists: `story_state`, `manuscript_ir`, `knowledge_graph`, `wiki`); `writer_film/{comfyui/client,engine/continuity_engine,pipeline/film_pipeline,services/asset_service,film_service,film_compile_service,film_lineage_service,workflow_service,scene_definition/*,scene_*_service,shot_animation_service,layout/*,liver/*,painting/*,world/*,speech/*,performance/*,config/*,dto/*}`; `writer_external/blender/{services/*,schemas/blender,scene/**,scene_pack/**,run_scene.py}`; `writer_core/{config/__init__.py,db/schemas/{film,film_results,film_scene_generation,painting,liver,scene,scene_production_package,world_state},db/stores/memory}`; `lazy_factories.py`; `domain_factory_specs.py`; `capabilities/catalog.py` (blender/film/liver/painting/scene/thinking/timeline/world entries); `registry`-adjacent callers (`prompt/engine.py`, `agent_terminal/services/tool_registry.py`, `doctor/engine.py`).
Video: `src/video_runtime/{cinematic,library,models,providers,evaluators,rendering}.py`; `src/video_harness/{registry,discovery,capabilities}.py`; `src/video_models/{jeveration,execution}.py`; `docs/harness/{CAPABILITY-INVENTORY,ROADMAP,VH-00-BASELINE}.md`; `tools/anime{02,03,04,05,06,07,08}/**`.
Jeveration install `C:/tools/Jeveration` not modified; no inference run (per mission + Video `VIDEO_ALLOW_GENERATIVE` gate).
