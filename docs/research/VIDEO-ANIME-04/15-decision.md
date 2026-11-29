# 15 — Acceptance Decision: GO to ANIME-05

## Gate checklist

- [x] Reusable environment assembled + rendered programmatically (cafe@v1, 8 CC0 GLBs + 2 fixtures).
- [x] Existing character + motion operate inside it (walk-sands, same hashes, correct occlusion, no penetration).
- [x] Props have stable identities + independently controlled transforms (cup/book instances, keyframed empties).
- [x] Attachment + release executed and represented (f40/f75 + state methods).
- [x] Object state persists across cinematic shots (W1→W2→W3 boundary checks + 10 s integration render).
- [x] Structural continuity violations detected (14 seeded failures; teleport/holder/missing all fire).
- [x] Existing capabilities functional (72/72 green; prior MP4 hashes reproduced).
- [x] Provenance + licensing recorded (CC0 chain, fixture labels, STAGED enforcement).
- [x] Rendered evidence inspected (7 evidence images, rejected framings documented).
- [x] $0 spent.
- Foot-contact reported separately (`06-contact-ik.md`): bounded success, FK retained, limits explicit — does not block per the authorization.

## Decision

**GO to VIDEO-ANIME-05** — controlled 2D / 3D / generative / hybrid comparison.

## ANIME-05 guardrails (proposed, not authorized)

- Use cafe@v1 + Aria + walk-sands as the fixed comparison rig; hold out costume/camera/prop/lighting revisions per ANIME-01 §7 (already piloted here as W4/W5).
- Define the human+VLM judging rubric and agreement threshold before rendering a single comparison frame.
- No new architecture without a failing validator to justify it. Do NOT commence ANIME-05, commit, or push.
