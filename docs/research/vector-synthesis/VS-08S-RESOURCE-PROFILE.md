# VS-08S — Resource profile

## 1. Jeveration

| Run | Task | Wall | Output |
|---|---|---|---|
| R-20261213T163433-534fce | depth → image | 260.27 s | S2 512×512 |
| R-20261213T163922-ebf034 | anime keyframe | 120.65 s | S4 512×512 |

Total generation wall: **380.92 s**. Receipts retained. No paid cost reported;
local model. No new checkpoint download.

GPU: RTX 2060 12 GB; no other GPU inference run concurrently. Peak memory not
instrumented.

## 2. Diagnosis

- grounded Worker call: 94.44 s (Mimo free route);
- original VS-08 model call: 94.88 s (retained);
- deterministic maintenance/benchmark: <1 s.

## 3. Production

- S2 integration probe: 3 s/90 frames, vector compositing;
- no synthesized complete film rendered (no asset qualified);
- selected corrected film reused from VS-08 (clean rebuild PASS).

## 4. Regression

- Full suite: **468 passed**.
- Raw generations, receipts and comparisons retained.

## 5. Unknowns

- token usage/cost;
- peak GPU memory;
- visual-model cost (not run);
- human review cost.
