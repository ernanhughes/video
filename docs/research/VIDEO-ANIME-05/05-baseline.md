# 05 — Structured Baseline Evidence (E01: B0 + B1)

## B0 — engineering baseline (frozen, unchanged)

ANIME-04 acceptance renders, pinned by copy (byte-identical manifests):
`tools/anime05/manifests/shot_b0_w{1,2,3}.json` (ids still shot-w1/2/3-establish/pickup/release).
Frozen output hashes: W1 mp4 `148dfa9e…`, W2 `c557ace2…`, W3 `c420b073…`.

## B1 — deterministic presentation pass (this stage)

Same geometry, rig, motion, cameras, narrative. Only: warm-day lighting preset
(sun 3.5, fill 150, world (0.70,0.68,0.72)) + EEVEE samples 16→32. Authoring effort:
~10 min (preset values only, no asset edits).

| Shot | Frames | Render | MP4 sha | Δ vs B0 |
| ---- | ------ | ------ | ------- | ------- |
| b1w1 establish | 72 | 35.9 s | `dce71189…` | lighting/samples only |
| b1w2 pickup | 96 | 39.0 s | `d9eb52b9…` | same |
| b1w3 release | 72 | 30.7 s | `5af2e57c…` | same |

B0 f30 vs B1 f30 (W2): PSNR 37.9 dB — small, global, deterministic shift
(warmer key, cleaner shadows). Identity, motion, staging pixel-stable by
construction (same scene graph, same seeds — Blender has no RNG here).

## Reading

B1 does not change the artistic ceiling: it is the same prototype with better
light. The gap B1→"convincing anime" is the quantity Arm C must close while
preserving everything B1 keeps fixed. B0 remains the engineering reference;
B1 is the finishing base for C.
