# ANIME-06 status

**COMPLETE** (see `14-decision.md`). No commit/push. 88/88 tests.

Headline results:
- Quality-check suite (`src/video_runtime/evaluators.py`) with honest
  NOT_EVALUATED paths; qualified on labelled ANIME-05 footage.
- S2 head-crop defect detected (framing FAIL 0.0), revised by camera
  pull-back, verified (PASS 0.0125) with originals untouched.
- Structured search: 12/50/200 configs scored at 630–2064/s; preview-first;
  larger budgets yield more valid alternatives, not a better maximum.
- Provider interface implemented and tested: replay/simulated/guarded;
  real inference disabled by default (`VIDEO_ALLOW_GENERATIVE=1` required).
- Zero new generative inference; Blender-only GPU use (≤57 s per render).

Files: 03 evaluators · 04 qualification · 05 search · 06 correction ·
07 knowledge · 08 router · 09 VLM (deferred) · 10 repro · 11 economics ·
12 regression · 13 limitations · 14 decision · 00 amendment · 01 baseline ·
02 provider interface.

Evidence: `evidence/` (revision before/after sheets, candidate preview).
