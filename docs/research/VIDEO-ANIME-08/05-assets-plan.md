# 05 — Assets and Production Plan

## Discovered via the catalogue (library refs are explicit)

`aria@v1`, `aria-rig@v1`, `walk-sands@v1`, `casual@v1`,
`cafe-dusk@v1`, `cafe-placed-dusk@v1`, `book@v1`, `cup@v1`, `desk@v1`
(+ chair/walls/rug used inside the environment versions). 5 recipes total;
3 new film recipes added.

## Planning path

`tools/anime08/build_film.py`: each shot is `materialize(recipe, slots)` →
ShotManifest → id/duration/purpose metadata. No hand-authored world blocks.
The planner is deterministic keyword+slot based (no narrative understanding
is claimed).

## Asset gaps found and handled

- No placed-book environment version existed → added
  `cafe-placed-dusk@v1` (book at 0.55) instead of mutating the café.
- Detail shots without a character were unsupported → added a guarded
  no-character path to the Blender builder (skips rig/motion; environment
  shots only).
- Missing book detector for evaluation → added teal-spine visibility check.

## Reuse count

7 shots materialized from 5 recipes; 0 new character/motion/environment
assets were created for the film (one environment *version* added).
