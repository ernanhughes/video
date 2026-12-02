# 11 — Reproducibility

Inputs retained: film spec (`tools/anime08/manifests/film_spec.json`), 7 shot
manifests + 2 revision originals, library catalogue (with hashes), promoted
assets, render reports (per shot), audio manifest + wav, film project, media
copies, final MP4.

- Rebuild command chain:
  `build_film.py` → `render_film.ps1` → `evaluate_film.py` →
  `generate_audio.py` → `assemble_film.py`.
- Deterministic parts: manifests, continuity checks, evaluator results,
  Blender renders (proven across stages), FFmpeg encode.
- Media reproducibility: re-running the same manifests reproduces shot media
  (deterministic engine); the final MP4 sha depends on audio + encode step and
  is reproducible given the retained wav.
- Environment dependencies: Blender 4.5.16 (pinned), FFmpeg 9.0.x, Windows SAPI
  voices (Zira/David), Python 3.13 venv. No network needed to rebuild.
- Historical productions untouched: ANIME-05/06/07 outputs and hashes remain.

Residual risk: SAPI voice availability on another Windows machine; documented
fallback is to regenerate narration or ship the retained wav.
