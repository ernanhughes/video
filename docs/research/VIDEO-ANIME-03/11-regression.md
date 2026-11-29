# 11 — Regression Test Results

- Before ANIME-03: **35 passed**.
- After: **51 passed** (`pytest -q`, ~6 s), zero failures.
- New `tests/test_anime03.py` (16 tests): 5 rig_math unit tests (identity, right-angle, antiparallel, bone-aim reconstruction, EMA), track/anim loading on real artifacts, 4 negative contract tests (incomplete frame, non-unit quat, missing file, malformed anim), window-independence (differing anim hashes), hold-behavior check, incompatible-skeleton failure, unreadable-video failure, and 4 rendered-shot cross-checks (72/72 frames + anim-sha match).
- ANIME-02 capabilities re-verified in passing: baseline re-render during this stage produced the identical MP4 hash (`0f4cbea3…`), and the full suite (including all 9 `test_anime02.py` tests) is green.
