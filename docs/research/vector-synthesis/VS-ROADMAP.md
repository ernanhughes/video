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
| **VS-04** | Articulated vector actor, poses, 12 s performance | **EXECUTED** - 2D cutout rig; functional, not polished |
| **VS-05** | Performance refinement: segmented rig, IK contact, contact-constrained walk, gaze/emotion/speech channels | **EXECUTED** - 418 tests; 12 s film + 3 emotional clips; clean-clone rebuild; physical contact/lip-sync/natural gait not granted |
| **VS-06** | Complete SVG-based Awakening production and comparison | **EXECUTED** - 30 s, two actors, four retained dialogue lines, autonomous terminal states, free-model proposal; 437 tests; clean rebuild. Cinematic quality / physical contact / full model cut not granted |
| **VS-06A** | Isolated direction/performance/art candidates and full model-directed film | **EXECUTED** - six 30 s candidates, V6 model-directed, 0 director warnings, clean V5 rebuild, 445 tests; human preference/artistic quality NOT_EVALUATED |
| **VS-07** | Hybrid visual production: native camera, Blender lab, coverage | **EXECUTED** - 30 s hybrid H4, native 2× close-ups, Blender RGB/depth/mask, door occlusion, held-out director resolution; 453 tests; clean H4 rebuild. H5 synthesis NOT_EVALUATED; artistic quality NOT_QUALIFIED |
| **VS-08** | Intelligent diagnosis and correction | **PROPOSED** - `VS-08-PROPOSAL.md`; not started |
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

## Immediate next step after VS-06

Review `VS-06-RESULTS.md` and its separate gate verdicts. The delivered film is
complete and reproducible; cinematic quality, physical contact, natural gait
and a full model-directed cut are not granted.

`VS-07-PROPOSAL.md` proposes hybrid production and matched coverage. No VS-07
or VH-10 work has started. No later stage should auto-commence.
