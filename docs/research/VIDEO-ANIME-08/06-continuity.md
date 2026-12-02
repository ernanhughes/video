# 06 — Continuity Report

`tools/anime08/continuity.py` checks every shot manifest for:
instance↔state agreement (book, cup), expected book position per act, and
absence of stale versions.

- Final result: **0 issues** (see `evidence/continuity.json`).
- Book: rest [0.24, −0.41] for f02–f05 start; placed [0.55, −0.35] for
  f06–f08; single intentional move of 0.31 m during f05.
- Cup: identical position/state in all shots (displacement 0.0).
- Costume: casual@v1 in all character shots.
- Environment: cafe-dusk until the pickup completes, then
  cafe-placed-dusk; version change is explicit per shot.

Caught during review: the first cut of shot f08 used cafe-dusk, silently
resetting the book to its Act I position. This was detected by the state
check (not by eye) and fixed in revision 1 — the demonstration that
continuity checking is doing real work.

Not covered: pixel-level costume drift (none expected — deterministic renders),
camera-axis consistency across cuts, and narrative comprehension.
