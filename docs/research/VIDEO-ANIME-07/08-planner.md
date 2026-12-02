# 08 — Planner Connection

`tools/anime07/plan_with_library.py` demonstrates the intended planner path:

narrative → recipe selection (`recipe_for(intent)`) → asset selection by id →
knowledge defaults → `materialize` → validated `ShotManifest` pair.

Current planner intelligence: deterministic keyword matching over recipes
plus explicit slot choices in the driver script. It does **not** parse free
prose or reason about story structure — that remains the LLM planner's job
(R2a `Planner` contract), which can now emit library-backed plans instead of
raw manifests.

Recommended integration for ANIME-08: extend the `VideoPlan` schema with
optional `library` references (`recipe`, asset refs, knowledge ids), keeping
the canonical `VideoProject` unchanged. Not implemented here (no concrete
need yet; would be schema-first speculation).
