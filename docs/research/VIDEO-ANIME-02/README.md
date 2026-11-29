# VIDEO-ANIME-02 — Persistent Character and Headless Rendering Qualification

**Decision: GO to ANIME-03** (see `12-decision.md`). No commit, no push performed.
**Budget:** $0 spent. No paid services, no Unreal, no PyTorch, no MoCapAnything, no heavy generative models installed.

## What was established

Our software programmatically controls a persistent anime-style puppet — one character asset, one motion asset, four rendered shots — with independent camera and costume control, VideoProject integration, and pixel-identical replay. No interactive Blender use was required after asset authoring (and authoring itself was a script).

| Experiment | Result |
| ---------- | ------ |
| E01 Baseline walk (1280×720, 48f, EEVEE) | **PASS** — 48/48 frames, ~9–10 s render, recognizable puppet, plausible gait |
| E02 Camera independence (side + push-in) | **PASS** — same character+motion, visibly different framing |
| E03 Costume locality (winter garment swap) | **PASS** — red coat + long pants + scarf meshes; identity retained |
| E04 VideoProject integration | **PASS** — existing validate OK, FFmpeg render OK, no IR changes |
| E05 Replay from manifest | **PASS** — pixel-identical frames (PSNR inf), identical MP4 bytes |
| E06 Motion reuse (dusk street env) | **PASS** — same character+motion in new environment |
| E07 Headless programmability | **PASS** — all renders via `blender --background --python-exit-code 1 --python ...` |
| E08 Contact-sheet visual acceptance | **PASS** — human-inspected sheets in `evidence/` (exit code alone was never accepted) |

## Map

1. `01-baseline-environment.md` — repo status, test baseline, hardware
2. `02-blender-record.md` — pinned Blender install + compatibility
3. `03-asset-manifest.md` — acquisition, licensing, deferred VRoid/Mixamo paths
4. `04-character-motion-inventory.md` — Aria puppet + walk cycle spec
5. `05-sidecar-contract.md` — minimal cinematic sidecar (`src/video_runtime/cinematic.py`)
6. `06-commands.md` — reproducible commands
7. `07-results.md` — measurements per experiment
8. `08-contact-sheets.md` — visual evidence references
9. `09-integration.md` — E04 evidence
10. `10-regression.md` — test results (35 passed)
11. `11-limitations.md` — honest limits (rigid segments, foot slide, procedural look)
12. `12-decision.md` — GO to ANIME-03 with scope

Related: `../VIDEO-ANIME-01/` (CONDITIONAL GO input), `../VIDEO-ANIME-LEDGER.md` (programme tracker).
