# 07 — Asset Versioning

Demonstrated with the cup:

- v1 (`cup@v1`, white ceramic fixture) remains in the catalogue and in every
  previous production (`shot_b1_w2.json` still references `cup@v1`; its render
  sha `d9eb52b9…` unchanged).
- v2 (`cup@v2`, blue ceramic fixture) added as a new catalogue entry and used
  by a new manifest (`shot_cupv2.json`), which reuses the same interaction
  structure and renders successfully (640×360 preview, `evidence/cup-v2-zoom.png`).
- Version selection is explicit: no floating "latest" resolution in
  productions; `materialize` uses a pinned ref supplied by the planner.

What is supported: additive versions, pinned references, independent
renders. What is not: migration tooling, deprecation policy, or automatic
validation that a v2 change preserves prior shots' appearance (by design —
old shots keep old versions).

Trait: improving an asset never mutates an existing production.
