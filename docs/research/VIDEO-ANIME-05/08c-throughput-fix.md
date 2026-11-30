# Throughput diagnosis log (all measured on RTX 2060 12 GB, sm_75)

## Symptom

Wan jobs projected 13–18 h/shot: T2V 49f ≈ 2300 s/step, VACE 49f ≈ 3200 s/step
(20 steps). GPU at 99% but only ~80 W (vs 160 W TDP) = inefficient kernels,
not real compute. Restarts kept killing the jobs before any output.

## Root causes (isolated by microbenchmarks, not guesses)

1. **bf16 has no tensor-core path on sm_75 (Turing).** diffusers defaults to
   bf16; every GEMM falls back to CUDA cores. Fix: fp16 throughout
   (transformer + VAE resident on GPU). Denoise: 2300 s/step → ~8 s/step
   at 17f.
2. **T5-XXL in fp16 on CPU is ~10× slower than fp32** (no vectorized fp16 CPU
   kernels; ~22 GB traffic per encode in slow emulation). The "550 s fixed
   cost" was T5-fp16-CPU. Fix: cast text encoder back to fp32 on CPU
   (VRAM unaffected — it never leaves RAM). Fixed cost → ~1 min.
3. **`enable_model_cpu_offload` churn.** Per-step streaming of the DiT
   dominated once kernels were fast. Fix: manual placement (transformer +
   VAE on GPU, T5 on CPU), no offload hooks. Peak 12.8 → 9.2 GB.
4. **VAE fp16 is clean.** No NaN garbage in outputs (verified pixel-finite
   frames); fp32 VAE kept nothing but VRAM pressure.

## Calibrated costs (fp16 recipe, VACE 832×480)

- 17f/2 steps: ~4 min total (load ~30 s, T5 ~1 min, denoise ~15 s, VAE ~2 min).
- 49f/20 steps (projected from above): ~15–25 min/shot.
- Full C1+C2 (6 shots): ~1.5–2.5 h sequential. Viable; no longer BLOCKED on
  throughput (revised from `08b-throughput.md`'s blanket verdict for VACE;
  T2V-direct remains uneconomical per-shot vs AnimateDiff).

## Rule for this box

bf16 = Ampere+. On sm_75: fp16 compute, fp32 CPU text encoder, manual
placement, verify with a 17f/2-step smoke (peak VRAM + per-step s + a
looked-at frame) before any full run.
