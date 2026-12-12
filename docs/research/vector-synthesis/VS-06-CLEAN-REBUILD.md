# VS-06 — Clean-workspace rebuild

Recorded 2026-12-12. A fresh clone of commit `1e3ed11` was rebuilt with no
frame caches, no compiled media and no model call.

## 1. Method

```powershell
git clone C:\Projects\video C:\Users\ernan\AppData\Local\Temp\opencode\vs06-clean3
cd C:\Users\ernan\AppData\Local\Temp\opencode\vs06-clean3
$env:PYTHONPATH = "$PWD\src"
C:\Projects\video\venv\Scripts\python.exe tools\vs06\rebuild_clean.py
```

The clone starts clean (`clean_before_build: true`). The rebuild runs:

1. asset preparation (environment, terminal states, Theo derivation, copies);
2. 900-frame film build, seven shot encodes, audio mix and canonical project;
3. canonical contracts (world, shot manifests, pose track, catalogue);
4. reports (contact sheet, comparisons, HTML);
5. model-proposal still comparison from the retained proposal.

The director model is **not** rerun. Its proposal is retained input.

## 2. Result

| Check | Result |
|---|---|
| Film SHA-256 | **PASS** `d8c3c40a…56216a` |
| Trace SHA-256 | **PASS** `c0b922a7…49581e` |
| Project SHA-256 | **PASS** `52e6619e…db1b48` |
| Contracts SHA-256 | **PASS** `44ed37bb…b89b` |
| Environment SVG | **PASS** `814b2e01…62d3d4` |
| Maya rig | **PASS** `c2525521…6634a5` |
| Theo rig | **PASS** `585953d8…d6ca52` |
| Shot s1–s7 | **PASS** (all seven) |
| Contact sheet | **PASS** `52c7a31b…9f7286` |
| Original-vs-VS-06 comparison | **PASS** `669eed37…2bd25af` |

Overall: **PASS**. Report:
`productions/awakening-vector-v1/clean-rebuild.json`.

## 3. Timings

| Step | Time |
|---|---|
| Asset preparation | 1.45 s |
| Film build (900 frames, two actors, audio, project) | 183.12 s |
| Canonical contracts | 0.48 s |
| Reports | 4.42 s |
| Model-proposal stills | 1.52 s |
| **Total** | **≈190.99 s** |

## 4. Dirty files after rebuild

Only:

```
M productions/awakening-vector-v1/manifest.json
```

This is the wall-clock `timing_s.build` field. All media, trace, project,
contracts and rig hashes are identical. The generated frame directories are
ignored and are not inputs.

## 5. What this proves / does not prove

Proves:

- the committed source narrative, actor rigs, environment, terminal states,
  voice WAVs, motion code and retained director proposal are sufficient to
  rebuild the film and evidence;
- no manual operation, local cache, `build/` directory or uncommitted asset is
  required;
- the rebuild is byte-identical for all film/shot/comparison media;
- deterministic rebuild does not depend on the model being available.

Does not prove:

- cross-platform/cross-toolchain reproducibility (same Windows host, FFmpeg,
  Python/venv and SVG rasteriser);
- that the model proposal is artistically good;
- that a clean rebuild of the model call itself is deterministic (the model is
  never rerun);
- independent human quality.

## 6. Regression

- Full suite: **437 passed**.
- `video_cli.main validate productions/awakening-vector-v1/project.json`: `OK`.
- Film probe: 30.000 s, 1280×720, 30 fps, H.264/AAC.
