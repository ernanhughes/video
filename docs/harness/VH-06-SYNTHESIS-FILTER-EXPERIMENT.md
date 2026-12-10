# VH-06 — Synthesis filter experiment (WP-H)

Single bounded run: style/anime finishing over the corrected R1
(`R1-anime-finish.png`, receipt retained, ~2 min GPU). Result: the whole
frame — including the protected emblem — is reinterpreted in anime style.
Composition survives; protected pixels do not.

Verdict: generative finishing, as available in the installed Jeveration
(hed/depth/colorize/style tasks only), destroys protected-component
identity by design. No supported finishing operation preserves an
overlaid asset while improving the rest. The deterministic bypass
(original composite) remains the production path. A masked/region-aware
finishing pass would change this assessment; no such capability is
installed — recorded blocker, not a roadmap promise.

CLIP corroborates insensitivity, not identity: corrected-vs-original
cosines move 0.93→0.95 (R1), ~0.00 (R5); whole-image similarity cannot
see a 55px change. Feature measurement (template 0.996+ on corrected)
is the operative instrument for this task.
