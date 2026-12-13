# VP-01 — Clean rebuild

## 1. Scope

The clean rebuild is a **full vector rerender from retained source assets**:
actors, corridor, dialogue WAVs, timeline and camera/shadow configuration. It
does not regenerate model output and does not run new inference.

## 2. What is rebuilt

- All 11 shots from the retained SVG actor rigs and corridor stage.
- The 82-second film through the canonical VideoProject/FFmpeg renderer.
- The audio mix from retained dialogue WAVs and procedural room tone/footsteps.

## 3. What is not rebuilt

- The model director call is not re-executed; the retained proposal is used.
- The diagnostic transfer call is not re-executed; the retained response is used.
- The source book is not re-fetched; the pinned excerpt is retained.
- The Awakening regression film is not re-rendered; its SHA-256 is checked.

## 4. Commands

```powershell
cd C:\Projects\video
$env:PYTHONPATH = "src"
.\venv\Scripts\python.exe tools\vp01\build_film.py --variant rebuild
.\venv\Scripts\python.exe tools\vp01\rebuild_check.py
```

## 5. Result

**PASS — byte-for-byte reproduction.**

| Check | Result |
|---|---|
| Rebuild wall time | 1,380.7 s (23.0 min) |
| Rebuild film | `film-rebuild.mp4` |
| Rebuild SHA-256 | `7ce83c0c…b67b95` |
| Selected corrected SHA-256 | `7ce83c0c…b67b95` |
| Same SHA-256 | **yes** |
| Same byte size | **yes** (3,640,941 bytes) |
| Same duration | **yes** (82.0 s) |
| Corrected shots | 11 |
| Rebuild shots | 11 |
| All shot hashes identical | **yes** |
| Environment/actor asset digests | **yes** |

The full comparison is retained in `productions/vp-01/clean-rebuild.json`.
The rebuild is a genuine vector rerender, not a copy of the selected film.

## 6. Reproducibility distinction

This is stronger than replay and stronger than recomposition from retained
shots, because it re-renders every frame from the SVG stage. It is weaker than
source-to-film reconstruction from the book, because the narrative adaptation
and model direction are retained rather than regenerated.

## 7. Awakening regression

The permanent Awakening corrected film is unchanged:

`productions/awakening-hybrid-v2/film-corrected.mp4`  
SHA-256 `424654a4…b0285b`.

VP-01 did not rerender or modify it.
