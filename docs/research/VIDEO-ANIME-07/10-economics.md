# 10 — Performance and Resource Measurements

| Operation | Time | GPU | Notes |
| --------- | ---- | --- | ----- |
| Catalogue build + verify | <1 s | none | CPU |
| A/B planning (each arm) | 6–7 ms | none | scripted |
| A/B renders (4 shots, 720p) | 56 s total | 3.5–4.9 GB peak | bounded |
| Evaluator run per shot | <1 s | none | CPU |
| Guided search (24 configs) | <0.1 s | none | CPU |
| Search winner renders (2, 640×360) | 27 s | ~3.5 GB | bounded |
| Cup v2 preview (48f, 640×360) | 14 s | 3.9 GB | bounded |
| Full test suite | ~12 s | none | CPU |

Total GPU ≈ 3.5 minutes; generative inference 0 s; expenditure $0.
No future-provider cost is estimated (policy forbids assuming it).
