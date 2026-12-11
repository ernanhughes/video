# VS-02R — Resource profile

Recorded before/at smoke test. Numbers are measurements from this machine,
not vendor claims.

## 1. Model footprint

| Item | Value |
|---|---|
| Parameters | 3,336,106,240 BF16 |
| Activated parameters | ~0.5B (vendor claim) |
| Reported weight storage | 6,680,375,917 bytes (~6.68 GB) |
| Input path | 2048×2048 global |
| Runtime | Transformers 4.46.3 / torch 2.6.0+cu124 |

Activated parameters are not peak VRAM: full weights must be resident plus
vision encoder activations, KV cache and decoded token buffers.

## 2. Machine budget

| Resource | Available |
|---|---|
| GPU | RTX 2060 12,288 MiB |
| WSL RAM | 62 GiB |
| Host RAM | 128 GB |
| WSL disk | 896 GiB free |
| CUDA | 12.4 wheels; driver 591.44 |

## 3. Numeric compatibility

- GPU compute capability 7.5 (Turing).
- `torch.cuda.is_bf16_supported()` reports `True` in this stack.
- Native BF16 tensor-core throughput is not expected on Turing; BF16 may be
  emulated or slower. This is a performance risk, not yet a correctness
  conclusion.
- FP16 fallback is not assumed safe; the model code uses bfloat16 in image
  tensors and autocast. Any fallback requires a reviewed local patch and
  numerical validation.

## 4. Exclusivity

Jeveration can occupy most of the 12 GB. The model must run alone under the
existing GPU lease. No simultaneous residency is permitted.

## 5. Numeric probe (before model load)

- torch reports cuda.is_bf16_supported() == True;
- a 256x256 BF16 matrix multiply on the RTX 2060 returns BF16 output;
- a 128x128 FP16 matrix multiply also returns FP16 output.

This proves basic dtype execution, not full-model numerical stability. The
smoke test is the authority.

## 6. Measured smoke results

All four conversions used BF16 on the RTX 2060 under the exclusive lease.
No OOM occurred; no FP16 fallback was needed.

| Run | Load s | Infer s | Wall s | Peak GPU MiB | After cleanup MiB | Raw bytes |
|---|---|---|---|---|---|---|
| simple soldier (1024) | 15.04 | 44.59 | 63.33 | 11,851 | 2,884 | 3,525 |
| editorial soldier (1024) | 14.04 | 13.27 | 32.25 | 11,868 | 2,940 | 964 |
| CHAR-001 Jeveration (1024) | 7.57 | 229.64 | 241.31 | 11,837 | 2,694 | 18,118 |
| simple soldier repeat (1024) | 31.77 | 55.19 | 107.86 | 11,700 | 2,615 | 3,525 |

Baseline GPU use before the runs was ~2,255–2,991 MiB (desktop). Peak
occupancy is therefore ~11.8 GB of the 12 GB card — close to the ceiling.
The cleanup reading is within the existing 512 MiB release tolerance of
baseline, and the lease was released after each run.

## 7. Resource verdict

BF16 execution is **PASS but tight**. The 1024×1024 path leaves little
headroom; larger images or concurrent GPU users risk OOM. Do not run
alongside Jeveration. The 2048×2048 path was not attempted because the
smaller supported path already consumed ~11.8 GB.

## 7. Verdict

Resource suitability cannot be declared before the smoke test. The measured
result is authoritative.
