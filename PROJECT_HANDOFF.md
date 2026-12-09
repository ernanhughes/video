# VIDEO — Project Handoff for an Enhancing AI

> **How to use this document.** This is a complete, self-contained briefing on
> the `video` repository at `C:\Projects\video`, written so a capable AI with
> **no prior context** can design (and then implement) an enhancement to it.
> The human owner will describe the specific enhancement in **§2**. Everything
> after that is ground truth about the system as it exists today. Trust this
> file over your own guesses; verify against the listed source files before
> writing code.

---

## 1. The one-paragraph version

**`video` is an AI-native programmable video studio.** The editable program
that produces a video — scenes, layers, timing, animation, assets, narration —
is the primary artifact. MP4/WebM/GIF files are throwaway build outputs. The
canonical artifact is a validated JSON document (`VideoProject`); humans and
models generate and revise that document through typed contracts, and two
renderer backends (FFmpeg, Remotion) turn it into pixels. The slogan, repeated
across the docs, is:

> **The video is not the artifact. The editable program that produces the
> video is the artifact.**

## 2. Enhancement to design (OWNER FILLS THIS IN)

> The owner pastes the enhancement goal here before sharing this file.
> Example shape — delete these and write your own:
>
> - **Goal:** Add [capability, e.g. "a `video compare` command that renders two
>   candidate projects and records a pairwise human preference"].
> - **Why:** [what decision or workflow this unblocks]
> - **Must work with:** [e.g. existing `VideoProject` schema, FFmpeg path only]
> - **Must NOT change:** [e.g. renderer backends, canonical IR schema version]
> - **Acceptance:** [how we will know it works, e.g. "new tests pass, demo on
>   `examples/showcase/video.json`, docs updated"]
>
> If this section is still blank, ask the owner to fill it in before designing.

---

## 3. Pipeline (the whole system in one diagram)

```text
intent -> plan -> VideoProject -> validate -> preview/render -> revise -> evaluate
```

Concretely, in CLI terms (`video.cmd` / `venv\Scripts\video.exe`):

```text
video create "Explain gradient descent in 30s" -o gradient.json
video validate gradient.json            # deterministic, must pass before render
video render gradient.json -o out.mp4 [--renderer ffmpeg|remotion]
video revise gradient.json "..." --scene explain [--apply]   # preview-only unless --apply
```

Supporting loops around that spine: **generation orchestration** (typed
requests for image/video assets, budget-gated), **evaluation** (measurable
frame/pixel checks, deliberately modest), **cinematic sidecar** (Blender-based
character/animation research track), and a **versioned asset library**
(recipes + knowledge). Details in §§7–12.

## 4. Running it

- **Prereqs:** Python 3.12+, `ffmpeg` + `ffprobe` on PATH (media probing,
  validation, FFmpeg renders, evaluators). For the Remotion path: Node + npm,
  then `npm install` in `renderers/remotion`.
- **Setup:**
  ```bat
  cd C:\Projects\video
  python -m venv venv
  .\venv\Scripts\activate
  pip install -e ".[dev]"
  pytest
  ```
- **Launcher:** `video.cmd` at the repo root forwards everything to
  `venv\Scripts\video.exe` and preserves the caller's working directory (so
  relative asset/output paths resolve where you run it). Usage:
  ```bat
  video.cmd --help
  video.cmd new [path] [--title ...]
  video.cmd create "intent" -o video.json [--plan-output plan.json] [--planner-command ...]
  video.cmd show video.json
  video.cmd validate video.json
  video.cmd revise video.json "instruction" --scene <id> [--patch ... | --reviser-command ...] [--apply]
  video.cmd render video.json -o out.mp4 [--renderer ffmpeg|remotion]
  ```
- **Exit codes:** `create`/`revise` exit 2 on planner/reviser failure or bad
  usage; `render` exits 1 on validation failure, 2 on render error; bare
  `video` with no args prints help (typer `no_args_is_help`).

## 5. Repository map

```text
C:\Projects\video\
  video.cmd                    # console launcher (CLI-only, no lifecycle/server)
  pyproject.toml               # hatchling; package ernan-video 0.1.0; scripts: video = video_cli.main:app
  video.json                   # small root-level sample project (3 scenes, explain-gradient-descent)
  cultivation-app.json         # cultivation registry manifest (declares kind: cli)
  cac_adapter.py               # generated CAC read-only adapter (do not hand-edit generated block)
  ARCHITECTURE.md              # core proposition, IR/validation/render/eval/revision boundaries
  ROADMAP.md                   # R0..R5 milestone status (see §14)
  R1C_RENDERER_DECISION.md     # hybrid-renderer evidence + decision (see §9)
  PROJECT_HANDOFF.md           # this file
  src/
    video_cli/main.py          # ALL CLI commands (new/create/show/validate/revise/render)
    video_runtime/
      models.py                # canonical Video IR (VideoProject/Scene/Layer/Animation/Transition)
      planning.py              # VideoPlan + TemplatePlanner + CommandPlanner + project_from_plan
      revision.py              # RevisionPatch + 7 allowed opcodes + scene-bounded apply_revision
      validation.py            # deterministic structural checks -> ValidationReport
      project_io.py            # load_project / save_project (JSON)
      rendering.py             # Renderer protocol + RenderResult + render_project dispatcher
      ffmpeg_renderer.py       # full FFmpeg filter-graph compiler (~453 lines)
      portable_ffmpeg_renderer.py  # portable fade implementation (avoids xfade CFR gate)
      remotion_renderer.py     # shells out to npm run render with canonical JSON as input props
      media_probe.py           # ffprobe wrapper -> MediaInfo (used by validation)
      providers.py             # gated generation interface (replay/simulated/guarded; inference OFF by default)
      evaluators.py            # measurable frame/pixel checks -> PASS/FAIL/NOT_EVALUATED
      cinematic.py             # sidecar contracts: ShotManifest, pose/anim, worlds/props/state, library world-block
      library.py               # versioned asset/recipe/knowledge catalogue + materialize()
  renderers/remotion/          # TS composition: src/{composition,index}.tsx, src/{render,render-infographic,types}.ts                               # + src/infographic/{Infographic,schedule,sprites,verify-schedule}.ts
                               # pins remotion 4.0.516; README explains install/render/typecheck
  examples/
    hello.json                 # minimal 2-scene text/shape project (schema_version 0.2)
    showcase/                  # representative 4-scene project: text+shape+image+video+audio,
                               # transforms/easing/cross-fades; assets via generate_assets.py (deterministic)
    infographics/irish-war-losses/  # infographic track: configs, SVG asset set, built mp4/png/webm/gif
  tools/                       # research/experiment scripts (NOT runtime; see §11)
    anime02/  puppet.py, run_shot.py            # Blender sidecar + shot manifests
    anime03/  extract_pose.py, retarget.py, rig_math.py  # pose extraction + retargeting
    anime04/  stance.py, ik_correct.py, make_world_shots.py  # contact/IK/worlds
    anime05/  gen_wan.py, gen_anim.py, gen_vace.py, bench_wan.py, evaluate.py, ...  # model-gen bench
    anime06/  search.py, run_checks.py, make_revision.py, render_winner.py  # guided search + checks
    anime07/  build_library.py, plan_with_library.py, search_guided.py, compare_ab.py, ...  # library loop
    anime08/  build_film.py, assemble_film.py, continuity.py, evaluate_film.py, generate_audio.py, ...  # film assembly
    infographic/ build_project.py, build_v3.py  # infographic project builders
    svg01/    generate/compose/finalize/validate/previews/...  # SVG soldier-figure asset pipeline
  tests/                       # pytest, pythonpath=["src"]; see §13
  docs/research/               # VIDEO-ANIME-01..08, VIDEO-INFOGRAPHIC-01/03, LEDGER (see §12)
  assets/ build/ .tools/ .aitest/  # scratch/build outputs, tooling
```

## 6. Canonical IR (`src/video_runtime/models.py`, schema_version `0.3`)

The IR is renderer-neutral by law (§15.1). Nothing in it names FFmpeg filters,
React components, Remotion APIs, or model providers. New concepts enter only if
proven generally necessary (the showcase's question 5, §8).

**Top level — `VideoProject`**

| Field | Type | Notes |
|---|---|---|
| `schema_version` | str | `"0.3"` |
| `title` | str | required, non-empty |
| `canvas` | Canvas | default 1920×1080 @ 30 fps |
| `scenes` | list[Scene] | ordered |
| `metadata` | dict | free-form (planner name, intent, plan_schema_version…) |

Derived: `duration = Σ scene.duration − Σ transition_out.duration` over all
scenes except the last (transitions overlap; they are not additive).

**`Canvas`**: `width>0`, `height>0`, `fps` in (0, 240].

**`Scene`**: `id` (non-empty), `duration>0`, `layers`, `transition_out`
(default `cut`/0), `metadata` (convention: `background`, `purpose`).

**`Layer`** (all fields with defaults unless noted):

| Field | Meaning / constraint |
|---|---|
| `id` | required; **project-unique** (enforced at plan + validate time) |
| `kind` | `text\|image\|video\|shape\|audio\|chart\|simulation\|generated` |
| `start`, `duration` | seconds; layer must fit inside its scene (`start+duration ≤ scene.duration`) |
| `source` | required for image/video/audio; project-relative path resolved against the project file's parent dir |
| `source_start` | only valid for video/audio |
| `loop` | only valid for image/video/audio |
| `fit` | `contain\|cover\|stretch` |
| `volume` | 0–4; only meaningful for audio (validator rejects non-audio layers with `volume != 1.0`) |
| `text` | required for text layers |
| `properties` | free-form visual dict: `x, y, align, font_size, color, width, height, opacity…` (convention, not schema) |
| `animations` | list[Animation]; each must fit inside its layer |

**`Animation`**: `property ∈ {opacity, x, y, scale, rotation}`,
`from_value → to_value` floats, `start ≥ 0`, `duration > 0`,
`start+duration ≤ layer.duration`, `easing ∈ {linear, ease_in, ease_out, ease_in_out}`.

**`Transition`**: `cut` requires `duration == 0`; `fade` requires
`duration > 0`. A fade must be shorter than its own scene; the final scene
cannot transition (validator flags `terminal_transition`).

**Minimal example** (`examples/hello.json`, abridged — full file is 108 lines):

```json
{
  "schema_version": "0.2",
  "title": "Hello Video",
  "canvas": {"width": 1280, "height": 720, "fps": 30.0},
  "scenes": [{
    "id": "scene-01", "duration": 4.0,
    "layers": [{
      "id": "title", "kind": "text", "start": 0.0, "duration": 4.0,
      "text": "The video is source code.",
      "properties": {"x": 640, "y": 315, "align": "center", "font_size": 58, "color": "white"},
      "animations": [{"property": "y", "from_value": 760, "to_value": 315,
                      "start": 0.0, "duration": 0.8, "easing": "linear"}]
    }],
    "transition_out": {"kind": "fade", "duration": 0.5}, "metadata": {}
  }]
}
```

Also see: root `video.json` (3-scene template output) and
`examples/showcase/video.json` (the full-featured reference: image, video,
audio, transforms, cross-fades).

## 7. Planning — intent to project (`planning.py`, 204 lines)

- **`VideoPlan`** (schema_version `0.1`): `title, intent, canvas, scenes`
  (≥1). `PlannedScene`: `id, purpose, duration, layers, transition_out`.
  `PlannedLayer` mirrors `Layer` minus identity constraints. Plan-level
  validator enforces unique scene ids and project-unique layer ids.
- **`project_from_plan(plan)`**: mechanical translation
  `VideoPlan → VideoProject`; scene `purpose` moves into `metadata`, plan
  metadata records planner name + intent + plan schema version.
- **`TemplatePlanner`** (name `"template"`): deterministic bootstrap used when
  no model backend is configured. Always emits the same 3-scene text/shape
  project (hook → explain → close, 12 s, two 0.5 s fades). It is a test
  fixture and fallback, **never a substitute for an AI planner**.
- **`CommandPlanner(command)`** (name `"command"`): the external-model seam.
  It sends a JSON request on **stdin** — `{task: "plan_video", intent,
  output_schema: <VideoPlan JSON Schema>, constraints: {canonical_ir_only,
  renderer_code_forbidden, layer_kinds, animation_properties, easing,
  transition_kinds}}` — runs `shlex.split(command)` via subprocess, and parses
  **stdout** as one `VideoPlan` JSON object. Non-zero exit or bad JSON →
  `PlannerError`. **No provider SDK, no API keys, no network code live in the
  runtime** — the model is always somebody else's process behind this pipe.
- CLI: `video create INTENT -o OUT [--plan-output PLAN] [--planner-command CMD]`.

## 8. Revision — bounded editing (`revision.py`, 165 lines)

The long-term invariant: *"slow the labels in scene 3" must not rewrite
unrelated scenes.* Enforcement is structural, not prompt-based:

- **`RevisionPatch`**: `schema_version "0.1"`, `scene_id` (the ONE scene that
  may change), `instruction`, `operations` (≥1).
- **Only 7 opcodes exist** (`PatchOperationKind`); nothing else can be expressed:

| Opcode | Requires | Effect |
|---|---|---|
| `set_scene_duration` | value | scene.duration |
| `set_scene_metadata` | key, value | scene.metadata[key] |
| `set_layer_text` | layer_id, value | layer.text |
| `set_layer_start` | layer_id, value | layer.start |
| `set_layer_duration` | layer_id, value | layer.duration |
| `set_layer_property` | layer_id, key, value | layer.properties[key] |
| `replace_layer_animations` | layer_id, animations[] | whole animation list |

- `apply_revision` deep-copies the project, applies ops **only inside the
  named scene** (`_find_layer` raises if the layer isn't in that scene),
  records a `RevisionChange(path, before, after)` per mutation with paths like
  `scenes.explain.layers.label.duration`, then **revalidates the whole project**
  (`VideoProject.model_validate`) — a patch that yields an invalid project is
  rejected with `RevisionError`.
- **`CommandReviser`** mirrors `CommandPlanner`: stdin gets
  `{task: "revise_video_scene", scene_id, instruction, scene (dumped),
  project_context (title/canvas/duration/scene_ids), output_schema: <RevisionPatch
  schema>, constraints: {target_scene_only, existing_layers_only,
  allowed_operations, renderer_code_forbidden}}`; stdout must be one
  `RevisionPatch`; a patch naming the wrong scene is rejected even if it
  parses.
- CLI: `video revise PATH "instruction" --scene ID [--patch file | --reviser-command CMD] [--apply]`.
  **Preview-only by default** — prints the structural diff; persists only with
  `--apply`. Tests prove revisions cannot reach layers outside the bounded scene.

## 9. Validation (`validation.py`, 91 lines) — deterministic, pre-render gate

`validate_project(project, project_path?, probe_assets?) → ValidationReport{issues[]}`
with `ok == no severity=="error"`. Render refuses to run unless `ok`. Checks:

| Code | Meaning |
|---|---|
| `duplicate_scene_id` / `duplicate_layer_id` | id uniqueness (layer ids project-wide) |
| `terminal_transition` | last scene must not transition out |
| `transition_too_long` | fade duration must be < its scene duration |
| `layer_outside_scene` | `start+duration` must fit in scene |
| `animation_outside_layer` | animation must fit in layer |
| `missing_asset` | image/video/audio `source` doesn't resolve (project-relative) |
| `media_probe_failed` | ffprobe error on the asset |
| `missing_video_stream` / `missing_audio_stream` | wrong asset kind |
| `media_too_short` | non-looped video/audio `source_start+duration` exceeds probed duration |
| `empty_project` | warning when there are no scenes |

CLI prints `ERROR <code> <path>: <message>` per issue; `OK` when clean.
Media probing uses `media_probe.py` (`MediaInfo{path,duration,width,height,has_video,has_audio}`).

## 10. Rendering — the adapter boundary

- **Protocol** (`rendering.py`, 40 lines): `Renderer{name, render(project,
  output_path, source_root) → RenderResult{output_path, renderer, duration}}`.
  `render_project(...)` dispatches on `renderer=` name; unknown names raise
  `UnknownRenderer`. The CLI validates first, then renders with
  `source_root = <project file's parent>` (so relative `source` paths work).
- **Decision: hybrid** (`R1C_RENDERER_DECISION.md`). FFmpeg owns media
  services; Remotion owns visual composition/preview. Both consume the same
  canonical `VideoProject`; neither leaks into the IR.

| Area | FFmpeg | Remotion |
|---|---|---|
| Media probing / trim / loop / mux / audio / final encode | ✅ preferred | not its job / good |
| Typography / layout / transforms / easing / scene composition | low-level expression compiler | ✅ preferred (direct CSS/frame math, React composition) |
| Interactive preview / future editor UI | poor fit | ✅ core capability |

- **`ffmpeg_renderer.py`** (~453 lines): compiles scenes to a filter graph —
  scene-local visual graphs, x/y animation + easing expressions, opacity /
  animated scale / rotation, concatenation, transition handling, audio fades,
  filter-label management. H.264 MP4 out, plus render diagnostics.
  Rendering a feature the IR names but the renderer hasn't implemented is an
  explicit error, not silent drift.
- **`portable_ffmpeg_renderer.py`** (default `"ffmpeg"`): subclasses the above
  and reimplements scene fades as explicit trimmed/blended overlap
  (`trim`+`setpts`+`blend`+`concat`) because FFmpeg 7.1 Windows builds expose
  undefined link-level frame-rate metadata that makes `xfade` reject streams.
  Single scenes are normalized through `fps,fps=…,format=yuv420p`.
- **`remotion_renderer.py`** (64 lines): writes the canonical project JSON to
  a temp file, runs `npm run render -- <project> <output>` in
  `renderers/remotion`, deletes the temp file, surfaces the last 20 lines of
  output on failure. The TS side (`composition.tsx`, `render.ts`,
  `types.ts` mirroring every IR enum, infographic components) maps scenes →
  overlapping `Sequence`s, text → styled DOM, shapes → DOM, image → `Img`,
  video → `OffthreadVideo`, audio → `Audio`, animations → frame-derived CSS.
  Nothing is translated into a new persisted format.

## 11. Generation, evaluation, library, cinematic sidecar

**Providers (`providers.py`, 164 lines) — generation is budget-gated and OFF by default.**
`GenerationRequest{id, kind: image|video, prompt, reference_images,
source_media, conditioning, duration_s/width/height/frames, seed, budget{max_wall_s,
max_cost_usd}, provider?}` carries a `fingerprint` (sha256 of the request minus
id/budget/provider). `GenerationResult{request_id, status:
pending|running|succeeded|failed|cancelled|timeout|refused, outputs[],
provenance{provider, model?, seed?, params, recorded, simulated}, cost{wall_s,
dollars}, error?}`. Three providers exist: **`ReplayProvider`** (serves
recorded fixtures from `<root>/<request_id>.json`, stamps `recorded=True`),
**`SimulatedProvider`** (labeled synthetic stand-in, `simulated=True`, never
real media), **`GuardedProvider`** (wraps any real provider: refuses unless
`allow_inference=True` **and** env `VIDEO_ALLOW_GENERATIVE_INFERENCE=1`, and
enforces the wall-clock budget). `tools/anime05/gen_wan.py` etc. are
*reference CLI scripts only* — no runtime adapter shells out to them.

**Evaluators (`evaluators.py`, 345 lines) — deliberately modest.**
`CheckResult{check, examined, status: pass|fail|not_evaluated, value?,
threshold?, detail}`. Philosophy: only checks with reliable measurable signals
are implemented; anything unmeasurable reports `NOT_EVALUATED`, never a guess.
Checks: `media_probe/resolution/frame_count`, `character_presence/framing`
(matte-based), `lighting_consistency` (luma jumps ≤ 6.0), `object_visibility /
object_placement / object_follows_hand` (ceramic-cup pixel heuristic),
`unrelated_preservation` (mean abs diff in unmasked regions ≤ 6.0),
`foot_slide` (stance-foot path ≤ 0.05 m from anim asset), `state_continuity`
(teleport ≤ 0.05 m via `cinematic.WorldState`), `book_visibility`
(teal-spine heuristic). `evaluate()` runs the suite over rendered frames/mp4
(+ optional matte dir, base frames, anim/rest assets). VLM-based scoring lives
only in `tools/anime05/vlm_score.py` as a bench tool, not a runtime verdict.

**Cinematic sidecar (`cinematic.py`, 373 lines) — VIDEO-ANIME-02..08.**
Versioned, renderer-independent contracts where Blender is an *execution
backend* (the `.blend` is never canonical): `ShotManifest` (binds `scene_id`,
pins `CharacterRef`/`MotionRef` by `id@version`, camera, appearance, lighting,
output incl. EEVEE/CYCLES + matte passes, environment, optional `WorldBlock`);
`PoseTrack`/`AriaAnim` (model-independent motion); `PropAsset`/`Environment`/
`EnvInstance`/`Anchor[SURFACE|GRASP|SIT|HINGE|PLACEMENT]`/`WorldState`
(pickup/release/teleport rules)/`WorldBlock`/`Attachment`/`ReachEvent`
(explicitly `STAGED-PROCEDURAL-REACH`, never extracted motion). Shot-scoped
mutation only (`resolve_scope`).

**Library (`library.py`, 222 lines) — ANIME-07.**
One JSON catalogue + typed accessors, no database: `AssetEntry{id, version,
kind: character|motion|costume|environment|prop|rig|recipe|knowledge,
path|inline, sha256, tags, provenance}`; `Recipe{id, kind: walk|interaction|
closeup|detail, matches[] (intent keywords), template, requires[] (slot
names), knowledge[], uses_character}`; `KnowledgeEntry{id, claim, evidence,
tags, confidence}`; `Catalogue.get/find/knowledge_for/recipe_for/verify`
(hash + duplicate checks). `materialize(recipe_id, scene_id, slots)` fills a
recipe template from catalogue assets + `knowledge:`-tagged defaults into a
canonical `ShotManifest`. Live example: `tools/anime07/library/catalogue.json`
+ `plan_with_library.py`; A/B evidence in `tools/anime07/manifests/`.

## 12. Tools and research docs (context, not runtime)

`tools/` scripts are experiment harnesses — import nothing from them into
`src/`; the dependency arrow points tools → runtime, never the reverse:

| Tool dir | Role |
|---|---|
| `anime02` | Blender sidecar: procedural puppet + `run_shot.py` over `manifests/shot_*.json` |
| `anime03` | pose extraction + retarget math (`rig_math.py`) to the Aria skeleton |
| `anime04` | worlds/props, IK correction, stance analysis, world-shot builder |
| `anime05` | generative bench: Wan/SD1.5/VACE gen scripts, fast loop, VLM scoring, revisions |
| `anime06` | evaluator qualification + candidate search + revisionmaker |
| `anime07` | library builder, library-guided planning/search, A/B compare |
| `anime08` | end-to-end film: spec → screenplay → shots → continuity → audio → assembly |
| `infographic` | builds `VideoProject`s for the Irish-war-losses infographic (+v3) |
| `svg01` | SVG soldier-figure asset pipeline (generate→compose→finalize→validate→previews) |

`docs/research/` holds the stage-gated write-ups that justify every track:
`VIDEO-ANIME-01` (repo inventory → architecture decision) through `VIDEO-ANIME-08`
(full-film assessment), plus `VIDEO-INFOGRAPHIC-01/03` and
`VIDEO-ANIME-LEDGER.md`. Each stage has numbered `*.md` (method, results,
reproducibility, economics, limitations, decision) + `evidence/`. **An
enhancing AI working in one of these areas should read that area's
`docs/research/...` folder first** — it records what was tried, measured, and
decided, including dead ends.

## 13. Tests (pytest, `pythonpath=["src"]`, run `pytest` from root)

| File | Covers |
|---|---|
| `test_validation.py` | structural validation rules |
| `test_planning_revision.py` | planner output, patch application, bounded-scene enforcement |
| `test_ffmpeg_renderer.py` | filter-graph command generation (no binary needed) |
| `test_ffmpeg_integration.py` | executable FFmpeg smoke tests (needs ffmpeg) |
| `test_portable_ffmpeg_renderer.py` | portable fade composition |
| `test_showcase.py` | end-to-end showcase render (CI gate) |
| `test_providers.py` | provider contracts — no inference, no GPU |
| `test_anime02.py` | sidecar contracts + Blender failure propagation (no full render) |
| `test_anime03.py` | motion representation, retarget math, negatives, replay |
| `test_anime04.py` | world contracts, state machine, continuity, IK |
| `test_anime06.py` | evaluator contracts, synthetic defects, revision locality |
| `test_anime07.py` | library integrity, recipes, knowledge, reuse evidence |
| `test_anime08.py` | film manifests, project, continuity, revisions, outputs |
| `test_infographic.py` | infographic configs, schedule, outputs, integration |

## 14. Roadmap status — where an enhancement fits

- ✅ **Done:** R0 (source model), R1a–R1b.2 (deterministic visual core, motion,
  multimedia, transforms, showcase), R1c (hybrid renderer decision), **R2a**
  (typed `VideoPlan`, template + command planners, typed `RevisionPatch`,
  command reviser, structural diff, preview-only revise, full revalidation).
- ⬜ **Open — prime enhancement territory:**
  - **R2b** native model adapters (provider-neutral request/response, first
    local + hosted adapters, structured-output retry/repair, prompt/version
    fingerprints, planner/reviser tracing)
  - **R2c** generated-asset orchestration (typed generation requests as plan
    state, deterministic asset IDs + provenance, materialize-before-validate)
  - **R2d** editor loop (preview candidate, accept/reject/revert, revision
    history, preference-data capture)
  - **R3** evaluation + candidates (`compare`, specialist evaluators for
    clarity/pacing/composition/motion/typography, preference corpus, human
    accept/reject capture)
  - **R4** improve loop (`inspect → hypothesize → candidates → render →
    validate → rank → accept/reject`) — the north-star `video improve`
  - **R5** learned taste (preference rankers, reference pools, author/style
    profiles; fine-tuning/RL only when the corpus justifies it)
- North-star CLI (README): `create → validate → render --renderer remotion →
  revise → compare → improve`.

## 15. Hard invariants — the enhancing AI MUST follow these

1. **IR stays renderer-neutral.** No FFmpeg/React/Remotion/provider syntax in
   `models.py`, `planning.py`, or `revision.py`. Renderer adapters translate;
   the IR never mentions them.
2. **Models target constrained schemas, never renderer APIs.** Planner output
   = `VideoPlan`; reviser output = `RevisionPatch`. (R2 implication, §10.)
3. **Revision stays scene-bounded.** New opcodes need a design reason;
   cross-scene mutation is a bug until the roadmap says otherwise. Full-project
   revalidation after every patch.
4. **Preview before persist.** New mutating commands default to showing the
   diff; `--apply` (or equivalent) gates writes.
5. **Validate before render.** New render paths go through `validate_project`.
6. **Deterministic validation first, subjective judgment in evaluation.**
   Never put taste in the validator; never report a guess from an evaluator
   (`NOT_EVALUATED` exists for exactly this).
7. **Generation stays gated.** Real inference behind `GuardedProvider`-style
   authorization; replay/simulated results carry `recorded`/`simulated`
   provenance. No provider SDKs or keys in `src/video_runtime`.
8. **Edits become data.** Accept/reject outcomes should be capturable as
   preference records (R2d/R3), not discarded.
9. **Schema versions are explicit.** Bumping `VideoProject`/`VideoPlan`/
   `RevisionPatch` versions requires migration reasoning, not silent drift
   (note `hello.json` is still `0.2` while the code is `0.3` — handle, don't
   ignore, version skew).
10. **Tests for new behavior; showcase still renders.** Add focused tests next
    to the change; keep the `examples/showcase` CI render green.

## 16. Suggested reading order for the enhancing AI

1. This file, then the filled-in §2.
2. `README.md` → `ARCHITECTURE.md` → `ROADMAP.md` → `R1C_RENDERER_DECISION.md`.
3. `src/video_runtime/models.py` → `src/video_cli/main.py` (both short).
4. The module(s) for the enhancement area: `planning.py` / `revision.py` /
   `validation.py` / `rendering.py` + one renderer / `providers.py` /
   `evaluators.py` / `cinematic.py` + `library.py`.
5. The relevant `docs/research/VIDEO-*` folder and `examples/` project.
6. The neighboring `tests/test_*.py` to match style before writing code.

## 17. Glossary (controlled vocabularies — use exactly these strings)

- **Layer kinds:** `text, image, video, shape, audio, chart, simulation, generated`
  (`chart/simulation/generated` are reserved in the enum; no renderer handles
  them yet — extending one of these is a legitimate enhancement with an
  explicit-renderer-error to remove).
- **Animation properties:** `opacity, x, y, scale, rotation` ·
  **Easing:** `linear, ease_in, ease_out, ease_in_out` ·
  **Transitions:** `cut, fade` · **Media fit:** `contain, cover, stretch`.
- **Revision opcodes:** `set_scene_duration, set_scene_metadata,
  set_layer_text, set_layer_start, set_layer_duration, set_layer_property,
  replace_layer_animations`.
- **Validation severities:** `error` (blocks render), `warning`.
- **Generation status:** `pending, running, succeeded, failed, cancelled,
  timeout, refused` · **Evaluation status:** `pass, fail, not_evaluated`.
- **Key terms:** *canonical IR* (§6); *bounded revision* (§8); *hybrid
  renderer* (§10); *recipe/knowledge/materialize* (§11); *preference data*
  (accepted/rejected revisions or candidate comparisons saved for future
  ranker training, R2d/R3/R5).
