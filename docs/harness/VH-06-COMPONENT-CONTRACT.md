# VH-06 — Component contract (`video_harness/components.py`)

A `VisualComponent` is a separately-identified visual feature: stable id,
version, category, optional character link, digest-bound source asset,
fractional coordinate system, named anchors, placement/visibility/
occlusion policies, appearance + evaluation requirements, provenance.
Per-shot placement is recorded separately and never baked in.

Registered (all photographic crops with disclosed approximations):

| ID | Category | Character | Source |
|---|---|---|---|
| comp-emblem-v1 | emblem | CHAR-001 | 55×65 canonical crop, feathered edge |
| comp-terminal-screen-v1 | label | none | monitor-screen crop, bench002 |
| comp-door-panel-v1 | surface | none | corridor door crop, bench004 |

Three categories through one contract and one CLI
(`video components list|inspect|register`). No second asset catalogue:
components reference catalogue entries and character records by id and
digest; the asset bytes live once, in runs/ or characters/.

Occlusion policy is a component field (`skip_if_covered`), enforced by
`tools/vh06/visibility.py` decisions (VISIBLE/PARTIAL/OCCLUDED/OUT_OF_VIEW
with explicit actions). Removal and photometric integration are
per-experiment operations with records, not component mutations: the
canonical asset is never rewritten by a correction.
