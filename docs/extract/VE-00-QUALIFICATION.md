# VE-00 — Qualification

Ladder: S0 source-exists · S1 apparent-implementation (read, not run) · S2 executable (importable/instantiable/invocable with deps available) · S3 qualified (automated test + real artifact inspected). "Apparent" ≠ executable ≠ qualified. No inference was run in this audit (Writer mission ban + Video `VIDEO_ALLOW_GENERATIVE` gate).

## Per-candidate verdicts

### blender
- exists: yes (`domains/blender/engine.py`, `writer_external/blender/**`). importable: yes (light imports). instantiable: yes with config (`blender_path`, `config/blender`). invocable: `render_scene` requires Blender exe + valid DTO + output dir; `load_scene_from_json`/`load_template` invocable without Blender. deps: Blender exe (Video has `.tools/blender-4.5.16`; Writer default `C:/Program Files/Blender Foundation/Blender 5.1/blender.exe` or PATH). automated tests: Writer — none found (gap); Video — `test_anime02.py` incl. failure propagation (S3 in Video for backend behavior). real artifact: not generated here; Video VH-00 showcase + anime02 manifests are the inspected artifacts. limitations: hardcoded 300s (engine:77; runner default 300); no budget/receipt/cooldown; `output_dir` handling in scene preview ignores caller param (DeprecationWarning). → S2 (S3 in Video backend only).

### film
- exists: yes. importable: yes (pulls `writer_film`, `requests`). instantiable: yes — constructor always succeeds (correction to catalog "fail at init": WorkflowService/ComfyUIClient/AssetService constructors do no I/O; failure deferred to first `load_workflow`/`submit_workflow`/save). invocable: `compile_scene` (deterministic, no backend), list/select/store paths invocable with memory; `render_*`/`animate_*` require ComfyUI + workflows + asset dir. deps: ComfyUI server `127.0.0.1:8188`, workflow JSONs, checkpoints (best-effort name extraction), disk. automated tests: 3 integration files (excluded by default; NOT run here). real artifact: none generated here. limitations: eager 13-service construction; Elatha demo seed in engine; `render_scene_with_thinking` calls unwired thinking (guaranteed RuntimeError); prompt building by string concat in scene orchestration; exception-swallowing fallbacks in `plan_scene_for_workflow`. → S1 (S2 for compile/list paths with memory; full render path S1 until equivalence tests + artifacts).

### liver
- exists: yes. importable/instantiable: yes; `film_service=None` supported (engine:31-39). invocable: `build_proxy_only` + `generate_from_text` proxy path need only memory; backend path needs film_service. deps: none for proxy. tests: none found (gap). artifact: none here. limitations: backend failure returns ok=False with message (not exception) — callers must check `ok`. → S2 (proxy path); S1 (backend path).

### painting
- exists: yes. importable/instantiable: yes; store-optional verified (`lazy_factories:93-104`, engine:46-77). invocable: profile build/compare/register/get/dry-run invocable without store; `resolve_effective_style` returns None without store; `render_shot`/`apply_style` need strategy bodies verified. deps: none for profile/dry-run. tests: none found (gap). artifact: none here (dry-run manifest is inspectable without frames — recommended first artifact). limitations: strategy `render()` bodies not fully audited; `resolve_effective_style` scans full project list. → S2 (profile/compare/dry-run); S1 (frame painting).

### thinking
- exists: yes. importable: yes. instantiable: yes (all-None init). invocable: `run_scene_task` lazily builds kernel (needs `writer_ai.eck` + memory + config); `score/build_plan/apply_plan` ALWAYS raise RuntimeError today (`_ensure_services`, line 98); `build_prompt_smoke`/`echo` trivially invocable. deps: `writer_ai.eck.domains.film.*` for kernel. tests: none found. artifact: none. limitations: scoring path is a confirmed hole (commented-out wiring only). → S1 (kernel path) / S0 (scoring path — exists as stub that raises).

### scene (per-service spot-qualification)
- Parser/validators/autofills: S2 (pure, no backend). Aggregate/definition CRUD: S2 (needs memory). Translation: S2 (needs aggregate). Sync/materialize/packages/analysis/planning: S2 logic, S1 where film/model backend required. Keyframe/animatic: S1 (needs ComfyUI/ffmpeg impl check). Blender bridge: S2 build, S1 render. Layout: S2 (FS). Graph delegation: S1 (needs bus + aggregate).
- Flaws confirmed: keyword environment/camera heuristics (`_infer_environment_preset_from_translation`, `_infer_camera_bias_from_translation`); swallowed exceptions + single-shot fallback; string-concat prompt building; `output_dir`-ignored preview.

### world (video_world→`world`)
- exists: yes (159 lines). importable/instantiable: yes (lazy imports inside `__init__`). invocable: build/guidance/adapter need world_state rows; evaluate needs artifact metadata. deps: `memory.world_state`. tests/artifacts: none observed. → S1–S2 (code path apparent; needs memory-backed test).

### timeline / speech / define
- timeline: S2 (CRUD pass-through needs memory; logic trivial). speech: S2 generate (needs aggregate + TTS backend; pyttsx3 offline), S2 manifest/timeline rebuild, S2 preview (needs Blender). define: S2 (delegates) + readiness gate S2 (fail-closed `missing_aggregate` verified).

### Upstream sources
- narrative/metadata/episode/sdd/intent/compiler/text_structure/scene_graph engines: S1 (read; not executed here). `story_state`/`manuscript_ir`/`knowledge_graph`/`wiki`: S1 as facades/stores (NO engine.py — structural finding). Export-field HAVE/NEED in INVENTORY §C and NARRATIVE-EXPORT-CONTRACT.

### Video counterparts (baseline for equivalence)
- cinematic/ShotManifest/WorldBlock: S3 (tests `test_anime02/03/04`). library/recipes: S3 (`test_anime07`). providers (gated): S3 (`test_providers`) with inference disabled by default. evaluators: S3 (`test_anime06`). rendering ffmpeg: S3 (VH-00 probe-verified 15.7s showcase). registry/discovery/capabilities: S3 (VH-01 PASS). jeveration adapter/execution: specified (VH-02 spec), not yet qualified — do not claim. tools/anime02-08: S2–S3 as tooling (never imported by runtime; promotion only via adapters).

## What "qualified" requires (per migration)
Equivalence tests (focused, short; `--durations=10`; never the full suite by default; never long/model/integration unless the change targets that corpus or a release gate) + at least one real artifact per migrated path inspected on disk (frames/video/manifest/receipt) + recorded limitations. `tests/runtime/test_capability_resolution_corpus.py` (~2 min, `long`) is never a smoke test.
