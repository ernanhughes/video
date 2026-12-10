# VH-09 — Proposal: book-to-film compiler (informed by manual v0.2)

Building spec v0.2 by hand exposed exactly what a compiler must automate:
turn-taking allocation against measured speech durations, shot timing that
fits dialogue, asset variant generation (clean plates, idle states),
caption scheduling, and mix assembly with overflow guards. The fit-check
that caught two overflows IS the compiler's core check; the rest is
mechanics around it.

## Minimal compiler (proposed, not built)

Input: scene beats with dialogue lines (as in spec.json) + a voice
inventory (speaker -> SAPI voice + rate). Output: timed shot plan +
asset job list + per-shot mixed audio + a valid VideoProject.

- `tools/vh09/compile.py` (proposed): beats -> shots (one dialogue turn
  per caption slot, measured durations via SAPI probe synthesis),
  overflow ERROR (never silent truncation), deterministic asset naming,
  build-manifest with digests.
- VE-01's BeatToShotCompiler covers beat->shot planning from Writer
  narratives; this compiler covers shot->timeline assembly from a frozen
  Video spec. They meet at the shot plan: VE-01 produces candidate shots,
  the VH-09 compiler produces the executable timeline. Neither subsumes
  the other; the handoff format is the versioned spec JSON.
- No generative layout: panel composition stays template-driven until a
  layout model is qualified (none is).

## Acceptance sketch

Same 7 shots rebuilt by compiler from dialogue text alone (no hand-set
timings), timing preserved within ±0.5 s, overflow suite green, digest
reproducibility: same inputs -> byte-identical WAVs and panels.
