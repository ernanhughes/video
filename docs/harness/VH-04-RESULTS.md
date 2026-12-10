# VH-04 — Results (recorded 2026-12-09)

Branch: `vh-04` (from merged `main@f710142`, which reconciles VH-02 + VE-00).
Authorization unchanged: `VIDEO_ALLOW_GENERATIVE=1` + explicit `--authorize`.
No paid inference, no downloads (Haar cascades ship with OpenCV; MediaPipe
tasks avoided for that reason), no upstream modifications.

## Character representation (WP-A/B/C)

WP-A inventory done: `AssetEntry`/`Catalogue`/verify/get reused directly
for a new production catalogue; arena provenance reused for registration;
`CharacterRef`/ShotManifest/materialize deliberately NOT reused (Blender
line — speculative coupling refused, bridge documented for later).
`CharacterRecord` is genuinely new and minimal: narrative → appearance
versions → digest-bound references + explicit-None optionals.

CHAR-001 v1.0 registered from arena-bench001-v1/c00 with full verification
(asset present, digest match, receipt match, recorded human acceptance with
rationale). Qualification: unqualified (acceptance preserved, not broadened).

## Specialist discovery (WP-D)

Full hub inventory taken. Selected, smallest-useful-first:
1. **CLIP ViT-L/14-336** (hub-cached, open_clip 3.3.0 in Jeveration venv):
   self 1.0, same-person regens 0.72–0.93, different people 0.65, empty lab
   0.56; 5.5 s load, 0.07 s/inference. The strongest new signal.
2. **OpenCV Haar+NMS** (bundled, CPU): counts agree with Qwen everywhere
   measurable (1/1, 2/2, 0/0); profile faces missed (documented limit).
Deferred with reasons: Depth-Anything V2 Small (snapshots present, value
overlaps Jeveration dense + Qwen; not worth a third integration now),
MediaPipe tasks (needs downloads — not authorised), YOLO/SAM/DINO/face
embeddings (not installed; no downloads).

## Identity benchmark (WP-F) + reproductions (WP-G)

12 cases (4 mechanical, 5 genuine regens angle/pose/env/lighting, 3
negatives; 2 held out). Mechanical: exact→consistent; resize/crop/bright
0.966–0.988 → UNCERTAIN (threshold conservative by design). Genuine:
coarse identity holds across all five; emblem drifts every time.
neg-different-people correctly inconsistent (via count, honestly reported).
regen-angle profile miss diagnosed as detector artifact, not identity
change — kept in the record as a false-inconsistent, not re-tuned away.

## Multi-model + arena + library (WP-H/I/J)

Arena carries specialist evidence (`identity` on assessments; `candidates
observe --with-identity`; `compare` shows cosines). Production catalogue
`characters/catalogue.json` reuses library code (load/get/verify tested);
ShotManifest recipes deferred with written justification. Continuity
inspect: reference vs depiction separation enforced and demonstrated.

## Production (WP-K)

`examples/harness/character-continuity-demo/`: 3 shots, 11.0 s MP4
probed + frame-verified. Titles assert intent; docs assert the limits.

## Known limitations

Threshold-free cosine (no calibrated probability); Haar profile blindness;
no pose estimator; emblem unmeasurable by current signals; 12-case
benchmark; held-out sealed; no training.
