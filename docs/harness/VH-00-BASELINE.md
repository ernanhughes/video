# VH-00 — Baseline (recorded 2026-12-09)

Branch: `vh-00-01` (from `main` @ `dbaa3a7`). Working tree at record time:
clean except the two untracked VH-00-era additions (`PROJECT_HANDOFF.md`,
`video.cmd` — both pre-existing, unrelated to the harness).

## Environment

- Windows 11, Python 3.13.15 (`venv`), `pip install -e .` (ernan-video 0.1.0)
- Key deps: pydantic 2.13.4, typer 0.27.1, pytest 8.4.2, numpy 2.5.5,
  opencv-contrib 5.1.0.95, torch 2.14.1+cu126, imageio 2.38.2
- ffmpeg 9.0.1-full, ffprobe present; node v25.8.2, npm 11.21.1
- GPU: NVIDIA GeForce RTX 2060, 12288 MiB, driver 591.44
- Jeveration venv: Python 3.13.15, torch 2.7.1+cu128, `torch.cuda.is_available() == True`

## Test baseline

Full suite, `python -m pytest -q` (foreground-equivalent; run captured to
`build/vh00/pytest-baseline.txt`, gitignored):

- **119 passed in 24.83 s.** Zero failures, zero skips.
- Slowest: `test_infographic.py::test_schedule_exact_and_monotonic[config-a.json]`
  4.60 s; `test_showcase.py::test_showcase_generates_validates_and_renders` 3.59 s;
  `test_anime02.py::test_blender_failure_propagates` 2.95 s.
- Note: `test_showcase` renders end-to-end inside the suite (ffmpeg path).

## Showcase render (available supported renderer: ffmpeg)

- `video validate examples/showcase/video.json` → `OK` (exit 0).
- `video render … -o build/vh00/showcase-ffmpeg.mp4 --renderer ffmpeg` →
  `Rendered build\vh00\showcase-ffmpeg.mp4 with ffmpeg (15.70s)` (exit 0).
- Probe (ffprobe): 1280×720, 30 fps, video + audio streams,
  duration 15.700 s, 1 496 997 bytes. Output exists on disk — render
  reported successful only on this evidence.

## Pre-existing modifications preserved

No tracked files were modified by the baseline. The harness branch adds
only new files (see `VH-01-RESULTS.md`).
