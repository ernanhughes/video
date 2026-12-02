# 13 — Production Knowledge Updates

Added to `tools/anime07/library/catalogue.json` (and used by the film):

| id | claim | evidence | conditions |
| -- | ----- | -------- | ---------- |
| K-FILM-001 | Placed-state shots need a distinct environment version; do not rely on camera cuts to imply object moves | ANIME-08 revision 1 (f08 reset book) | any stateful prop |
| K-FILM-002 | Detail shots benefit from a dedicated no-character recipe; camera centered on the prop | f06 revision 2 (cropped book) | prop close-ups |
| K-FILM-003 | 40–55 mm at ~2.4–2.6 m frames desk props cleanly at 720p | f03/f06 revisions | café desk |
| K-FILM-004 | Off-screen SAPI narration (~2.5–6 s lines) fits a 32 s short without lip-sync | audio manifest + film | Windows SAPI availability |
| K-FILM-005 | Crossing/walk-through shots cannot satisfy static full-body margin checks; declare partial framing | f02 evaluation | evaluator use |

Not recorded as rules: subjective preferences about pacing, color mood, or
title typography — those remain creative choices.

Assets retained: the film’s 7 manifests, project, audio, and the placed-book
environment version. The film itself lives in `.tools/anime08/film/` (media is
git-ignored; editable sources are in-repo).
