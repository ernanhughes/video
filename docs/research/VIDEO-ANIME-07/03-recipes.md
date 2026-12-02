# 03 — Production Recipes

Two parameterised recipes, materialised into canonical `ShotManifest`s by
`library.materialize()` (validated by the same Pydantic models as always):

- **walk-establish** — slots `{motion, environment, costume?}`; camera from
  K-CAM-001; 72f/1280×720; world from the environment entry.
- **interaction-book** — slots as above plus built-in staged reach and
  book attachment (`STAGED-PROCEDURAL-REACH`, release at f75). Knowledge:
  K-STEP-001 (state transitions), K-PROP-001 (grasp point), K-CAM-001.

Rules enforced in code: unknown recipe → `LibraryError`; missing slot →
`LibraryError`; unknown asset/version → `LibraryError`; output must validate
as a `ShotManifest` (STAGED label, attachment rules, world cross-checks).

Deliberate non-features: no recipe DSL, no conditionals, no renderer syntax.
If a recipe cannot express a need, the correct move is a new recipe — not a
more powerful template language.
