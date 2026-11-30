# 14 — Regression and Negative Test Results

- Suite: **74 passed** (`pytest -o addopts=""`, ~30 s), zero failures (51 before ANIME-05; +22 additions incl. STAGED-label enforcement, revision-manifest validation, flat_color, contract additions; +1 R-set validation test).
- New ANIME-05 coverage lives in `test_anime04.py` extensions: R-set manifest validation (12 files, frame counts, R7 flat_color), `passes`/`flat`/`projection` contract tests, STAGED-reach enforcement.
- Rendering paths re-verified by construction: B1M beauty frames byte-identical to B1 (matte pass is additive); ANIME-02/03/04 suites green unmodified.
- Generative tooling is intentionally NOT unit-covered beyond validators and record-keeping (stochastic outputs); its contracts are the JSON run records + retained artifacts, and its honesty guarantees are the frozen protocol, retry budgets, and the no-cherry-picking rule.
- aitest harness flake persists (see ANIME-04 `01-baseline.md`); counts verified via XML + bypass.
