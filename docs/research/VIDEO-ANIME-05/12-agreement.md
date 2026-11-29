# 12 — Evaluator Agreement Procedure (method frozen; scores pending)

- Raters: (a) agent structured inspection (this session, labeled non-human);
  (b) Qwen2.5-VL-3B-Instruct VLM scores (if the download + eval run succeeds);
  (c) human preference PENDING unless the user provides judgments.
- Both (a) and (b) score every qualified candidate on the 8 rubric dimensions
  (0–5, anchors in `04-rubric.md`), blinded and order-randomized where practical.
- Agreement: linear-weighted Cohen's κ per dimension + mean. κ<0.4 → VLM scores
  advisory only (ANIME-01 rule, applied VLM-vs-agent here).
- If the VLM arm is BLOCKED (no local run), evaluation = agent inspection +
  deterministic metrics, human PENDING, and the comparison verdict is capped at
  CONDITIONAL GO (no outright winner without independent agreement data).
