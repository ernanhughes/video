# Throughput findings (2026-11-29): why video diffusion can't be the workhorse

## Wan2.1-T2V-1.3B on RTX 2060 12 GB, measured

| Config | 17f cost | 49f observed | Bottleneck |
| ------ | -------- | ------------ | ---------- |
| bf16 + model CPU offload | 35–75 s/step | ~2300 s/step (killed; ~13 h/shot projected) | offload churn + no sm_75 tensor path |
| fp16, transformer pinned to CUDA, T5 on CPU | 4 s/step + **~550 s fixed cost** | ext. ~4 min/shot + amortized fixed | fixed cost dominates short runs |

The 550 s fixed cost (load + fp16 cast + T5-XXL CPU encode of one short
prompt) exceeds 100+ denoise steps. Per-process batching amortizes it, but
a single clip still costs minutes and a 200-candidate sweep is infeasible.

## Conclusion (user decision, adopted)

Iteration speed beats single-shot quality. The production loop is:

1. **Fast candidates**: SD1.5 txt2img at ~seconds/image (200 images ≈ 10 min).
2. **Rank**: deterministic proxies + VLM + human.
3. **Refine winners**: img2img (seconds), repeat.
4. **Assemble**: best frames → motion (Blender/AnimateDiff/fast video).
5. **Slow finishing only for selected shots** (Wan batched in-process, T5 embeddings cached).

Wan status: VRAM-QUALIFIED (fits 12 GB), THROUGHPUT-BLOCKED as an
iteration engine, DEFERRED to finishing duty. No further Wan runs until the
fast loop is producing winners worth finishing.
