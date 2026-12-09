# VH-02 — Results (recorded 2026-12-09)

Branch: `vh-02` (from `main` @ `22c50b0`). All inference below used the
authorized gate only: `VIDEO_ALLOW_GENERATIVE=1` in the experiment shell
**plus** `--authorize` on every invocation. No paid inference, no downloads,
no upstream modifications.

## Implementation changes

- `src/video_models/` (new): `execution.py` (governed isolated subprocess:
  argv-only, explicit cwd, timeout + process-tree kill, atomic publish,
  output containment, per-PID + total GPU sampling, cleanup verification,
  cooldown on unverified cleanup), `receipts.py` (per-run dirs + JSONL index),
  `jeveration.py` (adapter 0.1: t2i/hed/depth/colorize/anime/ghibli/watercolor
  via shipped CLIs + narrow dense contract), `__init__.py`.
- `src/video_cli/generate.py` (new): `generate image|dense`, `runs
  list|inspect|assess`.
- `src/video_cli/models.py`: dimension-based `check`, new `verify`
  (cached digests), `qualify` (identity-bound), `benchmark`.
- `src/video_harness/registry.py`: schema 0.2 (identity snapshot, stale
  flag, per-capability qualification + notes, digest fields, 0.1 migration,
  adapter/dependency/digest preservation across discovery refresh).
- `src/video_harness/discovery.py`: hub revision from cache, indoor-scope
  notes on dense capabilities.
- `pyproject.toml`: `src/video_models` packaged.
- `benchmarks/visual/v0.1/`: versioned corpus (4 cases) + outputs dir.
- `examples/harness/jeveration-demo/`: canonical `demo.json` + assets.
- `.gitignore`: runs/*/benchmark-outputs/demo-binaries ignored, receipts
  index committed.
- Tests: `test_adapter_governance.py` (14), `test_generate_cli.py` (13),
  `test_registry_hardening.py` (18 new + updates). Full new-code battery:
  **66 passed** at record time (21 + 18 + 14 + 13).

## Real inference attempts and outcomes (13 attempts, 12 succeeded)

| Run | Experiment | Capability | Wall | Peak total GPU | Outcome |
|---|---|---|---|---|---|
| R-…1e1570 | JEV-01 cold smoke | t2i sunflowers s0 | 116.4 s | n/a (sampler fixed after) | succeeded, 430 KB PNG, matches prompt |
| R-…1d6c8f | JEV-03 same seed | t2i sunflowers s0 | 77.0 s | 11 954 MB | **identical SHA256 to JEV-01: reproducible** |
| R-…5669c6 | BENCH-001 | t2i portrait s7 | 66.2 s | 11 929 MB | succeeded, matches rubric |
| R-…a830bc | BENCH-002 | t2i lab s7 | 89.4 s | 11 932 MB | succeeded, matches rubric |
| R-…46b5ea | BENCH-003 | t2i two figures s7 | 60.0 s | 11 921 MB | succeeded, matches rubric |
| R-…76949d | BENCH-004 | t2i corridor s7 | 64.3 s | 11 897 MB | succeeded, matches rubric |
| R-…bd112f | JEV-04a | t2i sunflowers s1 | 78.4 s | 11 945 MB | succeeded, distinct digest |
| R-…220aa9 | JEV-04b | t2i sunflowers s2 | 79.6 s | 11 969 MB | succeeded, distinct digest |
| R-…27972f | JEV-07 attempt 1 | style(anime) | 6.6 s | failed fast | **harness bug**: relative input path vs subprocess cwd |
| R-…123095 | JEV-07 retry | style(anime) | 127.3 s | 11 958 MB | succeeded, composition preserved |
| R-…ade17b | JEV-05 | hed from BENCH-004 | 151.0 s | 11 961 MB | succeeded, layout preserved |
| R-…b4231e | JEV-06 | depth from BENCH-002 | 110.2 s | 11 918 MB | succeeded, layout preserved |
| R-…6787ce | JEV-08 | dense seg+depth+normal room_1 | 675.2 s | 11 968 MB | succeeded, all maps sane, no NaN |

Locations: `runs/<run-id>/` (receipt.json, stdout/stderr logs, outputs/);
index `runs/receipts.jsonl`. Benchmark PNGs:
`benchmarks/visual/v0.1/outputs/jeveration-local/BENCH-00{1..4}.png`.
Demo copies: `build/vh02/jev*.png` (gitignored scratch).

JEV-02 sequential stability: 12 consecutive cold loads, zero model
failures, zero timeouts, zero unverified cleanups (all cooldowns clear).

## First generated video (JEV-11)

`examples/harness/jeveration-demo/demo.json` (11.0 s, 1280×720 @ 30 fps):
lab → engineer → team, slow zooms, cross-fades, titles; ffmpeg render;
ffprobe-verified (video stream, 1280×720, 30 fps, 11.0 s); one frame per
scene extracted and visually confirmed against the source assets
(`build/vh02/demo-f{1,2,3}.png`). Two issues hit and resolved: theffmpeg
renderer rejects opacity animation on text layers (explicit fail-fast;
demo uses y-slide instead), and an over-wide x-pan exposed a black bar
in scene 2 (authoring error, fixed to a slow zoom, re-rendered, re-verified).

## Failure modes observed

1. Wrong gate variable (`..._INFERENCE` vs runtime `VIDEO_ALLOW_GENERATIVE`):
   first JEV-01 refused by GuardedProvider; fixed across code/docs, added
   CLI robustness (run_id in provenance, graceful no-receipt path).
2. Relative `--input` vs subprocess cwd: fixed by CLI-side absolutization +
   fail-fast existence check.
3. `discover --apply` wiped operator-set adapter and verify-recorded
   digests: fixed with always-preserve merge rules + regression tests.
4. Per-PID GPU accounting unavailable on WDDM: 0.0 artifact replaced by
   explicit unknown + total-GPU sampling; first receipt kept as history
   with the artifact documented here, not rewritten.

No model-side failure occurred in 12 successful + staged runs. Fixture
tests cover timeout kill, non-zero exit, atomic-publish refusal,
cooldown, and gate refusal.

## Known limitations

- Load/inference split not observable via CLI; walls are end-to-end.
- Per-process GPU attribution unavailable; totals are upper bounds.
- Host peak memory unmeasured (no psutil; recorded unknown).
- ghibli/watercolor/colorize implemented, unexercised, unqualified.
- Dense semantic accuracy NOT_EVALUATED (maps structurally sane only).
- No warm inference: every image pays a full cold load (VH-03 input).
