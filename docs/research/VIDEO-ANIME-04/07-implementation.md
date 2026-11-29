# 07 — Implementation Record

## Pipeline

manifest (+world) → `build_world` (GLB import/empties/anchors/fixtures) → `apply_interaction` (neutral base or anim base; staged reach overlay via slerp; rigid prop carry baked per frame from hand matrices; release snap) → EEVEE → FFmpeg → report (now with `anim_sha256`).

## New/changed code

- `src/video_runtime/cinematic.py`: Anchor/PropAsset/EnvInstance/Environment/Attachment(+grasp_offset)/ReachEvent(STAGED-enforced)/WorldState/WorldBlock, `ShotManifest.world`, `LightingConfig.fill_energy`, `load_track` fps lift, `model_rebuild`.
- `tools/anime02/puppet.py`: `build_world`, fixtures, anchors, `apply_interaction`, rest `matrix_local` dump, env-aware lighting, `--assets-root`.
- `tools/anime02/run_shot.py`: `--anim-json` (+sha in report), `--assets-root`.
- `tools/anime03/rig_math.py`: `slerp`, `smoothstep`, `mat3_to_quat`.
- `tools/anime04/`: `make_world_shots.py` (5 manifests + continuity chain), `stance.py` (FK + stance), `ik_correct.py`, `measure.py`, fetch scripts.
- `tests/test_anime04.py`: 21 tests.

## Debug history (kept)

1. `puppet.py` IndentationError from a spliced `def` line (my edit) — caught by `ast.parse` before any render.
2. Fixture/instance ref mismatch (`floor@v1` vs `fixture:` prefix) — restructured dispatch on the prop asset, not the ref string.
3. `--python-exit-code` ordering (ANIME-02 lesson) held; failure test still green.
4. Blender CWD path trap (ANIME-02 lesson) held via absolute `--assets-root`.
5. Render filepath: W4's first framing put the camera outside the room (gray frames) — moved inside; W3's first closeup cropped the action — reframed; W5's dusk preset didn't apply (top-level vs environment lighting) — lighting now resolves from the environment block, plus a `fill_energy` channel so dusk reads as dusk (PSNR 21 dB vs day).
6. FK twist/root bugs (see `06-contact-ik.md`).
7. Nose-head lesson (ANIME-03) held: head stays spine-driven throughout.
