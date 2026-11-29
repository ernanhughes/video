# 01 — Baseline and Environment Report

Recorded 2026-11-27, `C:\Projects\video`, Windows PowerShell.

## Repository status (before changes)

- `git status`: clean except untracked `docs/` (ANIME-01 dossier, uncommitted per no-commit rule) and later ANIME-02 work.
- HEAD: `551f29d aiotest config`; R2a complete.
- Existing suite: **26 passed** (`pytest -q`, ~5 s) before any ANIME-02 change.

## Hardware (measured)

- GPU: NVIDIA GeForce RTX 2060, 12288 MiB total, ~6900 MiB free at idle, driver 591.44.
- CPU: 12th Gen Intel i9-12900KF, 16 cores / 24 logical.
- RAM: 130932 MB total, ~75784 MB available.
- Disk: ~1.9 TB free on C:.
- FFmpeg: 9.0.1-full (gyan build). Python: 3.13.15 (venv + system). Node present (Remotion path untouched).
- Blender: absent at stage start (installed during this stage, see `02-blender-record.md`).
- Torch / PyTorch: not installed; not used. MediaPipe/Unreal/MoCap: not installed per stage budget.

## Working directories (all gitignored, never committed)

- `.tools/blender-4.5.16-windows-x64/` — portable Blender (887 MB).
- `.tools/blender-4.5.16-windows-x64.zip` — installer archive (398 MB, kept for hash re-verification).
- `.tools/anime02/{baseline,camera2,winter,street,replay,integration}/` — frames, MP4s, reports (~50 MB renders).
- Total ANIME-02 local footprint: ~1.47 GB, all outside version control.

## Semantics preserved

- No change to `VideoProject`, validation, Remotion/FFmpeg renderers, planner/reviser contracts.
- Only addition to runtime: new module `src/video_runtime/cinematic.py` (sidecar contracts; no renderer imports).
- New tests: `tests/test_anime02.py` (9 tests). Full suite after: **35 passed**.
