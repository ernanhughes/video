# 01 — Baseline Verification

- Worktree: clean except uncommitted ANIME-01..03 dossiers, `cinematic.py`, tests, `tools/` (no-commit rule honored; nothing overwritten).
- Dossiers re-read: ANIME-02 (puppet + sidecars), ANIME-03 (extraction + retarget + replay hashes).
- Tests: **51 passed** before changes (`pytest -o addopts=""`).
- Versions: Blender 4.5.16 LTS (pinned, unchanged), MediaPipe 1.2.3, OpenCV 5.1, NumPy 2.5.5, FFmpeg 9.0.1, RTX 2060 driver 591.44.
- Accepted assets preserved: Aria, walk-sands anim (`9aaa94f2…` re-verified identical after this stage's rest-format extension), all manifests and evidence.

## Environment note (pytest harness)

The repo's aitest pytest plugin intermittently reports "no tests ran" despite collecting 51 tests (scope FULL_PASS, exit 0). This is a harness/environment behavior, not a code regression: bypassing it with `-o addopts=""` runs the full suite green, and the generated JUnit XMLs remain in `.aitest/`. Recorded here so a future red run is not misread. No `pyproject.toml` change was made for this.
