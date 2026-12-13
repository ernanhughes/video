# VS-08 — Clean-workspace rebuild

## 1. Method

Fresh clone of commit `7391646` (clean tree):

```powershell
git clone C:\Projects\video C:\Users\ernan\AppData\Local\Temp\opencode\vs08-clean
cd C:\Users\ernan\AppData\Local\Temp\opencode\vs08-clean
$env:PYTHONPATH = "$PWD\src"
C:\Projects\video\venv\Scripts\python.exe tools\vs08\rebuild_clean.py
```

The rebuild uses retained H4 Blender RGB/depth/mask, vector actors/terminal,
audio, and the VS-08 corrections (foot shadows + desk-front mask). It does not
rerun Blender and does not call a model.

## 2. Result

| Check | Result |
|---|---|
| Corrected film SHA-256 | **PASS** `424654a4…b0285b` |
| Clean before build | true |
| Dirty after build | only `corrections.json` wall-time field |
| Verdict | **PASS** |

Report: `productions/awakening-hybrid-v2/clean-rebuild.json`.

## 3. What this proves

- the corrected film is reproducible from retained sources and corrections;
- no manual frame cache or model inference is required;
- correction B/C scope is deterministic.

## 4. What this does not prove

- Blender source-to-RGB rerender (plates retained);
- full source-to-film rebuild from the `.blend`;
- cross-machine reproducibility;
- artistic quality.

## 5. Regression

- Full suite: **461 passed**.
- Corrected `VideoProject` validates.
- Original H4 remains immutable.
