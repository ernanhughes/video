# 09 — Visual Evaluation (recorded evidence, no new inference)

Per the amendment, VLM use is bounded and must be judged on reliability.
No new VLM calls were made this stage. Instead, the ANIME-05 recordings are
used as the qualification dataset for the *method*:

- ANIME-05 VLM–agent agreement: MAE ≥1.2 on identity/motion/instruction/
  continuity; near-constant outputs (motion=4 on empty pavement). Rule from
  that stage: advisory only. Reconfirmed here by inspection of the saved JSON
  (`VIDEO-ANIME-05/evidence/vlm_scores.json`).
- Consequence for ANIME-06: the correction loop uses deterministic checks
  (this dossier's `03`) for gating and treats any VLM opinion as a
  recommendation needing human approval.

## Specific-question protocol (designed, not executed)

For a future calibrated judge, ask narrow questions answered from the sidecar
ground truth where possible, e.g. "Is the cup touching the right hand in
frames 40–75?" and compare against `object_follows_hand` + matte evidence.
The judge is useful only if it beats the deterministic checks on a held-out
set; otherwise it is redundant.

Status: **DEFERRED** — requires either a calibrated local judge or
authorization for a provider call. No claim of model reliability is made.
