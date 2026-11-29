# 12 — Acceptance Decision: GO to ANIME-04

## Gate checklist

- [x] Motion genuinely extracted from an external source (CC BY 3.0 beach video, 193-frame track, annotated evidence).
- [x] Motion is a persistent, reusable asset (pose_track + aria_anim, hashed, provenance-carrying, independently loadable).
- [x] Aria's identity retained (identical meshes/materials; 4 verification renders).
- [x] Retarget recognisably related to source (stride phase, weight transfer, stroll cadence; numeric ROM + visual evidence).
- [x] Visual evidence supports acceptance (contact sheets + full-res + annotated source).
- [x] ANIME-02 capabilities intact (51/51 green; baseline MP4 hash reproduced mid-stage).
- [x] Limitations and failed approaches documented (nose-head rejection, holds, foot slide, scale assumption).
- [x] No paid inference ($0; local CPU + existing GPU).

## Decision

**GO to VIDEO-ANIME-04** — environments, props, attachments, cinematography.

## ANIME-04 scope guardrails (proposed, not authorized)

- Build on sidecars: `Environment`/`Prop`/`CameraSpec` contracts + deterministic continuity validators (costume/prop/presence from ANIME-01 `05-contracts.md`).
- Foot-contact handling and multi-character scenes stay OUT unless the validators demand them.
- No UE, no paid mocap, no hosted generation without separate authorization.
- Do NOT commence ANIME-04 in this stage. No commit/push performed.
