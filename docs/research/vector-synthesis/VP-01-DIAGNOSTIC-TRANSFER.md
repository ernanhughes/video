# VP-01 — Diagnostic transfer

## 1. Purpose

Test whether the capability-grounded diagnostic approach transfers to a new
production, using new symptoms rather than the three Awakening cases.

## 2. Frozen benchmark

`productions/vp-01/diagnostics/benchmark.json` contains 10 fixtures:

| ID | Class | Detector | Expected |
|---|---|---|---|
| V-01 | clean | ground | no defect |
| V-02 | defect | ground | motion |
| V-03 | clean | shadow | no defect |
| V-04 | defect | shadow | compositing |
| V-05 | clean | speaker mouth | no defect |
| V-06 | defect | speaker mouth | performance |
| V-07 | clean | layer order | no defect |
| V-08 | defect | layer order | compositing |
| V-09 | ambiguous | spacing | staging/camera/composition |
| V-10 | unsupported | shadow | compositing; reject reverse stepping |

The fixtures were frozen before the model call.

## 3. Model call

One free Worker call to `opencode/mimo-v2.6-flash-free`:

- request: `diagnostics/transfer/request.json`;
- raw result: `diagnostics/transfer/result.json`;
- parsed result: `diagnostics/transfer/result-parsed.json`;
- elapsed: 67.52 s;
- work request: `wrq_93377fabdfea9abeb18972b2ad551198`;
- raw structured output valid: **yes**.

## 4. Results

| Metric | Result |
|---|---|
| Defect detection | **10/10** |
| Strict component attribution | **10/10** |
| Actionable defect cases | **6/6** |
| Unsupported operations proposed as corrections | **0** |
| Missing capabilities named | **3** (lip-sync, collision, reverse stepping) |
| V-10 reverse-stepping correction rejected | **yes** |
| Abstentions | 0 |

The model correctly treated the four clean controls as no-defect, attributed
the four defects, allowed the ambiguous spacing case as staging/camera, and
rejected the reverse-stepping proposal while naming the missing capability.

## 5. What this does and does not establish

This is a development transfer check. The same agent constructed the fixtures,
the capability description and the prompt. It is not independent
generalisation. The benchmark is small and synthetic; it verifies that the
grounding pattern works on a second production, not that the model can discover
unknown defects in arbitrary footage.

The new-production findings F-01–F-03 were found by deterministic measurement
and visual inspection before the model call. They are not model discoveries.

## 6. Raw output

The raw response is retained unchanged. No repair was required. The parsed
result only recomputes scores; it does not alter the model’s content.
