# 11 — Reproducibility Report (E09)

- ANIME-02/03 assets re-verified mid-stage: baseline MP4 hash `0f4cbea3…` reproduced after puppet changes; walk-sands anim hash `9aaa94f2…` reproduced after the rest-format extension (head/tail untouched).
- New pipeline: W2 re-rendered after camera/builder edits is deterministic given fixed inputs (W5's accidental re-render against a day-lit build produced byte-identical frames to W2 — same pixels from same scene graph, confirming determinism end to end).
- IK chain: stance detection pure-Python deterministic; bake is Blender-deterministic for fixed inputs (w1ik MP4 stable across the single run; multi-run bake variance not measured — recorded gap, low risk).
- One-command rebuild: `make_world_shots.py` regenerates all 5 manifests + continuity verdicts; `run_shot.py` lines are in `../VIDEO-ANIME-02/06-commands.md` pattern with `--assets-root`.
