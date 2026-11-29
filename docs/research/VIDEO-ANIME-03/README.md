# VIDEO-ANIME-03 — Motion Extraction and Character Retargeting

**Decision: GO to ANIME-04** (see `12-decision.md`). No commit, no push performed.
**Budget: $0.** No paid inference. All extraction/retarget/render local (CPU + RTX 2060).

## What was demonstrated

Motion genuinely extracted from an external video (Wikimedia Commons, CC BY 3.0, attributed) was transferred programmatically onto Aria without changing her identity. Motion now exists as two persistent, inspectable assets: a model-independent `pose_track/0.1` and a character-specific `aria_anim/0.1`.

| Experiment | Result |
| ---------- | ------ |
| E01 Extraction (MediaPipe full, VIDEO mode, 193 frames) | **PASS** — 193/193 present, ~0.1 s/frame CPU |
| E02 Representation (save/load/inspect independent of video+character) | **PASS** — `PoseTrack`/`AriaAnim` contracts + validators |
| E03 Retargeting onto Aria (identity unchanged) | **PASS** — same meshes/materials, new joint motion |
| E04 Quality (smoothness, ROM, correspondence, foot slide) | **PASS with documented limits** — smooth, human-asymmetric ROM; monocular depth noise; no foot lock |
| E05 Asset independence (2 cameras + costume + environment) | **PASS** — 4 shots, one anim asset |
| E06 Replay (extraction + retarget + render) | **PASS** — bit-identical track/anim/MP4 |
| E07 Negatives | **PASS** — 8 negative tests green |
| E08 Economics | **PASS** — recorded below; $0 |

## Map

1. `01-technology-selection.md` — research matrix and the MediaPipe decision
2. `02-implementation-record.md` — pipeline, files, debug history
3. `03-motion-representation.md` — `pose_track/0.1` + `aria_anim/0.1` spec
4. `04-retargeting-design.md` — math, gating, smoothing, root motion, rejected head model
5. `05-results.md` — per-experiment measurements
6. `06-visual-evidence.md` — comparison references
7. `07-reproducibility.md` — E06 hashes
8. `08-economics.md` — E08 timings, RAM/VRAM, cost
9. `09-licensing.md` — assessment of every input
10. `10-limitations.md` — honest limits incl. failed approaches
11. `11-regression.md` — 51-test suite
12. `12-decision.md` — GO to ANIME-04 with scope guardrails

Evidence in `evidence/`. Ledger: `../VIDEO-ANIME-LEDGER.md` (3 of 8).
