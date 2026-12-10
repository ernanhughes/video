# VH-04 — Identity qualification (measured, bounded)

## What was measured, per dimension

| Dimension | Signal | Result on benchmark |
|---|---|---|
| exact duplicate | digest match | PASS (mech-identical, cosine 1.0) |
| near-duplicate | CLIP cosine ≥ 0.995 | PASS only for byte-identical; resized (0.977), crop (0.966), bright (0.988) fall below — conservative by design |
| appearance similarity | CLIP cosine (recorded, ranked, never a probability) | same-person regens 0.72–0.93; different people 0.65; empty lab 0.56. Separation exists in this tiny sample; NO threshold set |
| character count | Haar+NMS vs Qwen, agreement required | agree everywhere measured (1/1, 2/2, 0/0-abstain); profile view missed by Haar (0 vs 1) — detector limit, recorded as inconsistent per rule, diagnosed as measurement error not identity change |
| prohibited content | deterministic alignment | correct rejects (neg-different-people inconsistent on count; no false accepts observed) |
| emblem visibility | Qwen attributes ("logo", "shirt") | described, not precisely ("blue uniform" missed) — insufficient for selection |
| pose/silhouette | NOT_EVALUATED in this package (no local pose estimator without downloads) | explicit gap |

## What this does and does not establish

Establishes: regeneration preserves coarse identity (face count, setting,
uniform presence) with measurable cosine separation from different people;
the small silver emblem drifts in every regeneration (size/position/design
unstable) — the fine distinguishing feature is NOT preserved.

Does NOT establish: calibrated identity probability, cross-pose face
match, or production-grade recognition. The benchmark is 12 cases; no
threshold was tuned; held-out cases (bench004, sunflower-s1, plus one
withheld regen) remain sealed.
