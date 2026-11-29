# 05 — Cinematic Sidecar Contract

Implemented in `src/video_runtime/cinematic.py` (~120 lines, stdlib+pydantic only, no renderer imports). Blender and FFmpeg specifics stay in `tools/anime02/` and the existing renderers.

## Entities (minimal slice actually used)

- `CharacterRef {id, version, kind, skeleton[], costumes[], provenance}` + `.ref` (`id@version`).
- `MotionRef {id, version, kind, duration, fps, source_skeleton[], target_skeleton[], loop, root_motion, provenance}`.
- `CameraConfig {id, position[3], look_at[3], lens_mm, movement: static|push_in, movement_params{}}`.
- `AppearanceConfig {character_ref, costume, visible_accessories[]}`.
- `LightingConfig {preset, sun_energy, world_color}`.
- `OutputConfig {width, height, fps, frames, engine, samples}`.
- `ShotManifest {id, scene_id, duration, character?, motion?, appearance?, camera, lighting, output, environment_id, metadata{}}`.

## Validators (deterministic, no render needed)

- `appearance.character_ref` must equal `character.ref` (binding check).
- `appearance.costume` must be in `character.costumes` (unknown-costume rejected; negative-tested).
- `motion.target_skeleton` ⊆ `character.skeleton` (unsupported-mapping rejected; negative-tested).
- `resolve_scope(manifest, shot_id)` raises unless ids match (shot-scoped mutation; negative-tested).
- `load_manifest` raises `CinematicError` on missing/invalid files (negative-tested).

## Deliberately NOT built

No universal animation DSL, no skeleton topology registry beyond string lists, no camera intrinsics beyond lens_mm, no lip-sync/voice, no asset-library search. Those wait for demonstrated need. The `.blend` scene is a transient execution artifact (gitignored); the manifest is the durable source.
