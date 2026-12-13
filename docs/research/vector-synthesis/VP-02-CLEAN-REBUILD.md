# VP-02 — Clean rebuild

## 1. Scope

Two levels are reported separately:

1. **Recomposition** of the selected corrected film from retained corrected
   shots through the canonical VideoProject/FFmpeg path.
2. **Vector rerender** of the two selected corrected shots (s11 insert and s12
   fridge) from retained actor/environment/prop assets.

No model regeneration is involved.

## 2. Result

- Recomposition: **BYTE_IDENTICAL** to `film-corrected.mp4`.
- s11 vector rerender: **CONTENT_IDENTICAL**, SSIM 1.0; byte-identical **no**.
- s12 vector rerender: **CONTENT_IDENTICAL**, SSIM 1.0; byte-identical **no**.
- Source PNGs for the insert are identical across two renders.
- Compiler panel animatic rebuild: **BYTE_IDENTICAL**.

`clean-rebuild.json` status: **PARTIAL** with explicit qualification.
`reproducibility.json` records the separate verdicts.

## 3. Why the shot rerenders differ

The decoded video is SSIM 1.0. The source PNGs are identical. The shot MP4s are
video-only intermediates; the difference is encoder/container output, not pose,
timing, dialogue or object state. The final film audio is mixed from retained
per-shot WAVs.

## 4. Commands

```powershell
cd C:\Projects\video
$env:PYTHONPATH = "src"
.\venv\Scripts\python.exe tools\vp02\build_film.py --variant corrected --only s11,s12
.\venv\Scripts\python.exe tools\vp02\rebuild_check.py
.\venv\Scripts\python.exe tools\vp02\build_reproducibility.py
```

## 5. What is not claimed

- Full vector rerender of all 12 shots.
- Model regeneration.
- Source-to-film reconstruction from the book.
- Byte-identical selected shot MP4s.
- Human assessment.
