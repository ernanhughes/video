# 18 — Acceptance Decision

## Per-arm qualification (independent)

- **A (direct generative, AnimateDiff)**: NOT QUALIFIED. 0/7 instruction adherence across 3 seeded retries on frozen prompts; systematic top-down composition bias, duplication, empties. Fast (2 min/shot) but unusable for directed narrative. Wan direct: throughput-BLOCKED, capability untested on this box.
- **B (structured 3D)**: QUALIFIED. Control/continuity 4–5, identity 4, revision locality manifest-only, ~25–60 s/shot, $0. Artistic ceiling 2 (prototype look) — the reason C exists.
- **C1 (plain V2V finish)**: QUALIFIED WITH LIMITATIONS. Composition/motion/camera preserved; style transfer real; small-prop fidelity and grade control weak; interaction semantics dropped; ~15–40 min/shot (fails the 2× rule).
- **C2 (masked finish)**: QUALIFIED WITH LIMITATIONS. Background pixel-stable (2.6–3.0, mechanism solved 3/3); character upgrade clean on walk/closeup, flat on reach (shot-dependent prior limits); interaction semantics absent everywhere (orthogonal — belongs to the base). Same economics caveat as C1.
- **D (billboard 2D)**: QUALIFIED WITH LIMITATIONS (exploratory). Identity + headless + cheapest; no dialogue/props/acting proof. Full Inochi2D/Live2D path: DEFERRED with reasons.

No comparative winner is declared between qualified arms: B and C answer
different questions (control vs finish), and D is exploratory. The supported,
contradicted, or unresolved verdict on the original hypothesis:

**Supported with a boundary**: structured animation beats direct generation on
consistency, controllability, continuity, and revision cost (measured, not
close); it does NOT win on raw artistic finish — that is exactly what C2 adds
back while keeping the structure. The router (`17-architecture.md`), not any
single arm, is the production answer.

## Programme decision

**GO to ANIME-06** (AI visual inspection + bounded correction), scoped to
B+C2 with deterministic gates first per `17-architecture.md`. No commit, no
push. Human preference evidence remains the top missing input — requested,
not assumed.
