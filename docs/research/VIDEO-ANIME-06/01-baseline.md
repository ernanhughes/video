# 01 — Baseline Verification

Entry state (2026-11-30, before ANIME-06 changes):

- Suite: 74/74 pass (`pytest -o addopts=""`). Kept green after every edit.
- Preserved: canonical VideoProject, Remotion/FFmpeg paths, cinematic
  sidecars, Aria + cafe@v1, walk-sands anim (`9aaa94f2…`), aria rest pose
  (`dde2d95f…`), ANIME-05 models/outputs/evidence (not deleted, per amendment).
- Added this stage: `src/video_runtime/providers.py` (provider contracts,
  replay/simulated/guarded adapters), `src/video_runtime/evaluators.py`
  (quality checks), `tools/anime06/*` (checks, search, revision),
  `tests/test_providers.py` (7), `tests/test_anime06.py` (7).
- No generative inference was executed (Wan/VACE/AnimateDiff untouched; no
  downloads; no paid services). All new GPU use = Blender renders only
  (revision 57 s, candidate preview 11 s at 640×360).
- aitest harness flake unchanged (documented since ANIME-04; counts verified
  via bypass/XML).
