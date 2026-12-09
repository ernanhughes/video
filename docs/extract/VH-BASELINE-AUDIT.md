# VH Baseline Audit — reconciled status ledger (recorded 2026-12-09, branch `vh-03`)

Read-only audit. No production code modified, no generative inference run
(`VIDEO_ALLOW_GENERATIVE` never set by this audit). All inference facts below
are quoted from committed receipts and docs, not re-measured.

## 1. Reconciled verdict: VH-02 is DONE; ROADMAP.md is stale

`docs/harness/ROADMAP.md` line 11 says VH-02 is "Specified, not started".
That is **false on current `main`**. VH-02 was accepted and merged:

- Merge commit `b01155d` "Merge vh-02: VIDEO-HARNESS-02 Jeveration
  integration (ACCEPTED)", merging `b0d9386` onto `22c50b0`
  (the VH-00/VH-01 merge). Current checkout is branch `vh-03`, one working
  change ahead (see §4).
- Code present on disk: `src/video_models/__init__.py`, `execution.py`
  (governed isolated subprocess), `receipts.py` (per-run dirs + JSONL index),
  `jeveration.py` (adapter 0.1, `ADAPTER_VERSION = "0.1"`).
- CLI present: `src/video_cli/generate.py` (`generate image|dense`,
  `runs list|inspect|assess`), `src/video_cli/models.py` (`verify`,
  `qualify`, `benchmark` added to the VH-01 `list|discover|inspect|check`).
- Registry at schema **0.2**: `config/models.json` holds `jeveration-local`
  with `adapter="jeveration"`, `adapter_version="0.1"`,
  `qualification="adapter_integrated"`, identity fingerprint
  `42c5be73c5bb69724cdb3bf4833998ea`, checkpoint digests for
  `jeveration.pt` / `decoder512.pt` / `source_decoder512.pt`,
  `verified_at="2026-12-09T22:26:13+00:00"`, and
  `resources.measured=true` (`vram_gb=11.9` with WDDM-caveat notes).
- Receipts present: `runs/receipts.jsonl` contains **13 lines (13 attempts)**,
  run IDs `R-20261209T222055-1e1570` … `R-20261209T224352-6787ce`,
  matching the 13-row table in `VH-02-RESULTS.md` (12 succeeded + 1 failed
  first JEV-07 attempt `R-…27972f`, harness-side relative-path bug, retried
  successfully as `R-…123095`). First receipt retains the documented
  `peak_gpu_mem_mb: 0.0` WDDM artifact as history (see VH-02-RESULTS §
  "Failure modes observed" item 4).
- First video present: `examples/harness/jeveration-demo/demo.json`
  (11.0 s, 1280×720 @ 30 fps, 3 scenes) and `demo.mp4` both exist on disk.
  (ffprobe re-verification was **not** re-run in this audit — stated as
  recorded in VH-02-RESULTS JEV-11, not re-proven here.)
- Qualification recorded: `docs/harness/VH-02-QUALIFICATION.md`
  (global `adapter_integrated`, per-capability verdicts) and resource profile
  `docs/harness/VH-02-RESOURCE-PROFILE.md` both dated 2026-12-09.

**Conclusion:** the true ledger is VH-00 Done, VH-01 Done, **VH-02 Done
2026-12-09**, VH-03 in-progress (uncommitted WIP, see §4). The ROADMAP row
for VH-02 is the stale document, not the missing work.

## 2. Done vs proposed

| Item | State | Evidence |
|---|---|---|
| VH-00 baseline (IR v0.3, ffmpeg render, 119 tests) | Done | `VH-00-BASELINE.md`; untouched by harness branches |
| VH-01 registry (schema 0.1→0.2, discovery, CLI) | Done | `VH-01-RESULTS.md`; `src/video_harness/{registry,discovery,capabilities}.py` |
| VH-02 adapter + receipts + CLI + qualify/verify/benchmark | Done | `VH-02-RESULTS.md`, `VH-02-ADAPTER-CONTRACT.md`; `src/video_models/`; 13 receipts in `runs/receipts.jsonl` |
| VH-02 per-capability qualification | Done (bounded) | `VH-02-QUALIFICATION.md`; `config/models.json` `capability_qualification` (7 capabilities `owner_demonstrated`, `image.colorize` absent = unqualified) |
| VH-02 resource profile (cold loads, ~11.9 GB) | Done (bounded) | `VH-02-RESOURCE-PROFILE.md`; registry `resources` notes |
| First Jeveration-sourced video (JEV-11) | Done | `examples/harness/jeveration-demo/demo.json` + `demo.mp4` |
| VH-01 follow-ups 1–3 (verify digests, measured resources, qualify cmd) | Done in VH-02 | `models verify`, `models qualify`, `resources.measured=true` |
| VH-01 follow-up 4 (dense indoor-scope noted, not enforced) | Still open | `capability_notes` only; adapter does not gate on scene type |
| VH-03 residency / routing / calculator | Proposed only | `VH-03-PROPOSAL.md`; WIP on branch `vh-03`, **uncommitted, unreviewed** (see §4) |
| VH-04 … VH-15 | Not started | No code observed; ANIME-08 staging (`tools/anime08`) is the only film-track precursor |

