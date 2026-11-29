# 10 — Regression Test Results

- Before ANIME-02: **26 passed**.
- After: **35 passed** (`pytest -q`, ~4 s), zero failures, zero regressions.
- New file `tests/test_anime02.py` (9 tests): 4 manifest validations, reference-consistency check, 3 negative contract tests (unknown costume, character mismatch, unknown bone), missing-file handling, scope enforcement, Blender failure propagation (real headless Blender, bad manifest → nonzero exit), and rendered-artifact cross-checks (48 frames, shot-id match per run report).

Note: the artifact cross-check tests skip gracefully if a shot was never rendered; in this run all four reports were present and asserted.
