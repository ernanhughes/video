# ANIME-07 — Reusable Production Knowledge

**COMPLETE** (see `13-decision.md`). No commit/push. **98/98 tests**.
Zero new generative inference; GPU only for bounded Blender renders (~3.5 min).

## Headline results

- **Catalogue**: `tools/anime07/library/catalogue.json` — 15 entries
  (character, rig, motion, costumes, 2 environments, 7 props), 0 integrity
  problems. Derived assets promoted to `assets/` with hashes.
- **Recipes + knowledge**: 2 validated recipes, 5 evidence-backed knowledge
  entries; materialization is deterministic and produces canonical
  ShotManifests.
- **Reuse A/B**: same new scene, two methods. Library: 11 assets reused,
  −52% authored literals, 0 check failures. Manual: 0 reused, 137 literals.
  Walk output **pixel-identical** (PSNR inf); book 39.3 dB.
- **Knowledge-guided search** (12 candidates each): unsuitable configs
  41.7% → 0%; mean score 0.219 → 0.902; top score unchanged (1.0).
- **Versioning**: cup@v2 added and rendered; cup@v1 productions untouched
  (render sha unchanged).

## Files

01 baseline · 02 library · 03 recipes · 04 knowledge · 05 reuse experiment ·
06 guided search · 07 versioning · 08 planner · 09 reproducibility ·
10 economics · 11 regression · 12 limitations · 13 decision.
Evidence: `evidence/` (A/B sheets, search winners, cup v2 zoom, reports, catalogue snapshot).

Next: ANIME-08 (complete film) — not started.
