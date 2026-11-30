# 05 — Candidate Search (12 / 50 / 200 budgets)

Method: `tools/anime06/search.py`. Structured camera variations (distance,
height, lateral, look-at z, lens) scored geometrically by projecting the FK
skeleton and beat anchors through the candidate camera (no rendering).
Winner rendered only as a 640×360/48f preview (11 s).

## Measured

| Budget | Gen+score | Throughput | Top score | High-score (≥0.8) |
| ------ | --------- | ---------- | --------- | ----------------- |
| 12 | 0.019 s | 630/s | 1.0 | 7 |
| 50 | 0.039 s | 1266/s | 1.0 | 27 |
| 200 | 0.097 s | 2064/s | 1.0 | 108 |

Winner (all budgets, nested seed): position (-0.18, -4.98, 1.98), lens 41.8 mm.
Preview render: framing PASS 0.108, presence PASS 1.0, cup PASS, lighting PASS
(10.8 s, 3.5 GB, 640×360).

## Reading

- Search is effectively free (thousands of configs/s); the bottleneck is
  rendering, not thinking. This is why preview-first search is the default.
- **Larger budgets did NOT improve the maximum** on this space — the top
  config appears within the first 12. What grows is the number of valid
  alternatives (7→27→108), i.e. optionality, not peak quality.
- Honest caveat: geometric scoring rewards declared criteria (margins,
  coverage band, beats in frame). It cannot judge beauty; a high score is a
  candidate worth rendering, not an accepted shot.
- This confirms the amendment's warning: candidate count ≠ creative
  improvement. Reported separately, as required.
