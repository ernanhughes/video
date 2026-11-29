# 01 — Repository Capability Inventory

Verified 2026-11-27 on local checkouts. Distinguishes **verified runtime** from **docs-only**.

## 1. `video` — proposed production engine ✅ verified

- **Location:** `C:\Projects\video`. **Tests:** 26 passed (`pytest -q`, ~18 s).
- **Canonical IR** (`src/video_runtime/models.py`): `VideoProject { schema_version 0.3, title, canvas{width,height,fps}, scenes[], metadata }`. `Scene { id, duration, layers[], transition_out, metadata }`. `Layer { id, kind, start, duration, source?, source_start, loop, fit, volume, text?, properties{}, animations[] }`.
  - `LayerKind`: text, image, video, shape, audio, chart, simulation, generated. **No character/rig/motion/camera kinds yet** — extension point.
  - `Animation { property: x|y|opacity|scale|rotation, from/to, start, duration, easing }`. 2D-composition grade; no skeletal pose, no camera intrinsics, no lip-sync.
  - `Transition`: cut | fade. Duration math: project duration = sum(scenes) − sum(overlaps).
- **Planning** (`planning.py`): `VideoPlan -> VideoProject` via `project_from_plan`. `TemplatePlanner` deterministic fallback. `CommandPlanner` takes external command on stdin (`{intent, output_schema, constraints}`), expects one `VideoPlan` JSON on stdout. Provider-agnostic — no model SDK in runtime. This is the seam an AI Director plugs into.
- **Revision** (`revision.py`): `RevisionPatch { scene_id, instruction, operations[] }` with 7 ops (set scene duration/metadata, set layer text/start/duration/property, replace animations). `apply_revision` deep-copies, restricts to one scene, revalidates to `VideoProject`. CLI defaults to preview-only diff. Provenance: no prompt/version fingerprints yet (R2b gap).
- **Validation** (`validation.py`): duplicate IDs, layer-in-scene bounds, animation-in-layer bounds, terminal-transition rule, asset existence + ffprobe stream/duration checks. Subjective quality explicitly out of scope (correct separation).
- **Rendering** (`rendering.py`, `portable_ffmpeg_renderer.py`, `remotion_renderer.py`, `ffmpeg_renderer.py`):
  - `Renderer` protocol + `get_renderer("ffmpeg"|"remotion")`. Hybrid decision (R1c) stands: Remotion = composition/preview/typography, FFmpeg = probe/trim/loop/audio/encode/finalize. Same `VideoProject` feeds both.
  - Portable FFmpeg path avoids xfade CFR-metadata failure on Windows FFmpeg 7.1 by explicit trim/blend/concat. Text via explicit font + `geq` per-frame T.
- **CLI** (`src/video_cli/main.py`): `new | create | show | validate | revise | render`. `create --planner-command`, `revise --scene --reviser-command/--patch --apply`.
- **Examples:** `examples/showcase/` (4-scene, text+shape+image+video+audio, fades, generated assets via `generate_assets.py`), `examples/hello.json`.
- **Gaps for anime:** no asset registry, no character/motion/environment schemas, no camera/lighting model, no evaluator/ranker (`compare`/`improve` in README north-star are not CLI commands yet), no prompt tracing.

## 2. `youtube-videos` — editorial reference ✅ present, not a renderer

- **Location:** `C:\Projects\youtube-videos`. Modules: `core/` (engine, registry, storage, review, events, config), `plugins/` (builtin, code_engine, evidence_engine), `code/` (inventory, planner, execute, sandbox, scenes), `evidence/` (extract, match, assess, report, sources).
- **Transferable patterns:**
  - Staged plugin pipeline (`config/workflow/*.yaml`, `allow_distributions` + `allow_external_ids`) — model for a future shot-production pipeline where each stage is inspectable.
  - Human approval gate: SHA-256 over editable drafts; edit-after-approve invalidates; run resumes only after re-approval. Direct precedent for a **shot-acceptance gate**.
  - YT02 sandbox: disposable non-root container, no network, read-only root, bounded resources; failures stay failures (`execution_unavailable` honest status). Precedent for honest render-failure reporting.
  - YT03 evidence engine: offline-by-default retrieval, claim → source spans, `SUPPORTED_DIRECT` only via machine-checkable evidence, `strict_verified_label` blocks packaging. Precedent for **continuity validation** (prop in hand must have acquiring action).
  - Event log in `.ytv/state.sqlite3` + optional ZMQ PUB — precedent for planner/reviser tracing (R2b need).
- **Not transferable as-is:** no timeline, no compositor, no encoder path (YT04 planned, not built). Do not route anime rendering through it.

## 3. `AI-Auto-Video-Generator` — ❌ not found locally

- No directory under `C:\Projects`. Could not inventory code, schemas, or asset handling. Any claim that it is a "reference implementation for automated storytelling" is **unverified in this stage**. Action: either check out the GitHub URL in an isolated worktree for read-only audit, or drop it from the architecture until then. Nothing in ANIME-02 depends on it.

## Integration boundaries (proposal, not code)

- Keep `video` as the **only canonical project IR**. Cinematic production lives in **sidecar artifacts** (`CharacterAsset`, `MotionClip`, `Environment`, `CinematicShot`) that are versioned, validated independently, and *referenced* from `VideoProject` layers/metadata — never by embedding renderer code in the IR.
- `youtube-videos` contributes workflow ideas (gates, provenance, evidence) — no code dependency.
- Next verification: read-only audit of `AI-Auto-Video-Generator` GitHub HEAD + license check before citing it further.
