# VH-08 — Proposal: dialogue, voices and audio sync (owner-directed)

VH-07 proved SAPI can carry dialogue (4 lines, timed, verified present).
VH-08 makes speech a first-class production track:

1. **Speech manifest**: per-line {speaker, voice config, text, emotion,
   timing anchor} derived from the benchmark screenplay; versioned, digest-bound.
2. **Voice configuration**: per-character SAPI voice + rate manifest
   (Maya=Zira, Theo=David established in VH-07). Qwen3-TTS weights are NOT
   cached (hub holds only refs) — neural TTS is blocked on a download
   decision, explicitly out of VH-08 scope unless authorised.
3. **Timeline assembly**: dialogue + ambience + sfx on the production
   timeline (reuse anime08's numpy/brown-noise pattern as reference
   implementation, not as a dependency).
4. **Lip sync**: explicitly deferred — placeholder mouth shapes or static
   heads until a phoneme path exists. No fake lip-sync claims.
5. **Evaluation**: word intelligibility spot-checks (human), timing
   adherence measured against anchors, audio presence per shot (automated).

Acceptance: one scene with correctly assigned, timed dialogue WAVs muxed
into the MP4 through the existing audio-layer path, plus manifest and
verification — the VH-07 pipeline already supports this; VH-08 makes it
a contract.
