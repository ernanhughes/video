# Protocol amendment A1 (2026-11-28, pre-evaluation)

Inference budget: 30 → **20 steps** for all generative arms (A and C).

Rationale: (1) runner restarts killed two 30-step jobs with zero output;
shorter jobs are restart-tolerant at the job level; (2) 12 GB throughput makes
30-step 49–81f runs ~1h+ each, infeasible for a 3-seed × 4-shot matrix in this
stage. Applied uniformly — no arm gets a larger budget. The 2× B-time target
(§5 of the authorization) is therefore measured against 20-step runs; the
target itself is unchanged and reported separately per the frozen protocol.
A killed 30-step S1 attempt is logged under economics as environment risk.
