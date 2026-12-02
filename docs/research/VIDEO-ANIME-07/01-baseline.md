# 01 — Baseline Verification

Entry: 88/88 tests, ANIME-06 accepted, zero-inference policy in force.

Preserved: VideoProject + renderers + cinematic sidecars + provider gate
(`VIDEO_ALLOW_GENERATIVE` default off) + all prior assets/evidence.

Added: `src/video_runtime/library.py` (catalogue, recipes, knowledge,
materialization), `tools/anime07/*` (library build, A/B planners, guided
search, versioning, winner renders), `tests/test_anime07.py` (10 tests),
promoted `assets/` (animation, rig, thumbnails).

Generative inference: 0 s. Paid services: $0. GPU: Blender only —
6 renders, total ≈ 170 s (A/B) + 27 s (search winners) + 14 s (cup v2) ≈ 3.5 min.
All within the "short measured experiments" budget.
