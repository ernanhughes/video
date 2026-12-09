# VH-02 — Resource profile (RTX 2060 12 GB, i9-12900KF, 128 GB RAM)

Method: per-run wall clock + 1 s total-GPU sampling (nvidia-smi) with
pre-run baseline; per-PID accounting unavailable on this WDDM driver, so
totals are upper bounds including all system users — documented per receipt,
never attributed to the process alone. Baselines observed 863–1487 MiB
(system compositors + resident apps).

## Measurements (all cold loads; every image pays full load)

| Task | Walls observed | Peak total GPU |
|---|---|---|
| text_to_image (8 runs) | 60–116 s (first cold 116 s, later 60–89 s) | ~11.9 GB from ~0.9–1.4 GB baseline |
| style anime (1) | 127 s | ~12.0 GB |
| edge hed from photo (1) | 151 s | ~12.0 GB |
| depth from photo (1) | 110 s | ~11.9 GB |
| dense seg+depth+normal (1) | 675 s | ~12.0 GB |

Single inference retains ~10.5 GB of the 12 GB budget. Two resident models
are not plausible without eviction; the subprocess-per-image pattern is
correct but wasteful (full reload per image).

## What was NOT measured

Load vs inference split (single forward pass per CLI; unobservable);
per-process GPU attribution (driver limitation); host peak (no psutil —
recorded unknown); warm/resident performance (no persistent process exists).

## Consequences for VH-03

1. VRAM budget must assume one ~11 GB resident at a time on this machine.
2. A persistent Jeveration process is justified iff it removes most of the
   60–150 s reload per image — measure, don't assume.
3. Scheduling is eviction-based, not packing-based: exactly one large model
   resident, explicit load/unload with verified GPU release between.
4. The `video generate` calculator (VH-03): 240 keyframe inferences × ~90 s
   ≈ 6 h per 30 s film at current cold-load cost — keyframes + deterministic
   animation are load-bearing, not optional.
