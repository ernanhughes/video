# VE-00 — Dependency Graph (Writer cinematic surface → Video)

Read-only. Arrows are "imports / calls / reads / writes". Dashed (`-.->`) = optional/lazy/deferred. Bold = must-break-before-migration boundary.

## 1. Runtime wiring (Writer today)

```
runtime.config ──> blender engine (blender_path, config/blender)
runtime.config ──> film engine (film_comfy_url, film_workflow_dir, film_asset_dir)
runtime.config ──> scene engine (scene_template YAML, film_asset_dir)
runtime.config ──> speech engine (film_asset_dir/scene_definitions/.../speech)
runtime.memory ──> film (memory.film) · scene (memory.scene, memory.production, memory.film)
               ──> liver (memory.liver_scene_proxy) · painting (PaintStyleProfileStore|None)
               ──> world (memory.world_state) · timeline (memory timelines/tracks/clips)
               ──> thinking kernel (memory via KernelService)

film engine ──> ComfyUIClient ──> http://127.0.0.1:8188 (external HTTP, deferred to first render)
film engine ──> WorkflowService ──> config/workflows/film/*.json (FileNotFoundError deferred)
film engine ──> AssetService ──> disk film_asset_dir + memory.film
film engine ──> FilmService ──> lineage sidecars + debug_render/
film engine -.-> runtime.thinking (render_scene_with_thinking → score/repair; BROKEN: raises RuntimeError)

scene engine ──> film_service (REQUIRED ctor arg, not optional)
scene engine ──> runtime.blender.render_scene (preview path)
scene engine ──> runtime.scene_graph (thin delegation: seed/events/validate/execute)
scene engine ──> runtime.film.render_from_prompt / select_variant (orchestration paths)
speech engine ──> runtime.scene.render_blender_preview_for_scene
prompt engine ──> runtime.film.render_from_prompt
liver engine -.-> film_service (OPTIONAL; None-safe degrade to proxy-only)
world engine ──> writer_film.world.* (lazy import INSIDE __init__, not at module top)
thinking engine -.-> writer_ai.eck.domains.film.* (lazy import inside _ensure_scene_kernel)
thinking engine ──X variant/repair services (None; _ensure_services raises)
agent_terminal tools ──> runtime.scene.{get,preview_blender}, runtime.speech.generate, runtime.timeline.build
doctor ──> config paths + film_comfy_url (health check only)
```

## 2. Data flow (literary → cinematic, Writer today)

```
chapter MD ──> MarkdownSceneParser ──> SceneDefinitionService ──> SceneDefinitionAggregateService
   ──> SceneToFilmTranslationService ──> SceneToFilmSyncService ──> memory.film (shots/versions/prompts)
   ──> SceneMaterializationService ──> SceneProductionPackageService (memory.production)
   ──> SceneShotPlanningService (+BeatToShotCompiler) ──> shot plan
   ──> SceneKeyframeGenerationService ──> FilmService/ComfyUI ──> AssetService ──> memory.film + disk
   ──> SceneAnimaticService ──> animatic video
   ──> SceneAggregateToBlenderSceneService (+camera presets, environment service)
       ──> BlenderSceneDTO ──> BlenderRunnerService ──> blender.exe run_scene.py ──> frames/log
   ──> SceneLayoutService ──> layout JSON + manifests (preview_dir authoritative)
   ──> SpeechGenerationService ──> speech/ dir + SpeechManifestService ──> SceneTimelineBuilderService
   ──> SceneTimelineService (timelines/tracks/clips)
   ──> SceneWorldStateBuilder ──> RenderGuidanceBuilder ──> BlenderWorldStateAdapter ──> payload
   ──> WorldRenderEvaluationService ──> evaluations
```

Upstream (read-only sources, no engine verbs for four of them):
```
manuscript files ──> manuscript_ir (spans/hashes/snapshots) ──> compiler ──> diagnostics/rewrite packets
   ──> story_state facade (canon/threads/truth) ──> book_state queries (MD reports)
   ──> knowledge_graph (index/subgraph/annotate) ──> narrative engine (graph/analysis/intents/map)
   ──> metadata engine (contracts/checks/suppressions/lexicon) ──> sdd/intent/text_structure/wiki
   ══> (PROPOSED: versioned read-only Narrative Export v1 — no direct imports by Video)
```

## 3. Import-time vs construct-time vs use-time (design-flaw map)

| Edge | When it binds | Verdict |
|---|---|---|
| `FilmDomainEngine.__init__` constructs 13 services eagerly | construct | flaw: always pays construction; failures deferred anyway (workflow/comfy/asset don't validate at construct). Target: lazyise ComfyUI + workflow validation. |
| `BlenderDomainEngine.__init__` hardcodes `timeout_seconds=300` | construct | flaw: no config knob. Target: budget param from Video `ResourceBudget`. |
| `WorldDomainEngine.__init__` imports `writer_film.world.*` | construct (lazy, inside `__init__`) | ok pattern, stale catalog text. Target: keep lazy, cut `writer_film` dep via Video-native builders. |
| `ThinkingDomainEngine._ensure_scene_kernel` imports `writer_ai.eck...` | first use | ok (lazy). Scoring services never wired — do not port the hole. |
| `SceneDomainEngine.__init__(runtime, film_service)` required positional | construct | flaw: hard coupling. Target: depend on export DTO + Provider, not live service. |
| `WorkflowService.load_workflow` / `ComfyUIClient.submit` / `AssetService.save_*` | first use | correct deferral; keep in Video adapter. |
| `PaintingDomainEngine` store-optional | construct | correct; keep store-optional in Video. |
| `LiVERVideoGenerationService.film_service=None` degrade | use | correct; keep as the extraction template. |

## 4. Cycles to break (extraction blockers until bounded)

1. film ↔ thinking (`render_scene_with_thinking` calls unwired thinking; thinking kernel imports film-flavoured ECK). Break: Video owns score→repair loop; Writer film path not ported.
2. scene → film_service (required) + film → thinking + prompt → film. Break: depend on Narrative Export DTO + Video Provider, never on live Writer services.
3. scene ↔ scene_graph (delegation) + scene_graph → bus. Break: Video consumes planned events as data; bus stays in Writer.
4. film ↔ scene via `seed_elatha_demo` + shared `AssetService`. Break: drop demo seed; converge asset storage on Video library/receipts.

## 5. Target dependency shape (Video, strangler)

```
Narrative Export v1 (JSON, versioned, read-only)
  ──> video planning (recipes/catalogue → ShotManifest/WorldBlock)
  ──> providers (jeveration/comfyui/offline-tts/etc. via GenerationRequest + budget)
  ──> execution (governed isolated-process + receipts)
  ──> rendering (ffmpeg/remotion) + evaluators (PASS/FAIL/NOT_EVALUATED)
  ──> registry/discovery/qualification (identity, no fabrication)
Writer keeps: canon (story_state/KG/book/narrative/metadata), literary services, bus/graph execution.
Boundary wrappers (temporary, removed on acceptance): export reader, provider shim, receipt bridge.
No dual permanent owners: each migrated capability has exactly one owner after acceptance.
```
