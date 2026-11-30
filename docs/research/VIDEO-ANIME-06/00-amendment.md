# 00 — Execution Budget and Provider Decoupling Amendment (governing)

Source: programme authorization message accepted 2026-11-30 (ANIME-05
accepted for progression + ANIME-06 commission with amendment). Paraphrased
here as the enforceable policy; the original message is the authority in case
of divergence.

## Strategic decision

We are building an intelligent video production system, not turning the RTX
2060 into a competitive video-generation service. ANIME-05 established enough
about generative video; no justification remains for another 13-hour single
experimental shot on this machine. Generation problems get solved separately,
when a production system worth connecting exists.

## Operating policy (remainder of programme)

| Operation | Default |
| --------- | ------- |
| Structural validation | Unrestricted (test budgets) |
| CPU evaluation | Preferred |
| Blender preview / final render | Permitted (bounded experiments) |
| Rapid structured candidate search | Permitted |
| Existing generated media replay | Preferred |
| Local VLM evaluation | Bounded, only where useful |
| New generative video inference | **Disabled by default** |
| Large checkpoint downloads | Separate authorization |
| Paid external inference | Separate authorization |
| Multi-hour GPU jobs | Prohibited without explicit authorization |

GPU use is not the problem (Blender seconds are fine); poorly suited neural
video jobs are. Implemented in code as `ALLOW_GENERATIVE_INFERENCE = False`
with env override `VIDEO_ALLOW_GENERATIVE=1` (override = the separate
authorization, recorded when used).

## ANIME-06 scope under this amendment

Priorities: typed defect detection, deterministic/geometric evaluators,
rendered-evidence evaluation, adversarial fixtures, rapid candidate
generation, multi-fidelity search, bounded correction, regression protection,
locality/rollback, approval boundaries, production knowledge,
provider-independent orchestration. Evaluators qualify against recorded
ANIME-05 footage — never regenerate footage to test an evaluator.

ANIME-07 needs no generative inference; ANIME-08 may integrate a provider
optionally. First complete film may use prototype assets — intelligence
first, beauty later.
