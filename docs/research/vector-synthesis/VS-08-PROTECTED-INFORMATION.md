# VS-08 — Protected information

Source: `productions/awakening-hybrid-v2/protected-checks.json`.

## 1. Checks

| Item | Result |
|---|---|
| Actor assets/IDs | unchanged |
| Rig joints | 14/14 |
| Maya emblem | present |
| Dialogue audio | byte-identical scene mixes |
| Terminal text | preserved |
| Autonomous terminal causality | preserved |
| Captions | preserved |
| Correction scope | compositing only (B/C) |
| Hand contact clearance from desk mask | **137.5 px** |
| Rejected shoulder correction | not applied |

## 2. Rendered vs source

Source-level preservation alone is not treated as visual correctness:

- actor assets are unchanged, so source identity is preserved;
- the corrected film was inspected at s4/s6 before/after;
- terminal text and hand visibility were checked against the desk mask;
- no actor or terminal was overwritten by the compositing corrections.

## 3. Negative correction

The benchmark's global-shift correction demonstrates rejection when a target
improvement damages terminal/anchor/mask information.

## 4. Limits

- No automated perceptual identity metric; checks are source/geometry plus
  visual inspection.
- No human observer.
- H5 synthesis protected-information checks are not evaluated because H5 was
  not run.
