# 09 — Reproducibility

- Library build is deterministic: promoted asset hashes stable; catalogue JSON
  regenerable; `verify()` returns zero problems.
- A/B renders: walk output pixel-identical between arms (PSNR inf); book
  39.3 dB (small scene differences, same structure).
- Search: seeded RNG, fixed scoring; reruns identical.
- Versioning: v1 render sha unchanged after v2 added.
- All commands recorded in the dossier; artifacts retained under `.tools/anime07/`.
- No stochastic inference occurred (zero policy), so no statistical caveat.
