# 12 — Evaluator Agreement Report (completed)

Raters: agent structured inspection (non-human, me) vs Qwen2.5-VL-3B-Instruct
(local, temperature 0). Human preference PENDING (no independent raters).

## Result: VLM advisory only — agreement far below threshold

Mean |agent−VLM| per dimension (13 candidates):

| Dimension | MAE | Exact |
| --------- | --- | ----- |
| artistic_quality | 0.77 | 4/13 |
| character_identity | 1.31 | 3/13 |
| motion_quality | 1.62 | 1/13 |
| instruction_adherence | 1.38 | 2/13 |
| object_continuity | 1.23 | 4/13 |
| revision_controllability | 0.62 | 9/13 |
| production_economics | 1.38* | 0/13 |
| reproducibility | 0.31* | 9/13 |

\*Structural: VLM was instructed to default 3 on econ/repro (unknown from
pixels); the agent scored measured values. Excluded from the judgment.

On every perceptual dimension that matters (identity, motion, instruction,
continuity), MAE ≥ 1.2 — the equivalent of κ far below 0.4. Per the frozen
rule, VLM scores are ADVISORY ONLY and excluded from all verdicts.

## Why the VLM fails as judge (finding, not complaint)

- Near-constant outputs: motion=4 on 11/13 candidates including empty
  pavement and missing-subject frames; identity 3–4 even with no character
  present; econ/repro always default 3.
- Context echo: the anti-hallucination instruction reduced but did not stop
  beat invention (claims of cup pickup in a walking shot).
- It agrees with the agent only where scores are cheap (defaults, and the
  universally evident "prototype look" of B/D).

ANIME-06 implication: do not wire raw VLM scores into the correction loop.
Needed: discriminative checks (presence/size/pose matching against sidecar
state, temporal metrics) with VLM as a secondary signal — or a stronger,
properly calibrated judge.
