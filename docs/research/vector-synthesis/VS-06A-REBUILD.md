# VS-06A — Rebuild of the selected combined candidate

## 1. Method

Fresh clone of commit `ba79c7f`, clean working tree, canonical Windows host:

```powershell
git clone C:\Projects\video C:\Users\ernan\AppData\Local\Temp\opencode\vs06a-clean4
cd C:\Users\ernan\AppData\Local\Temp\opencode\vs06a-clean4
$env:PYTHONPATH = "$PWD\src"
C:\Projects\video\venv\Scripts\python.exe tools\vs06a\rebuild_clean.py
```

The rebuild regenerates:

1. V3 performance film from the retained VS-06 rigs/assets/motion code;
2. V5 combined film: V3 performance re-coverage + art/compositing + accepted
   audio.

It does **not** rerun the model. V6 is a retained candidate but is not the
selected combined film; its model proposal remains immutable input.

## 2. Result

| Check | Result |
|---|---|
| V1 accepted film | **PASS** `d8c3c40a…56216a` |
| V3 performance film | **PASS** `a0a8ab3c…d936` |
| V5 combined film | **PASS** `81e62616…1fb1dd` |
| Clean before build | true |
| Dirty after build | **none** |
| Wall time | **326.26 s** |

Report: `productions/awakening-vector-v1a/clean-rebuild.json`.

## 3. Determinism repairs

During VS-06A, V5 first failed clean rebuild because:

- the source-frame cache for v5 was stale relative to the updated V3 film;
- AAC re-encoding for the mux was not byte-stable.

Both were fixed:

- source caches are deleted before re-extraction;
- candidate mux copies the retained audio stream instead of re-encoding it;
- visual candidate video encodes use `-threads 1`.

After the repair, V5 rebuilds byte-identically with no dirty files.

## 4. What this proves / does not prove

Proves:

- the selected combined candidate is reproducible from retained source assets
  and code;
- no model inference is needed for the deterministic candidates;
- the retained V3/V5 media hashes are stable across a fresh clone.

Does not prove:

- clean rebuild of V2, V4 or V6 in this run (they are retained but not selected
  for the clean rebuild gate);
- cross-machine reproducibility;
- human-perceived quality;
- that V5 is the best candidate.

## 5. Regression

- Full suite: **445 passed**.
- `VideoProject` validation for V6: **OK**.
- All candidate probes: ~30.0 s, audio present.
