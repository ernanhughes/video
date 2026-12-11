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

## 5. Measured smoke result

Filled by `VS-02R-RESULTS.md` after the smoke run: load time, inference time,
peak GPU memory, host memory where observable, output size, cleanup state.

## 6. Verdict

Resource suitability cannot be declared before the smoke test. The measured
result is authoritative.
