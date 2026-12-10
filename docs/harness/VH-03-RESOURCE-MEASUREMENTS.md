# VH-03 — Resource measurements (RTX 2060 12 GB)

Method: per-run wall clock + 1 s total-GPU sampling (nvidia-smi) with
pre-run baseline; framework counters (torch.cuda) where the process owns
its tensors; host memory via Win32 API (no new dependencies).
Per-process GPU attribution is unavailable on this WDDM driver — totals
are upper bounds including all system users, recorded as such.

## WP-A answer: load vs inference (Jeveration, synchronized CUDA)

Cold one-shot t2i, end-to-end 76.7 s:

| Stage | Time |
|---|---|
| process startup + imports | 1.7 s |
| pipeline import | 1.4 s |
| construct + checkpoint read + device transfer | **34.9 s** |
| synchronized inference | **38.6 s** |
| serialize | 0.05 s |

Load ≈ inference ≈ 35–40 s each. Neither dominates 10:1 — both matter.
Framework memory: 14.3 GB allocated after load, +8 MB after inference
(max 14.5 GB). Host RAM consumed during load: ~5.3 GB (checkpoint staging).
Note: framework-allocated (14.3 GB) exceeds the board-total peak (~11.9 GB)
seen by nvidia-smi — the two instruments disagree; both recorded, neither
treated as ground truth for attribution. Process-isolated measurement on
this driver remains an open instrumentation gap.

Consequence: a persistent resident saves the ~38 s load per image (~45%
at current inference cost), not 6×. Batching 60 images: cold ≈ 82 min,
warm ≈ 46 min. Inference cost dominates and must fall separately
(keyframes + deterministic animation, or smaller/faster models).

## VLM observation costs (Qwen2.5-VL-3B, bf16, one-shot)

| Operation | Wall | Peak total GPU |
|---|---|---|
| 8 eval observations | 22–36 s each (first 109 s incl. contention) | ~8.8 GB from ~1 GB baseline |
| dense-style long output | n/a | — |

The 7 GB evaluator loads in ~15–20 s and infers in ~10 s — roughly 2–3×
cheaper per call than Jeveration. Sequential generate→evaluate loops are
practical without co-residency.

## Persistent residency (WP-C, wp-c-01 + wp-c-02)

12 sequential warm inferences across two worker lifetimes: zero output
drift (persistent repeat digest == one-shot JEV-01 digest, byte-identical),
memory stable 15.4–15.7 GB allocated (no leak), per-request 39–52 s vs
60–116 s cold, load 37–41 s once. Clean shutdown + verified release both
sessions. Warm output is equivalent output — no silent behavior change.

## Multi-model sequencing cost (measured pattern)

Generate 4 (cold, ~65–90 s each) → evict (verified) → observe 4 (~30 s
each) → rank (free). Dominant cost remains generation; evaluation adds
~25%. Eviction checks are seconds, not minutes.

## Open instrumentation gaps

Per-process GPU attribution; load/inference split inside one-shot dense
(675 s unexplained beyond task count); framework-vs-board total
discrepancy; host peak (working-set sampled, not peak-reserved).
