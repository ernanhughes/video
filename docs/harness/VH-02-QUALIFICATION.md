# VH-02 — Qualification (recorded 2026-12-09)

Global: `jeveration-local` → **adapter_integrated** (adapter 0.1 exercised
end-to-end; bound to identity `42c5be73…`; evidence: JEV-01 + dense receipts
+ `tests/test_adapter_governance.py`). Not independently qualified, not
production-approved.

## Per-capability verdicts

| Capability | Verdict | Evidence |
|---|---|---|
| image.text_to_image | owner_demonstrated (execution PASS; identity PASS) | 8 runs: JEV-01/03/04a/04b + BENCH-001–004; reproducibility + diversity confirmed; all `assess` PASS |
| image.edge_to_image | owner_demonstrated (execution PASS; structure adherence human-reviewed) | JEV-05 receipt + output; corridor layout preserved |
| image.depth_to_image | owner_demonstrated (execution PASS; structure adherence human-reviewed) | JEV-06 receipt + output; lab layout preserved |
| image.style_transfer | owner_demonstrated for anime (execution PASS; composition human-reviewed) | JEV-07 receipt + output; ghibli/watercolor unexercised |
| image.colorize | unqualified (implemented, unexercised) | — |
| vision.segmentation | owner_demonstrated (execution PASS; technical checks PASS) | JEV-08 receipt; seg.png sane; class accuracy NOT_EVALUATED |
| vision.depth | owner_demonstrated (execution PASS; technical checks PASS) | JEV-08 receipt; depth.npy no NaN; metric accuracy NOT_EVALUATED |
| vision.surface_normals | owner_demonstrated (execution PASS; technical checks PASS) | JEV-08 receipt; normal.npy no NaN; angular accuracy NOT_EVALUATED |

Deliberately NOT claimed: edge/depth structure preservation measured
(NOT_EVALUATED — no metric, only human review), character identity
consistency (NOT_EVALUATED), temporal coherence (NOT_EVALUATED), global
model qualification (no basis), warm-inference performance (never resident).

Qualification is identity-bound: checkpoint/adapter/dependency moves mark
entries stale instead of inheriting verdicts (`mark_stale_if_identity_changed`,
covered by tests).
