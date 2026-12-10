# VH-04 — Library promotion note

Promoted: `Catalogue` / `AssetEntry` / `load_catalogue` / `get` / `verify`
into production use via `characters/catalogue.json` (CHAR-001 portrait
reference + provenance). Proven by `tests/test_character_library.py`:
loads, verifies, cross-checks the character record digest, proves two
shots resolve one asset without duplication.

Deliberately not promoted yet:

- Recipe `materialize()` / ShotManifest templates: they serve the Blender
  shot line (rigged characters, motions, environments). The harness's
  2D-portrait character line has no rigged counterpart; inventing a
  ShotManifest recipe for PNG references would be speculative coupling.
- `plan_with_library` / guided search: planning-loop promotion belongs to
  R2b/R4 work, not to a character-registration milestone.
- `tools/anime07` research catalogue itself: untouched research artifact,
  never imported by runtime, never modified.

When the Blender line engages (character with skeleton + motion), the
documented bridge is: appearance version → CharacterRef + catalogue
environment/props, with digests as the join key.
