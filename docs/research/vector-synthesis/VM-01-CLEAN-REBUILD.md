# VM-01 — Clean rebuild

## 1. Scope

The clean rebuild re-renders the selected new clips from retained vector assets
and recomposes the revised film from retained shots. It does not regenerate
model output and does not run inference.

## 2. Result

`productions/vm-01/clean-rebuild.json` reports **PASS**.

| Artifact | Byte-identical |
|---|---|
| `clips/corridor-ots.mp4` | **yes** |
| `clips/corridor-restaged-s8.mp4` | **yes** |
| `clips/corridor-facial-growing_unease.mp4` | **yes** |
| `film-revised.mp4` | **yes** |

Rebuild wall time: **289.53 s**.

The selected clips and revised film were copied to
`productions/vm-01/candidates/pass1/` before the rebuild and compared
afterwards.

## 3. Retreat exception

The Awakening retreat experiment was rebuilt separately:

- rebuild wall time: 58.29 s;
- byte-identical: **no**;
- decoded-frame SSIM: **0.9984**;
- PCM audio: **identical**;
- status: **CONTENT_EQUIVALENT**.

The source PNGs rendered at 0.2 s, 0.5 s, 0.9 s and 2.0 s are byte-identical
across two renders (`retreat-diff.json`). The clip difference is therefore
encoder/container output, not pose or timing. Both passes are retained in
`candidates/retreat-pass1/` and `clips/`.

## 3a. Reproducibility classification

`reproducibility.json` keeps the verdicts separate:

| Artifact | Verdict |
|---|---|
| `film-revised.mp4` | **BYTE_IDENTICAL** |
| `clips/corridor-ots.mp4` | **BYTE_IDENTICAL** |
| `clips/corridor-restaged-s8.mp4` | **BYTE_IDENTICAL** |
| `clips/corridor-facial-growing_unease.mp4` | **BYTE_IDENTICAL** |
| `clips/awakening-retreat-revised.mp4` | **CONTENT_EQUIVALENT** (SSIM 0.9984) |
| VP-01 panel animatic | **BYTE_IDENTICAL** |
| VP-01 and Awakening baselines | **UNCHANGED** |

## 4. Compiler panel rebuild

The repaired 17-scene panel animatic was rebuilt separately:

- `productions/vp-01/compiled/film-panel-rebuild.mp4`;
- byte-identical to `film-panel.mp4`;
- rebuild wall time: 15.51 s.

## 5. Commands

```powershell
cd C:\Projects\video
$env:PYTHONPATH = "src"
.\venv\Scripts\python.exe tools\vm01\build_corridor_clips.py
.\venv\Scripts\python.exe tools\vm01\rebuild_check.py
.\venv\Scripts\python.exe tools\vm01\build_shadow.py
.\venv\Scripts\python.exe tools\vm01\build_retreat.py
```

## 6. What is not claimed

- Model regeneration.
- Source-to-film reconstruction from the book.
- A byte-identical rebuild of the retreat clip.
- A clean rebuild of the rejected shoulder-gusset candidates.
- Human assessment.
