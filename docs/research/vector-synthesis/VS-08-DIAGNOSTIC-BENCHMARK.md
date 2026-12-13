# VS-08 — Diagnostic benchmark

Source: `productions/awakening-hybrid-v2/diagnostics/benchmark.json` and
`results.json`.

## 1. Design

Deterministic fixtures with clean controls:

- development: 8 cases (4 defects, 4 clean)
- held-out: 9 cases (5 defects, 4 clean), including a combined ground+shadow
  case
- detectors: ground, shadow, emblem, terminal text, speaker mouth, layer order,
  IK reach, camera
- labels are not passed to detectors
- negative correction: global frame shift fixes ground but damages terminal/
  anchor; verifier rejects.

## 2. Results

| Split | TP | FP | FN | TN | Precision | Recall |
|---|---|---|---|---|---|---|
| Development | 4 | 0 | 0 | 4 | 1.0 | 1.0 |
| Held-out | 5 | 0 | 0 | 4 | 1.0 | 1.0 |

Held-out component attribution: **5/5**.

## 3. Interpretation

This shows the detectors can recognize the frozen injected conditions and
reject the unsuitable correction. It does **not** establish broad reliability:
the sample is tiny, synthetic, and authored by the same agent. Held-out
independence is limited and stated in the benchmark metadata.

## 4. Negative correction

- injected: actor raised 40 px + shadow shifted 30 px
- unsuitable correction: shift the whole frame upward 40 px
- target: ground delta 40→0
- damage: terminal text and anchor move; door mask misaligns
- verdict: **REJECTED**

This is the required demonstration that acceptance depends on both target
improvement and protected-information preservation.
