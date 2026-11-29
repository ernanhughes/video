# 08 — Economics Report (E08)

Measured on RTX 2060 12 GB / i9-12900KF / 131 GB RAM. $0 out-of-pocket everywhere.

| Step | Wall time | Peak VRAM (system) | Notes |
| ---- | --------- | ------------------ | ----- |
| Extraction (193 frames) | 20.7 s (~0.1 s/frame CPU) | n/a (CPU) | one-time per source window |
| Retarget (72 frames) | <2 s | n/a (CPU) | pure function |
| Blender render per 72f shot | 13.7–15.0 s | ~3.9–4.1 GB used (~+0.9 GB over idle) | EEVEE 16sp 720p |
| FFmpeg encode + contact sheet | <1 s | negligible | — |
| Full 4-shot campaign | ~60 s render | — | marginal cost per new shot ≈ 15 s |

Running total footprint: models 9.4 MB, source video 8 MB, tracks <2 MB, anims <1 MB, frames ~60 MB/shot (gitignored). No cloud, no quota, no per-minute meter.
