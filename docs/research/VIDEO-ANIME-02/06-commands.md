# 06 — Reproducible Execution Commands

Run from `C:\Projects\video` (PowerShell). Blender path is the pinned portable install (see `02-blender-record.md`).

```powershell
# 0. Baseline: existing suite (26 tests before ANIME-02)
.\.venv\Scripts\python.exe -m pytest -q

# 1. Validate sidecar manifests (no Blender needed)
.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from video_runtime.cinematic import load_manifest; from pathlib import Path; [print(load_manifest(p).id,'OK') for p in Path('tools/anime02/manifests').glob('*.json')]"

# 2. Render each shot (validates manifest, headless Blender, FFmpeg encode, contact sheet, report)
.\.venv\Scripts\python.exe tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_baseline.json --work .tools/anime02/baseline
.\.venv\Scripts\python.exe tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_camera2.json  --work .tools/anime02/camera2
.\.venv\Scripts\python.exe tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_winter.json   --work .tools/anime02/winter
.\.venv\Scripts\python.exe tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_street.json --work .tools/anime02/street

# 3. New + full test suite (35 tests)
.\.venv\Scripts\python.exe -m pytest -q

# 4. E04 integration (validate + render through existing paths)
#    see 09-integration.md for the exact inline script.

# 5. E05 replay determinism (pixel comparison via FFmpeg PSNR)
.\.venv\Scripts\python.exe tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_baseline.json --work .tools/anime02/replay
```

Direct Blender equivalent (after `run_shot.py` validation):
```powershell
.\.tools\blender-4.5.16-windows-x64\blender.exe --background --python-exit-code 1 --python tools/anime02/puppet.py -- --manifest <abs manifest> --frames-out <abs frames dir>
```
Paths must be absolute: Blender resolves relative render paths against its own CWD, not the caller's (first-run frames landed in `C:\.tools` because of this; fixed in `run_shot.py` by resolving paths).
