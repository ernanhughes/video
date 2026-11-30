# 15 — Negative and Adversarial Evaluation (deterministic part)

Seeded failures the harness catches without human judgment:

- **Identity drift**: A-S1 seed 21 duplicated the character mid-shot (two figures, frames 12+). Observable via person-count delta across frames; B-side validator equivalent: n/a (single asset by construction).
- **Prop disappearance**: A-S2 seed 7 renders zero props (empty texture). B-side equivalent is `missing_asset` at validate time — generative has no such gate; detection requires perception.
- **Prop duplication**: A explore-run (unscored) shows repeated furniture; B-side: duplicate instance ids rejected at manifest validation.
- **Missing beat**: A-S3 shows no hand/cup/desk (closeup of nothing). B-side: scene duration/layer bounds validated, but semantic beat presence is human-checked in both arms.
- **Temporal flicker**: measured 0.071–0.080 (A) vs 0.004 (B). Deterministic, but the aesthetic penalty needs human/VLM judgment.
- **Costume inconsistency**: A-suite drifts uniforms/skirts across seeds (no within-shot tracking possible — shots are single generations; cross-shot consistency untestable since no two A shots share a scene).
- **Broken hand-object interaction**: unobservable in A (no interaction ever rendered). B-side: rigid hold verified per-frame by construction + contact sheets.
- **Missing provenance**: A/VACE checkpoints recorded with hashes; per-candidate seeds/prompts/params retained. Equivalent to B's asset provenance at the run level (not per-pixel).

Perception-required failures (need human/VLM, feed ANIME-06): naturalness of motion, aesthetic quality, whether a held object "reads" as held, watermark-text artifacts (observed in explore run — training-data leakage flag).
