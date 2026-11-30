# 11 — Reproducibility Report (E09)

## Deterministic (byte-identical replays demonstrated)

- B renders: B1M beauty frames byte-identical to B1 (matte pass added without
  touching beauty: mp4 sha `dce71189…` both runs); ANIME-02 baseline MP4
  reproduced across stages (`0f4cbea3…`); ANIME-03 track/anim/MP4 bit-identical.
- Manifests: all validated JSON, sha-recorded in run reports; R-set
  regenerable via `make_revisions.py`.

## Statistical (seeded, retained, not byte-claimed)

- A/C candidates: model id + full params + seed + prompt + mp4 sha in
  `run.json` / record JSON next to every output. Same seed + same code +
  same box reproduces statistically (diffusion schedulers deterministic
  given seed; GPU nondeterminism unquantified — reported, not assumed away).
- Resampled anims: pure-Python slerp, deterministic (sha `80f74891…`).

## Not reproducible by design

- VLM judgments (temperature 0 but unseeded sampling stack; treat as advisory).
- Human inspection (single rater = me; PENDING independent raters).

## Retained for every candidate

Prompt/params/seed, model id + file sizes, input hashes (manifest/video/mask),
output mp4 + sha, wall/load/gen seconds, peak VRAM, contact sheet or frame
strip, eval JSON. Nothing generated in this stage lacks provenance.
