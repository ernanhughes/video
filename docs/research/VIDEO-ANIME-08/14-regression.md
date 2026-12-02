# 14 — Regression Results

- Entry: 98 passed.
- After ANIME-08: **106 passed** (`pytest -o addopts=""`), zero failures.
  - +8 `tests/test_anime08.py`: spec/shot consistency, project validation
    (canvas, 9 scenes, 30–60 s), continuity clean, book state across acts,
    revision originals preserved, revised shots differ from originals, audio +
    film stream verification (1280×720@24 + audio), film recipes present.
- Prior suites untouched and green. Library integrity: 0 problems.
- Test suite run time ~12 s; no generative inference in any test.
