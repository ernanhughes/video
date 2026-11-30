# 17 — Architecture Recommendation

Treat the studio as a **router**, not a single pipeline (authorization §8).

Evidence for routing, per shot class:

| Shot class | Route | Why (measured) |
| ---------- | ----- | -------------- |
| Character acting, interaction, continuity | B (structured 3D) | Only arm with validated state, persistence, revision locality |
| Beauty close-ups / establishing frames | B→C2 (masked finish) | bg pixel-stable (2.6–3.0), character upgraded, motion preserved |
| Atmosphere, dreams, texture shots | A-class generative | No state to preserve; judge on looks alone (untested here — do not claim) |
| Dialogue-heavy / educational presenters | D (billboard 2D, exploratory) | Cheapest render, identity-stable; unproven for acting/props |
| Anything requiring new state (grasp, sit, speak) | B only | No other arm demonstrated state transitions |

Hard rules for the router: (1) never route state-carrying shots to stateless
generators; (2) finishing (C) only over validated B base; (3) VLM scores
advisory only until a discriminative judge exists; (4) ComfyUI/JSON graphs are
execution tools, never the canonical representation (sidecars remain canonical).

ANIME-06 should build the inspection→correction loop on B+C2 with deterministic
gates first (presence/pose/prop checks from sidecar state), VLM second.
