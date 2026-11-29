# 12 — Economics Report (E09)

$0 everywhere (no services, no licenses, no quota).

| Step | Wall time | Peak VRAM (system) |
| ---- | --------- | ------------------ |
| Asset fetch (11 GLBs, ~150 KB) | ~1 min (one-time) | — |
| Measure + anchor authoring | ~15 min human | — |
| W1 establish (72f) | ~22 s | ~4.5 GB |
| W2/W4/W5 interaction (96f) | ~29–31 s | ~4.5–4.8 GB |
| W3 closeup (72f) | ~22 s | ~4.5 GB |
| IK stance + bake (72f, no render) | <30 s | CPU + Blender process |
| w1ik comparison render | ~20 s | ~4.6 GB |
| FFmpeg encode + contacts | <1 s/shot | negligible |

Marginal cost per new shot in an existing environment: one manifest (~5 min authoring) + ~25 s render. Reuse (W5 dusk, W4 book) required zero new assets. Environment build is the fixed cost; shots are the cheap part — the amortization direction ANIME-07 must measure.