### Benchmark / demo outputs not on disk in this checkout

`benchmarks/visual/v0.1/` contains `README.md` + `cases.json` only — no
`outputs/jeveration-local/BENCH-00{1..4}.png` observed.
`examples/harness/jeveration-demo/` contains `demo.json` + `demo.mp4` only —
no `assets/` subdir observed (demo.json references `assets/lab.png`,
`assets/engineer.png`, `assets/team.png`). This is consistent with
VH-02-RESULTS (outputs/scratch are gitignored; receipts index committed)
but means **image/digest evidence for BENCH/JEV runs was not re-verified
from PNG bytes in this audit** — only from `runs/receipts.jsonl` entries
and the committed `config/models.json` digests.

## 3. Stale docs to fix (Video repo, owner to edit — not this audit)

1. `docs/harness/ROADMAP.md` line 11: VH-02 "Specified, not started —
   see `VH-02-JEVERATION-SPECIFICATION.md`" → change to
   "**Done 2026-12-09** — see `VH-02-RESULTS.md`, verdict (accepted,
   merge `b01155d`)". VH-03 row should note WIP on branch `vh-03`.
2. `docs/harness/ARCHITECTURE.md` boundaries table: `video_models`
   "Not started; specified for VH-02" → implemented in VH-02
   (`execution.py`, `receipts.py`, `jeveration.py` v0.1). The
   `video_production` / `video_intelligence` / `video_learning` rows remain
   accurate (not started), but the table should acknowledge the uncommitted
   VH-03 additions (`video_harness/leases.py`, `video_models/resident.py`)
   once committed.
3. `docs/harness/VH-02-JEVERATION-SPECIFICATION.md` line 3: "Status:
   **specification only**. No adapter code written, no inference executed."
   → superseded by `VH-02-RESULTS.md`. Keep as the historical spec, but the
   header must point forward (it currently reads as current status).
4. `docs/harness/VH-01-RESULTS.md` § "Known limitations / follow-ups":
   items 1–3 are resolved by VH-02 (`models verify` with cached digests,
   measured `resources`, `models qualify`) and should be marked resolved;
   item 4 (indoor scope unenforced) remains open.
5. `config/models.json` per-capability `evidence_refs`: all seven qualified
   capabilities list the **same five receipts**
   (`R-…1e1570`, `R-…123095`, `R-…ade17b`, `R-…b4231e`, `R-…6787ce`).
   The BENCH-001…004 runs and the reproducibility/diversity runs
   (`R-…1d6c8f`, `R-…5669c6`, `R-…a830bc`, `R-…46b5ea`, `R-…76949d`,
   `R-…bd112f`, `R-…220aa9`) are cited in `VH-02-QUALIFICATION.md` but not
   in the registry entry. Recommend per-capability evidence lists that match
   QUALIFICATION.md (VH-12 attribution follow-up), rather than the current
   coarse identical lists.

## 4. Current working-tree state (branch `vh-03`)

- `M src/video_models/execution.py`: 5-line docstring-only addition (venv
  launcher PID-respawn caveat on per-PID sampling). No behavior change.
- Untracked VH-03 WIP (existence noted; reviewed only to header level for
  the readiness doc): `src/video_harness/leases.py`,
  `src/video_models/resident.py`, `tests/test_leases.py`,
  `tests/test_resident_worker.py`, `tools/vh03/jeveration_worker.py`,
  `tools/vh03/measure_stages.py`, `tools/vh03/residency_session.py`,
  `tools/vh03/vl_observe.py`.
- Nothing staged or committed; VH-03 has no results/acceptance record yet.

## 5. Verification run (focused short suites, project venv)

`.\venv\Scripts\python.exe -m pytest tests/test_model_registry.py
tests/test_registry_hardening.py tests/test_adapter_governance.py
tests/test_generate_cli.py tests/test_leases.py tests/test_resident_worker.py
-q --durations=10` → **74 passed, 0 failed** (receipt
`exe_9d97fc17bfb84582`). Slowest: `test_run_isolated_timeout_kills_tree`
6.70 s; `test_request_timeout_terminates` 4.52 s;
`test_startup_timeout` 3.46 s. No `long`/`model`/`integration` tests
selected. Fixture-only: no `VIDEO_ALLOW_GENERATIVE=1` set, no inference.

Environment note: the same selection run under the **system** Python fails
3 tests (`test_runs_assess_pass`, `test_runs_assess_blank_and_tamper`,
`test_runs_assess_npy_nan`) with `OverflowError` inside system
site-packages NumPy (`numpy/core/getlimits.py`, longdouble MachAr). Under
the project `venv` all 13 `test_generate_cli.py` tests pass. This is a
system-interpreter NumPy issue, not a repo regression — routine runs must
use `.\venv\Scripts\python.exe`.

VH-02 record-time battery (21 + 18 + 14 + 13 = 66) is therefore intact;
the +8 delta is the two uncommitted VH-03 test files.
