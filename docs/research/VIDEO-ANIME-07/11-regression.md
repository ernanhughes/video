# 11 — Regression Results

- Entry: 88 passed.
- After ANIME-07: **98 passed** (`pytest -o addopts=""`), zero failures.
  - +10 `tests/test_anime07.py`: catalogue integrity, lookup/versioning,
    duplicate detection, recipe matching + errors, deterministic
    materialization, environment slot correctness, interaction state,
    knowledge evidence, A/B reuse evidence (PSNR + literal/reuse assertions),
    cup version isolation.
- Prior suites (02–06) untouched and green.
- Shared assets byte-identical (walk anim, rig, Kenney GLB hashes).
- ai test harness flake unchanged (bypass documented).
