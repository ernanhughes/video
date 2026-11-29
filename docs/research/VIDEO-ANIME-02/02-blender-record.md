# 02 — Blender Installation and Compatibility Record

## Pinned release

- **Blender 4.5.16 LTS** (LTS until July 2027), Windows x64 portable ZIP.
- Source: `https://download.blender.org/release/Blender4.5/blender-4.5.16-windows-x64.zip` (official Blender download archive).
- SHA-256 (measured locally): `e258e90a1ebc14798ad65b3426bc5f11f5e0e013541c61cc7c3ee9bbf4ca0ce6`.
- License: GNU GPL (Blender). Our scripts/renders are our own work product; GPL applies to Blender itself.
- Install method: ZIP extraction to `C:\Projects\video\.tools\blender-4.5.16-windows-x64\` (portable, no admin, no registry, side-by-side safe). Disk: 887 MB extracted.
- Build verified: `blender.exe --version` → `Blender 4.5.16 LTS (hash 3f6797307da5 built 2026-11-10)`.

## Headless qualification

- `blender --background --python-expr "import bpy; print(bpy.app.version_string)"` → `4.5.16 LTS`. `bpy` fully available.
- Repeatable invocation: `blender.exe --background --python-exit-code 1 --python <script> -- <script args>`.
- **Arg-order finding (recorded for all future automation): `--python-exit-code` must precede `--python`.** Placed after, Blender evaluates args in order and the flag never arms — failures then exit 0. Verified both orders; fixed in `tools/anime02/run_shot.py` and covered by `test_blender_failure_propagates`.
- Cycles addon present. Render engine enum in 4.5 is `BLENDER_EEVEE_NEXT` (not `BLENDER_EEVEE`); builder tries the new id first with fallback. `scene.eevee.taa_render_samples` still valid.
- Backend used: EEVEE Next, 16 samples, 1280×720. No interactive use required for any render in this stage.

## Compatibility notes

- Python 3.13 host is irrelevant to Blender (ships its own Python); our Blender script uses stdlib+json only — no project deps inside Blender.
- GPU render on RTX 2060 worked out of the box (system-wide VRAM +~0.9 GB during render; Blender process VRAM modest). EEVEE fell back gracefully nowhere — no fallback was needed.
- Headless `bpy.ops` mesh primitives, `parent_set(type='BONE', keep_transform=True)`, keyframing, and `render(animation=True)` all work in background mode. Manual `matrix_parent_inverse` assignment does NOT (see `11-limitations.md`).
