# VS-07 — Clean-workspace rebuild

## 1. Method

Fresh clone of commit `ec6d425` (clean tree), canonical host:

```powershell
git clone C:\Projects\video C:\Users\ernan\AppData\Local\Temp\opencode\vs07-clean
cd C:\Users\ernan\AppData\Local\Temp\opencode\vs07-clean
$env:PYTHONPATH = "$PWD\src"
C:\Projects\video\venv\Scripts\python.exe tools\vs07\rebuild_clean.py
```

The rebuild uses the retained Blender RGB/depth/mask and `.blend`, the vector
actors/terminal/audio and the VS-07 compositor. It does not run Blender and does
not run any model.

## 2. Result

| Check | Result |
|---|---|
| H4 film SHA-256 | **PASS** `29419981…30dd6c` |
| Blender RGB SHA-256 | **PASS** `bd133f28…7138bd` |
| Clean before build | true |
| Dirty after build | **none** |
| Wall time | **542.11 s** |

Report: `productions/awakening-hybrid-v1/clean-rebuild.json`.

## 3. What this proves

- the complete hybrid film can be recomposed from retained vector, Blender and
  audio inputs;
- no frame cache or manual operation is required;
- no model inference is required for deterministic rebuild;
- the selected H4 film is byte-identical.

## 4. What this does not prove

- rebuilding H2/H3 in this run (they are retained short experiments);
- rebuilding the Blender scene from Python (the RGB/depth/mask are retained
  inputs; the `.blend` and builder are retained for provenance);
- cross-machine reproducibility;
- artistic quality.

## 5. Regression

- Full suite: **453 passed**.
- H4 project validates.
- Media probe: 30.000 s, 1280×720, 30 fps, audio.
