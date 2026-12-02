# 02 — Reusable Asset Catalogue

`tools/anime07/library/catalogue.json` (snapshot in `evidence/`), built by
`build_library.py`, verified by `Catalogue.verify()` (0 problems).

Contents (15 entries, 2 recipes, 5 knowledge items):

| Kind | Entries | Notes |
| ---- | ------- | ----- |
| character | aria@v1 | inline CharacterRef (skeleton, costumes) |
| rig | aria-rig@v1 | promoted `assets/rigs/aria.v1.json` + sha |
| motion | walk-sands@v1 | promoted `assets/animation/walk-sands.v1.json` + sha |
| costume | casual@v1, winter@v1 | puppet material sets |
| environment | cafe@v1, cafe-dusk@v1 | full world blocks (instances/props/state) |
| prop | cup@v1, book@v1, desk, chairModernCushion, wallWindow, rugSquare | Kenney GLBs recorded by path+sha, not copied (license hygiene) |

Durability: the two derived assets that lived only in gitignored `.tools/`
are now promoted into `assets/` with hashes, so a checkout can rebuild the
scene without the experiment sandbox. Third-party GLBs remain local and
hash-recorded; redistribution is deliberately avoided.

Integrity: `verify()` checks file existence + sha256 + duplicate refs.
Tests cover lookup, version pinning, duplicate detection, recipe matching,
deterministic materialization, and the reuse evidence.

Known limitation: catalogue is a single JSON file (deliberate; no database).
Environment world blocks are embedded copies of manifests — ANIME-08 should
deduplicate if drift appears (not observed yet).
