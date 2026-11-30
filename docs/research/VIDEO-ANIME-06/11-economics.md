# 11 — Performance Measurements

Measured on the existing RTX 2060 box, 2026-11-30.

| Operation | Time | Notes |
| --------- | ---- | ----- |
| Evaluator suite (6 checks, 72–96f + mattes) | <1 s | CPU; matte decode dominates |
| Search: 12 / 50 / 200 configs | 0.019 / 0.039 / 0.097 s | geometric, no render |
| Candidate preview render 640×360/48f | 10.8 s | 3.5 GB peak |
| Revision render 1280×720/96f + matte | 56.9 s | 3.6 GB peak |
| Full test suite (all stages) | ~35 s | CPU |
| Generative inference | **0 s / $0** | disabled by policy |

Human preparation: evaluator design + fixtures ~half the stage; revision
proposal ~5 min; no manual per-frame review needed for the gated checks.

No memory measurement above process defaults was needed beyond GPU peak from
run reports (recorded there). Estimates for a future fast provider are NOT
made here — the amendment forbids assuming future provider quality or cost.
