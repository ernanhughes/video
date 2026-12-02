# 10 — Focused Revisions (2, both evidenced)

## Revision 1 — closing shot reset the book (continuity)

- Issue: f08 used `cafe-dusk` (book at Act I position) after the book had been
  placed; closing frame contradicted the story.
- Detection: `tools/anime08/continuity.py` (instance/state vs expected), not
  eyeballing.
- Change: environment → `cafe-placed-dusk@v1`; no camera/motion change.
- Preview/render: f08 only, 35.4 s. Other six shot hashes unchanged.
- Outcome: continuity issues 1 → 0. Original preserved at
  `manifests/revisions/shot_f08_close.v1.json`.

## Revision 2 — placed book cropped at frame edge

- Issue: f06 close-up clipped the books at the right edge; Act III beat was
  visually unclear.
- Detection: frame inspection (no automatic check for book framing).
- Change: recenter camera to x=0.52, pull back 0.2 m, lens 60→55 mm.
- Preview/render: f06 only, 26.9 s; before/after in
  `evidence/revision-f06-after.png`.
- Outcome: book fully visible; film rebuilt with all other shots reused.

Attempts used: 2 of the permitted 3 per issue (1 each). Locality held: only
the affected shot re-rendered; unchanged shots kept identical media hashes.
