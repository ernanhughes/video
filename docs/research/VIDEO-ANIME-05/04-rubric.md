# 04 — Evaluation Rubric (frozen with protocol v1.0)

Weights: Artistic quality 20 · Character identity 15 · Motion quality 15 · Instruction adherence 15 · Object continuity 10 · Revision controllability 10 · Production economics 10 · Reproducibility 5. Individual scores always retained; composites must not hide failures (a beautiful clip that loses the cup fails continuity regardless of total).

## Operational anchors (0–5 each)

- **Artistic quality**: 0 broken/unwatchable · 1 crude but coherent · 2 prototype (current B0 level) · 3 polished stylized · 4 cinematic stills · 5 exceptional.
- **Character identity**: 0 unrecognizable/drifted · 1 same palette only · 2 recognizable, details drift · 3 stable face/costume across shots · 4 exact reuse · 5 pixel-stable asset.
- **Motion quality**: 0 static/slideshow · 1 movement, broken physics · 2 plausible stroll, visible slide · 3 natural gait, planted feet · 4 nuanced acting · 5 reference-quality.
- **Instruction adherence**: count of required beats present (pickup/carry/release/framing), 0–5 scaled.
- **Object continuity**: 0 props vanish · 2 minor pop · 3 stable with staged rigidity · 5 exact persistent state.
- **Revision controllability**: 0 regenerate everything · 2 shot-local regen · 4 asset-swap only · 5 parameter change.
- **Production economics**: measured $/min/GPU-min, scored relatively post-measurement (rubric: cheapest qualified = 5).
- **Reproducibility**: 0 stochastic, unseeded · 2 seeded, variance noted · 4 pixel-identical replays · 5 + full provenance.

No PSNR-as-aesthetics. Pairwise labels randomized at inspection. Evaluator identities recorded in `12-agreement.md`; no invented humans.
