# 10 — Reproducibility

- All new artifacts are deterministic: evaluator results (pure functions of
  frames/mattes/anim), search configs (seeded RNG, nested budgets share the
  first 12), revision manifest (JSON, sha `3930767d…`).
- Blender renders: deterministic given manifest + assets (established in
  ANIME-02..05; revision preview sha `7b4eb5df…`, candidate `61ae4ab2…`).
- Provider layer is replay-first: recorded fixtures are byte-stable;
  simulated outputs are labeled and never counted as inference evidence.
- Command line, environment, thresholds and input hashes are recorded in this
  dossier and in run_report.json for every render.
- No stochastic generative inference occurred, so no statistical-
  reproducibility caveat applies to this stage's results.
