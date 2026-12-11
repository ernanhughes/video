# VS Roadmap — vector synthesis

Parallel to the VH programme. Statuses are evidence-based; a blocked stage
does not start the next one automatically.

| Stage | Objective | Status |
|---|---|---|
| **VS-00** | Audit Qwen-SVG, Unlimited-SVG, `code2video`, existing SVG pipeline | **PASS** — research + inventory; model execution blocked |
| **VS-01** | Safe SVG profile, persistent components, bounded revisions, demo | **PASS** — profile + component map + revisions + rendered MP4 |
| **VS-02** | Local Unlimited-SVG qualification and raster→vector benchmark | **EXECUTED, NOT PRODUCTION-QUALIFIED** — BF16 local run; 2/3 unique outputs safe; see VS-02R | **VS-02N** | Static sanitisation of rejected CHAR-001 | **EXECUTED** — valid derived asset; not a raw pass |
| **VS-03** | Text-to-SVG / graphical construction + Vector Arena | **EXECUTED (VS-03R)** — free-model nine-cell benchmark; model not production-qualified |
| **VS-03R** | Actual free-model nine-cell benchmark and generated production | **EXECUTED** — 8/9 safe; contact sheet + 6 s film |
| VS-04 | Persistent vector characters/components across productions | Proposed — demo proves the asset contract, not library-wide adoption |
| VS-05 | Reusable vector motion/animation | Proposed — current demo uses VideoProject x-motion; SVG-native animation separate |
| VS-06 | Complete SVG-based Awakening production | Proposed — compare vector vs Blender vs raster |
| VS-07 | Hybrid raster/vector/geometry synthesis | Later |
| VS-08 | Vector Arena and targeted correction | Later |
| VS-09 | Qwen-SVG native model integration | Release dependent — do not treat as executable |
| VS-10 | Learned vector construction/compression | Research |

## Promotion gates

- A representation is not a model. Qwen-SVG remains a representation study
  until weights and inference code exist.
- A model is not a qualified capability. Unlimited-SVG must pass the
  paired benchmark and measured resource gates before registration.
- Visual fidelity is not semantic editability. Component maps must be
  validated against real group ids; no labels are invented from geometry.
- SVG never replaces `VideoProject`. It is an asset source and optional
  rendering representation.

## Immediate next step after this branch

If VS-01 is accepted, either:

1. authorise Unlimited-SVG download and run VS-02A/B in an isolated
   Linux/WSL2 environment, or
2. proceed to VS-03 with an authorised text model and the constrained
   operation language, leaving VS-02 blocked.

No later stage should auto-commence.
