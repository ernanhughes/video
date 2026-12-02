# 07 — Rendering Results

All shots 1280×720, 24 fps, EEVEE, 16–20 samples, RTX 2060.

| Shot | Frames | Render | Peak VRAM | sha |
| ---- | ------ | ------ | --------- | --- |
| f02 establish | 96 | 37.9 s | 5.4 GB | `01ef17fa…` |
| f03 book detail | 72 | 23.4 s | 5.5 GB | `f720cf68…` |
| f04 approach | 72 | 23.5 s | 5.6 GB | `e617cecb…` |
| f05 pickup | 120 | 53.6 s | 5.4 GB | `ec215122…` |
| f06 placed (revised) | 72 | 26.9 s | 5.9 GB | `1fc060a5…` |
| f07 settle | 96 | 33.0 s | 5.7 GB | `0bfcdc26…` |
| f08 close (revised) | 96 | 35.4 s | 5.8 GB | `be1711e1…` |

Total Blender time 233.7 s. All rc=0; diagnostics and frame dirs retained in
`.tools/anime08/fNN/`. Matte passes were rendered for f02/f05 to enable
presence/framing checks; other shots were evaluated on media + book check.

Reuse: no historical renders were modified; f08 and f06 were re-rendered in
place after revision (originals preserved under `manifests/revisions/*.v1.json`,
and prior film outputs remain in git history-less local files until overwritten —
documented).
