# 12 — Acceptance Decision: GO to ANIME-03

## Gate checklist (from the ANIME-02 authorization)

- [x] Repeatable headless rendering on the local machine (5 renders, ~9 s each, rc=0).
- [x] Recognizable, visually coherent anime-style character (contact-sheet accepted).
- [x] Plausible walking animation (2 gait cycles, counter-swing arms, knee flexion).
- [x] Independent camera modification (camA vs camB-side-pushin, motion untouched).
- [x] Independently controlled appearance modification — **genuine garment replacement** (torso/shin mesh swap + scarf add), scope recorded in manifest diff.
- [x] Existing VideoProject integration (validate OK, FFmpeg render OK, no IR leak).
- [x] Replay from recorded inputs (pixel-identical frames, identical MP4, config match).
- [x] No regression (26 → 35 tests, all pass).
- [x] No paid-service expenditure ($0; only ~1.5 GB local disk).
- [x] Asset provenance + commercial-use constraints recorded (`03-asset-manifest.md`).
- [x] Partial successes reported separately: none — all experiments passed outright.
- [x] Failure taxonomy available: no hardware/licensing/rendering/architectural failure occurred; three tooling bugs found and fixed (all documented).

## Decision

**GO to VIDEO-ANIME-03** — extract motion from video and retarget it onto Aria.

## ANIME-03 scope guardrails (proposed, not authorized)

- Tier-1: MediaPipe pose baseline (CPU, local) → drive Aria's FK joints; measure joint-tracking error + visual plausibility.
- Tier-2: MoCapAnything trial only against its published demo first (error/VRAM/license note before touching Aria).
- Keep the 12-bone puppet as the retarget; do not rebuild the character.
- No UE, no paid mocap, no hosted video-gen without separate authorization.
- Do NOT commence ANIME-03 in this stage. Awaiting separate authorization. No commit/push performed.
