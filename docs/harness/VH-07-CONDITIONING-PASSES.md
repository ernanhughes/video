# VH-07 — Conditioning passes (deterministic ground truth)

`tools/vh07/conditioning.py` derives per-shot passes from the known
Level-0 panel geometry: Canny edges, background mask, figure mask,
terminal-bright mask — each with digest, resolution, coordinate system,
producing capability and provenance in `package.json`.

Deliberately listed as unsupported (not fabricated): depth maps, surface
normals, motion vectors, protected-component masks (no 3D, no components
in L0). The package is what a conditioning compiler can *actually*
consume today; the VE-02 contract work decides how models select from it.

All 7 shots × 4 artifacts retained under
`productions/awakening-v1/level0/conditioning/` (committed fixtures, ~KBs).
