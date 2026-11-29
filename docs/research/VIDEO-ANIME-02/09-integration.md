# 09 — VideoProject Integration Evidence (E04)

Rendered Blender clips enter the existing studio as ordinary `video` layers. No IR change, no new layer kind, no renderer change.

## Procedure (inline script, see run log)

1. Copied `.tools/anime02/baseline/shot-baseline.mp4` → `.tools/anime02/integration/shot-baseline.mp4`.
2. Built `VideoProject {title: ANIME-02 integration, scene cafe-enter 2.0 s, layer shot-baseline kind=video source=shot-baseline.mp4, metadata {cinematic_shot_id: shot-baseline, sidecar_manifest: shot_baseline.json}}`.
3. `validate_project(..., probe_assets=True)` → **OK, zero issues** (ffprobe confirmed video stream + sufficient duration).
4. `render_project(..., renderer='ffmpeg')` → `final.mp4`, 2.0 s duration. Existing FFmpeg path byte-for-byte intact.

## Traceability

Sidecar → clip → project linkage is `manifest.shot_id` → `run_report.mp4/mp4_sha256` → `layer.metadata.cinematic_shot_id`. The `.blend` scene never enters the project; only the produced clip and the manifest id do. This is the sidecar-reference pattern from ANIME-01 `04-architecture.md`, now demonstrated rather than proposed.
