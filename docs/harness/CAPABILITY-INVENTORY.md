# VIDEO-HARNESS — Capability inventory (VH-00 work package B)

Classification per capability: where it lives, what backs it, and the
promotion decision. Evidence paths are relative to `C:\Projects\video`
unless stated otherwise.

## Production core (`src/video_runtime`, `src/video_cli`)

| Capability | Implementation | Backing | Decision |
|---|---|---|---|
| Canonical video representation | `models.py` — IR v0.3 | `tests/test_validation.py`, `examples/hello.json`, `video.json` | **Preserve** |
| Video planning | `planning.py` (+ `TemplatePlanner`, `CommandPlanner`) | `tests/test_planning_revision.py` | Extend (native adapters = R2b/VH-02+) |
| Bounded revision | `revision.py` — 7 opcodes, scene-bounded, preview-only | `tests/test_planning_revision.py` (reachability proofs) | **Preserve; extend carefully** |
| Deterministic validation | `validation.py` — 12 check codes | `tests/test_validation.py` | **Preserve** |
| FFmpeg rendering | `ffmpeg_renderer.py` + portable variant | `tests/test_ffmpeg_renderer.py`, `test_ffmpeg_integration.py`, `test_showcase.py`; VH-00 render verified by probe (see `VH-00-BASELINE.md`) | **Preserve** |
| Remotion rendering | `remotion_renderer.py` + `renderers/remotion/` (pinned 4.0.516) | `tests/test_showcase.py` (remotion path); `R1C_RENDERER_DECISION.md` | **Preserve** |
| Generation contracts | `providers.py` — replay/simulated/guarded, inference gated on `VIDEO_ALLOW_GENERATIVE_INFERENCE=1` | `tests/test_providers.py` | Extend substantially (adapters live in `video_models`, never here) |
| Evaluation | `evaluators.py` — PASS/FAIL/NOT_EVALUATED, no guessing | `tests/test_anime06.py` | Extend substantially |
| Cinematic representation | `cinematic.py` — `ShotManifest`, pose/anim, worlds/props/state | `tests/test_anime02/03/04.py` | Extend |
| Asset library | `library.py` — catalogue, recipes, knowledge, `materialize()` | `tests/test_anime07.py`, `tools/anime07/library/catalogue.json` | Extend; promote into planning |
| Persistent world state | `cinematic.WorldState/WorldBlock`, continuity checks | `tests/test_anime04.py`, `tests/test_anime08.py` | **Promote into production workflow** |

## Experimental tooling (`tools/` — reusable, never imported by runtime)

| Tool dir | Reusable content | Promotion target |
|---|---|---|
| `tools/anime02` | `puppet.py`, `run_shot.py`, `manifests/shot_*.json` — Blender sidecar + shot manifests | VH-04/VH-05 scene intelligence |
| `tools/anime03` | `extract_pose.py`, `retarget.py`, `rig_math.py` — pose extraction + retargeting | VH-05 conditioning |
| `tools/anime04` | `stance.py`, `ik_correct.py`, `make_world_shots.py` — contact/IK/worlds | VH-04 worlds, VH-05 geometry |
| `tools/anime05` | `gen_wan.py`, `gen_anim.py`, `gen_vace.py`, `bench_wan.py`, `fast_loop.py`, `evaluate.py`, `vlm_score.py` + model path references (Wan2.1-T2V/VACE, SD1.5, AnimateDiff, Qwen2.5-VL) | VH-02/VH-03 adapter + routing evidence; model paths fed VH-01 discovery |
| `tools/anime06` | `search.py`, `run_checks.py`, `make_revision.py`, `render_winner.py` — guided search | VH-12/VH-13 candidate loop |
| `tools/anime07` | `build_library.py`, `plan_with_library.py`, `search_guided.py`, `compare_ab.py`, `version_cup.py`, `library/catalogue.json` | VH-04 planning integration |
| `tools/anime08` | `build_film.py`, `assemble_film.py`, `continuity.py`, `evaluate_film.py`, `generate_audio.py`, `film_project.json`, `screenplay.md` — full film assembly | VH-08–VH-11 film production |
| `tools/infographic` | `build_project.py`, `build_v3.py` — infographic project builders | Keep as track tooling |
| `tools/svg01` | 10-script SVG asset pipeline (`generate→compose→finalize→validate→previews`) | VH-05 geometry assets |

## Local model installations (verified 2026-12-09, VH-01 discovery)

| Installation | Content | Status |
|---|---|---|
| `C:/tools/Jeveration` | `generate.py`, `image_to_image.py`, `dense_predict.py`, `app.py`; private `.venv` (Python 3.13.15, torch 2.7.1+cu128, CUDA available); LICENSE present | Installed; owner-demonstrated (smoke-tested by owner, not harness-qualified) |
| `C:/huggingface_models/hub` | Jeveration rev `48c66dce…` + SD1.5, Wan2.1-T2V-1.3B, Wan2.1-VACE-1.3B, Qwen2.5-VL-3B, Qwen3.5-4B, Qwen3-TTS, CLIP ViT-L/14, TA-TiTok tokenizer, misc (MiniLM, NER, GLiNER) | Cached; availability per-repo varies (several without `snapshots/`) |
| `.tools/anime05/models/` | sd15, animatediff-motion-adapter-v1-5, Qwen2.5-VL-3B-Instruct, Wan2.1-T2V/VACE-1.3B | Present (research-local) |
| `.tools/blender-4.5.16-windows-x64` | Blender 4.5.16 (+zip) | Present (ANIME-02 backend) |
| `C:/tools/theta` | Sibling directory, not inspected | Out of scope for VH-01 |

## Research documentation

`docs/research/VIDEO-ANIME-01…08`, `VIDEO-INFOGRAPHIC-01/03`,
`VIDEO-ANIME-LEDGER.md` — stage-gated write-ups with evidence. Preserved
and linked; the ANIME-05/06/07/08 reports are the primary sources for
VH-02/03/06/12 design.
