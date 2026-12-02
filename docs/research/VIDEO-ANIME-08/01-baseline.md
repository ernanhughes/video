# 01 — Baseline Verification

- Entry: 98/98 tests (ANIME-07 accepted), zero-inference policy in force.
- Preserved: VideoProject, renderers, sidecars, providers gate, library,
  recipes, knowledge, evaluation, revisions, all historical outputs.
- New: film recipes (book-detail, room-settle, interaction-window), no-character
  detail-shot support in the Blender builder (guarded), book-presence check,
  film scripts/manifests/project/audio, 8 tests.
- Generative inference: 0 s. Paid: $0. Downloads: none.
- GPU: Blender only — 8 renders (7 shots + 1 re-render) = 233.7 s ≈ 3.9 min.
- Asset integrity: catalogue verify 0 problems; promoted assets unchanged
  (`walk-sands` `9aaa94f2…`, rig `dde2d95f…`); historical renders untouched
  (ANIME-05/06/07 hashes still valid).
