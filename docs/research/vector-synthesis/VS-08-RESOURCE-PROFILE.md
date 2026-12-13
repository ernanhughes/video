# VS-08 — Resource profile

## 1. Production

| Item | Value |
|---|---|
| Corrected film | 1,971,439 bytes, 30 s, 1280×720, 30 fps |
| Original H4 | 1,969,106 bytes |
| Corrected build wall | **407.93 s** |
| Blender desk mask | 1.61 s |
| Corrected shots | 7 MP4s |
| Clean rebuild | see `VS-08-CLEAN-REBUILD.md` |

## 2. Diagnosis

| Step | Time |
|---|---|
| Deterministic benchmark | <1 s |
| Actual findings/inspection | <1 s plus frame extraction |
| Model diagnosis (Worker) | **94.88 s** |
| Model calls | 1 free route |
| Billed cost | not reported |

## 3. Regression

- Full suite: **461 passed**.
- H4 original and corrected projects validate.
- No new checkpoint/download/inference beyond one free diagnosis call.

## 4. Incremental rendering investigation

The VS-07 close-up patch re-rendered only s4/s6 + project in 262.66 s versus a
645.06 s full build, but that was a manual affected-shot rebuild, not a
dependency-aware cache. VS-08 corrections B/C affect all shots (shadows/mask),
so no safe incremental reuse was attempted. No cache framework was introduced.

## 5. Unknowns

- Peak host/GPU memory not instrumented.
- Report encoding time not separately measured.
- Model token usage not exposed.
- No human review cost.
