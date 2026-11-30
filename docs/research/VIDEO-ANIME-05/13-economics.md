# 13 — Economics Report (measured where stated, projected where marked)

$0 out-of-pocket everywhere (no services, no quotas, no paid checkpoints).

## Measured one-time costs

| Item | Size / time |
| ---- | ----------- |
| Blender 4.5.16 portable | 887 MB disk, ~10 min setup (ANIME-02) |
| Wan2.1-T2V-1.3B-Diffusers | ~17 GB download |
| Wan2.1-VACE-1.3B-diffusers | ~17.7 GB |
| SD1.5 (+AnimateDiff 3.1 GB) | ~33 GB incl. full repo (prunable) |
| Qwen2.5-VL-3B + torchvision | ~7 GB + 0.8 GB |

## Measured per-shot costs (RTX 2060 12 GB)

| Method | Time | Peak VRAM | Notes |
| ------ | ---- | --------- | ----- |
| B render (72–96f EEVEE) | 25–60 s | ~2–5 GB | deterministic |
| B revision (manifest edit + render) | min human + ~30 s | same | locality: affected shots only |
| SD1.5 image (8 steps / 25 steps) | 3.5 s / ~6 s | ~5 GB | 200 candidates ≈ 12 min |
| AnimateDiff 24f/20 steps | ~2 min | 8.8 GB | |
| Wan T2V 49f/20 steps (fp16 recipe) | ~20–40 min est. | 11.7 GB | abandoned: throughput |
| Wan VACE 49f/20 steps | ~15–25 min | 9.5 GB | C1-S1 21 min, C2-S1 ~13 min |
| Wan VACE 65f/20 steps | ~26–39 min | 9.7 GB | C1-S2 26 min, C1-S3 39 min |
| VLM score (per candidate) | ~1–2 min | ~7 GB | sequential after gen |

## Amortization model (not a promise)

Setup (~60 GB downloads, one-time) + library (B assets: minutes) vs per-shot:
B ≈ $0 + 30 s; C ≈ $0 + 20 min; A ≈ $0 + 2 min (but unusable output).
Per the ANIME-01 2× rule (B≈30 s → budget 60 s): A passes on speed, C fails
(~40× over). C fails the historical target but is retained for the quality
finding — per the frozen protocol both facts are reported, not traded off.
