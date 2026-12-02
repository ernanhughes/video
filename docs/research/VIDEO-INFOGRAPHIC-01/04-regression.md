# 04 — Regression

- New `tests/test_infographic.py` (7 tests): config totals, exact/monotonic
  schedule for A and B (via the TS verifier), VideoProject validation,
  output stream consistency (MP4/GIF/WebM/PNG), and presence of final frames.
- Full suite after the change: **113 passed** (`pytest -o addopts=""`).
- Existing Video functionality untouched: canonical models, renderers,
  cinematic sidecars, library, evaluators, providers and all prior tests
  remain green.
- Note: the schedule test shells out to `npx tsx` and skips cleanly if the
  Remotion dependencies are absent, so the Python suite stays runnable
  without Node.
