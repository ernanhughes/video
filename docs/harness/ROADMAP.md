# VIDEO-HARNESS — Roadmap (VH-00 … VH-15)

Status ledger. Each upgrade ships independently with evidence and an
acceptance verdict; a verdict of BLOCKED stops the line — later upgrades
do not start on an unaccepted foundation.

| Upgrade | Scope | Status |
|---|---|---|
| VH-00 | Baseline and architecture: inventory, test/render evidence, boundaries, promotion map | **Done 2026-12-09** — see `VH-00-BASELINE.md`, verdict PASS |
| VH-01 | Model capability registry: versioned entries, discovery, CLI, Jeveration spec | **Done 2026-12-09** — see `VH-01-RESULTS.md`, verdict PASS (with follow-ups) |
| VH-02 | Jeveration integration through a governed adapter | **Done 2026-12-09** — see `VH-02-RESULTS.md`, verdict ACCEPTED (merge `b01155d`) |
| VH-03 | Multi-model scheduling: residency, VRAM budget, provider routing | **Done 2026-12-09** — see `docs/harness/VH-03-RESULTS.md`, verdict ACCEPTED (commit `3347d00`, visual limits noted) |
| VH-03P | Performance investigation (load/infer split, memory discrepancy) | Proposed — bounded, no production changes |
| VH-04 | Persistent characters and identity | **Done 2026-12-09** — see `docs/harness/VH-04-RESULTS.md` |
| VH-04L | Minimal video laboratory (read-only HTML inspection) | Proposed |
| VH-05 | Deterministic feature preservation (emblem) | **Done 2026-12-09** — see `docs/harness/VH-05-RESULTS.md` |
| VH-06 | Hybrid visual synthesis: reusable components + deterministic correction | **Done 2026-12-09** — see `docs/harness/VH-06-RESULTS.md` |
| VH-06L | Visual Laboratory (interactive inspection) | Proposed, separate-agent task — see `docs/harness/VH-06L-LABORATORY.md` (static report starter done) |
| VH-07 | Persistent world, programmed animation, temporal synthesis | **Done 2026-12-09** — see `docs/harness/VH-07-RESULTS.md` |
| VH-08 | Animated film: 7-shot persistent V2 (speech, walk loop, captions, crossfade) + opacity-alpha fix | **Done 2026-12-10** — see `docs/harness/VH-08-RESULTS.md`, verdict PASS (lip sync deferred by design; CHAR-001 stays unqualified) |
| VH-09 | Book-to-film compiler | Proposed — see `docs/harness/VH-09-PROPOSAL.md` (beats→timeline compiler seam; not built) |
| VH-10 | Production studio: inspect/edit/regenerate/assemble shots | Not started |
| VH-11 | First complete 30–60 s benchmark film (8-shot facility/conversation spec) | Not started |
| VH-12 | Component qualification and quality attribution | Not started |
| VH-13 | Intelligent correction: model-driven diagnosis and repair | Not started |
| VH-14 | Production learning: preference and training datasets | Not started |
| VH-15 | Model compression: distillation, Theta experiments | Not started |

The mid-programme quality dashboard and consolidated-learning objectives
remain goals, not commitments: aggregate scores and merging experiments
ship only when the underlying measurements are calibrated (per the
programme's own cautions).
