# VS Roadmap — vector synthesis

Parallel to the VH programme. Statuses are evidence-based; a blocked stage
does not start the next one automatically.

| Stage | Objective | Status |
|---|---|---|
| **VS-00** | Audit Qwen-SVG, Unlimited-SVG, `code2video`, existing SVG pipeline | **PASS** — research + inventory; model execution blocked |
| **VS-01** | Safe SVG profile, persistent components, bounded revisions, demo | **PASS** — profile + component map + revisions + rendered MP4 |
| **VS-02** | Local Unlimited-SVG qualification and raster/vector benchmark | **EXECUTED, NOT PRODUCTION-QUALIFIED** - BF16 local run; 2/3 unique outputs safe; see VS-02R |
| **VS-02N** | Static sanitisation of rejected CHAR-001 | **EXECUTED** - valid derived asset; not a raw pass |
| **VS-03** | Text-to-SVG / graphical construction + Vector Arena | **EXECUTED (VS-03R)** — free-model nine-cell benchmark; model not production-qualified |
| **VS-03R** | Actual free-model nine-cell benchmark and generated production | **EXECUTED** — 8/9 safe; contact sheet + 6 s film |
| **VS-04** | Articulated vector actor, poses, 12 s performance | **EXECUTED** - 2D cutout rig; functional, not polished |
| **VS-05** | Performance refinement: segmented rig, IK contact, contact-constrained walk, gaze/emotion/speech channels | **EXECUTED** - 418 tests; 12 s film + 3 emotional clips; clean-clone rebuild; physical contact/lip-sync/natural gait not granted |
| **VS-06** | Complete SVG-based Awakening production and comparison | **EXECUTED** - 30 s, two actors, four retained dialogue lines, autonomous terminal states, free-model proposal; 437 tests; clean rebuild. Cinematic quality / physical contact / full model cut not granted |
| **VS-06A** | Isolated direction/performance/art candidates and full model-directed film | **EXECUTED** - six 30 s candidates, V6 model-directed, 0 director warnings, clean V5 rebuild, 445 tests; human preference/artistic quality NOT_EVALUATED |
| **VS-07** | Hybrid visual production: native camera, Blender lab, coverage | **EXECUTED** - 30 s hybrid H4, native 2× close-ups, Blender RGB/depth/mask, door occlusion, held-out director resolution; 453 tests; clean H4 rebuild. H5 synthesis NOT_EVALUATED; artistic quality NOT_QUALIFIED |
| **VS-08** | Evidence-grounded diagnosis and bounded correction | **EXECUTED** - findings, synthetic benchmark, corrections B/C, model diagnosis, corrected film, clean rebuild; 461 tests. Artistic quality NOT_QUALIFIED |
| **VS-08S** | Selective Jeveration synthesis + capability-grounded diagnosis | **EXECUTED** - two actual generations rejected; grounded diagnosis 3/3 after JSON repair; deterministic fallback; 468 tests |
| **H5** | Selective generative artistic synthesis | **OUTSTANDING** - route did not qualify a persistent asset |
| **VP-01** | Independent 82 s production from *Techno Prophet* | **EXECUTED** - two new actors, new corridor, 11-shot model direction, 3 bounded corrections, 82 s film; 0 new general capabilities; artistic quality NOT_QUALIFIED |
| **VM-01** | Multi-view actors and direction-aware performance | **EXECUTED** - 8 views, rear-view OTS, 33 px reverse retreat, restaged s8, dual shadows, facial channels; 504 tests; artistic assessment NOT_EVALUATED |
| **VI-01A** | Independent evaluation preparation | **CLOSED_WITH_LIMITATION** - branch `vi-01a-evaluation` at `15c5fdb`, tag `vi-01a-evaluation-v1.0.0`; gate closure `vi-01a-gate-closure` at `7f7ecd4`; no independent custodian/access control |
| **VI-01B** | Independent model and harness qualification | **BLOCKED** - genuine independent held-out run requires custodian, access-controlled labels, separate execution/scoring owner and reviewer |
| **VP-02** | Independent 74 s adaptation from *Latent* | **EXECUTED** - new actors/kitchen, visible pen/envelope interaction, rear-view OTS, compiler animatic, 2 corrections; 516 tests; accepted and merged at `619e253`; artistic quality NOT_QUALIFIED |
| **PHASE-04** | Cinematic quality, specialist intelligence and production studio | **PLANNED** - VP-02R closed; baseline `1e66adf`; see `VIDEO-PHASE-04-PLAN.md` |
| VS-09 | Qwen-SVG native model integration | Release dependent - do not treat as executable |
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

## Immediate next step after VP-02

VP-02R is closed. Read `VP-02-ACCEPTANCE.md`, then the Phase 04 programme:

- `VIDEO-PHASE-04-PLAN.md`
- `VIDEO-PHASE-04-BASELINE.md`
- `VIDEO-PHASE-04-CAPABILITY-INVENTORY.json`
- `VIDEO-PHASE-04-INTEGRATION-LEDGER.md`
- `VIDEO-PHASE-04-QUALITY-BENCHMARK.md`
- `VIDEO-PHASE-04-RESOURCE-POLICY.md`
- `VP-03-PRODUCTION-PROPOSAL.md`

Run the VP-02 and VM-01 blind packages. Dispatch the specialist workstreams
explicitly; do not start them by opening a report. VI-01A remains closed with
an independence limitation, and VI-01B remains blocked. No VP-03, VS-09, VS-10
or VH-10 work has started. No later stage should auto-commence.
