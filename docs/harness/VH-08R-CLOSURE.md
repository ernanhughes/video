# VH-08R — Closure verification (recorded 2026-12-10)

Source commit at verification time: `0e4c68e435457c593f62d2458cc7c08465e77ae7`
(branch `vh-08r-reliability`). Machine: Windows, Python 3.13.15, canonical
venv recreated at `venv/` (NumPy 2.5.5, OpenCV 5.1.0, Pydantic 2.13.4,
Typer 0.27.1). Evidence artifacts: `docs/harness/vh08r-closure/`.

## Gate 1 — regression suite in the canonical environment

Root cause of the previously reported 4 failures and 3 skipped/collection
errors: the machine-wide Python 3.13 had an incompatible NumPy 1.x build
(`numpy.core.getlimits` `OverflowError` on `longdouble`), so every
NumPy/OpenCV-dependent test failed or was skipped. The canonical `venv/`
referenced by execution receipts did not exist.

Action: recreated `venv/` and installed NumPy ≥2.1 (2.5.5), OpenCV 5.1.0,
Pillow, Pydantic, Typer, pytest.

Command:

```powershell
.\venv\Scripts\python.exe -m pytest tests/ -o addopts="" -q
```

Result: **321 passed, 0 failed, 0 skipped** in 48.46 s. This includes the
three files that previously failed collection (`test_anime06`,
`test_emblem_tools`, `test_visibility`) and the four previously failing
tests. No test was excluded. Summary retained in
`docs/harness/vh08r-closure/pytest-summary.txt`.

## Gate 2 — orphaned GPU lock recovery

The lock now uses native OS file locking (`msvcrt.locking` on Windows,
`fcntl.flock` on POSIX), which the kernel releases when the holder dies —
no stale lock file can deadlock successors.

Executable evidence:
`tests/test_leases.py::test_orphan_lock_recovered_after_holder_termination`
spawns a real process that acquires the lock, kills it abruptly, then
acquires successfully within the timeout. Result: PASS. Live-holder
contention (must time out, not enter the critical section) is also covered
by `test_live_holder_blocks_acquisition`. All 9 lease tests PASS.

## Gate 3 — simultaneous Arena updates

`ArenaStore.update()` now holds the interprocess lock across
load-check-write, so concurrent updaters serialize.

Executable evidence:
`tests/test_arena.py::test_simultaneous_arena_updates_only_one_succeeds`
starts two real processes against the same revision. Exactly one succeeds;
the other receives `concurrent modification`; the stored record contains
only the winner and revision advances by exactly one. Result: PASS.
(Found and fixed an off-by-one: `update()` previously bumped the revision
twice.)

## Gate 4 — interrupted publication cannot expose incomplete artifacts

`publish_outputs()` validates every source and destination before moving
anything, rolls back already-moved files if any move or the marker write
fails, and writes an atomic `.publish.complete` manifest last.
`publication_complete()` / `publication_manifest()` are the consumer gate.

Executable evidence:
`tests/test_execution.py::test_incomplete_publication_not_visible_to_consumer`
models a process killed after moving only one of two files: the file is on
disk but `publication_complete()` is False and the manifest is None, so the
set is not consumable. `test_publish_partial_move_rolls_back` and
`test_publish_marker_write_rolls_back` prove rollback. All 9 publication
tests PASS.

## Gate 5 — resumable generation binds full execution configuration

Reuse now requires all of: same generator/model id, same request
fingerprint (prompt, seed, conditioning), the artifact file still present,
and its digest still matching. Digest alone is insufficient.

Executable evidence: five tests in `tests/test_candidates_cli.py`
(`test_reuse_true_when_full_configuration_matches`,
`…_when_model_differs`, `…_when_request_fingerprint_differs`,
`…_when_seed_or_conditioning_differs`,
`…_when_artifact_missing_or_altered`). All PASS.

## Gate 6 — clean-workspace replay and rebuild of The Awakening

Method: exported only tracked files at `0e4c68e` with `git archive` into a
fresh temporary directory (723 files, **no `build/`**, no local artifacts);
Blender toolchain provisioned via a junction to the machine-level portable
install (environment prerequisite, not a retained artifact).

### Defect found and repaired during this gate

The committed `v2/project.json` referenced `assets/walk-s3.mp4`, but the
global `*.mp4` ignore rule had kept that file out of the repository even
though `v2/build-manifest.json` records its digest. A clean checkout could
therefore not replay the production — exactly the BUG-09 failure class.

Repair (commit `0e4c68e`): retain the 139 KB production asset and add the
ignore exception `!productions/**/assets/*.mp4`. Digest verified:
`0f4cbea3b8100b0e2274f98b9d89117b0f7bd1d432b7e91093756d6434063d96` matches
the committed build manifest.

### Replay (retained assets only)

```powershell
python -m video_cli.main validate productions/awakening-v1/v2/project.json   # OK
python -m video_cli.main render   productions/awakening-v1/v2/project.json -o replay-film.mp4
```

Result: 30.00 s, 1280×720, 30 fps, video + audio, 812,400 bytes,
sha256 `b6ab67c4a1a55f30f8386c3fa57a9847a40405830dd8a55e2bdae937796b59f5`.

### Rebuild (deterministic dependencies from committed sources)

```powershell
python tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_baseline.json --work build/vh07/level1
python tools/vh08/assemble_v2.py
```

- Blender: return code 0, 48 frames, 11.2 s, peak GPU 4,242 MiB.
- Rebuilt walk clip: 139,308 bytes, sha256 `0f4cbea3…` — **byte-identical**
  to the retained asset.
- Rebuilt `v2/project.json`: sha256 `aead1a0b3dada1f946b91cc95fec1055…` —
  identical to the committed file.
- Rebuilt `v2/build-manifest.json`: sha256 `0ab6fc0c4082c7bed3191d7bdd9f7f…`
  — identical to the committed file.
- Rendered rebuilt production: 30.00 s, 1280×720, 30 fps, 812,400 bytes,
  sha256 `b6ab67c4…` — **byte-identical to the replay film**.

Reproducibility level demonstrated: **REPLAY** (clean checkout, retained
assets) and **REBUILD** (deterministic Blender/PIL/FFmpeg assets regenerated
from committed sources, all outputs byte-identical).

## Summary

| Gate | Result |
|---|---|
| 1. Canonical-env regression | 321 passed, 0 failed, 0 skipped |
| 2. Orphan lock recovery | PASS (real process kill) |
| 3. Concurrent Arena updates | PASS (real processes, one winner) |
| 4. Interrupted publication | PASS (consumer gate + rollback) |
| 5. Resume configuration binding | PASS (5 tests) |
| 6. Clean replay + rebuild | PASS (byte-identical outputs) |
| 7. Recorded SHA / commands / artifacts | this document + `vh08r-closure/` |

Remaining limitations: the canonical venv is a local environment
prerequisite and remains git-ignored; Blender and FFmpeg remain
machine-level prerequisites. No generative inference was used or claimed.
Continuity/identity remain unqualified as recorded in VH-08.
