# VS-02 — Unlimited-SVG local qualification

Status: **EXECUTED — see VS-02R-RESULTS.md** (original plan below retained). No model weights were downloaded
and no inference was executed. This document is an installation and
qualification plan, not a capability claim.

## 1. Verified release facts (2026-12-11)

| Item | State |
|---|---|
| Repository | `github.com/baidu/Unlimited-SVG` — MIT, public |
| Inference code | `infer_hf.py`, `infer_vllm.py` present |
| Weights | `huggingface.co/baidu/Unlimited-SVG` — MIT, 3B params, BF16, ~0.5B activated |
| Input | image; 2048×2048 global path |
| Runtime | x86-64 Linux, `uv`; Transformers/Torch or vLLM; NVIDIA GPU |
| Reported download size | ~6.69 GB (not independently re-measured) |
| Windows support | not documented; WSL2 path required |
| Local execution | **none** |

The model is real and downloadable in principle. It is not installed,
registered or qualified.

## 2. Local environment audit

- Windows 11; RTX 2060 (Turing), 12 GB VRAM; 128 GB host RAM.
- The documented runtime is Linux; WSL2 is available but its GPU/BF16 path
  has not been measured.
- Turing has limited native BF16 support relative to Ampere+. BF16 may
  require emulation or a different precision, changing memory and speed.
- Activated parameter count is not peak GPU memory. No fit claim is made.
- Jeveration uses most of the 12 GB when resident; Unlimited-SVG must not
  co-reside. The existing GPU lease and exclusive residency rules apply.

## 3. Proposed isolated installation (not executed)

```text
WSL2 Ubuntu
  uv venv .venv-svg-hf --python 3.12
  install pinned torch/transformers/tokenizers/safetensors/einops/etc.
  download baidu/Unlimited-SVG at a pinned revision
  run infer_hf.py on one approved image with greedy decoding
```

Requirements before execution:

1. explicit owner approval to download ~6.7 GB of weights;
2. WSL2 GPU pass-through verified with `nvidia-smi`;
3. BF16 support and measured peak VRAM recorded;
4. isolated environment; no changes to canonical `venv/`;
5. no simultaneous Jeveration residency; use the existing exclusive lease;
6. review `trust_remote_code` model code before enabling it;
7. source and checkpoint revisions pinned in an execution receipt.

## 4. Acceptance gates (when authorised)

- Model loads in the isolated environment; no canonical env mutation.
- One image → one SVG completes; output is well-formed XML.
- Safe-profile validation runs before any render.
- Peak VRAM, wall time, and output size measured on this machine.
- Failure/timeout does not hang the application; cleanup verified.
- No claim of semantic component recovery without a validated component map.

## 5. Risks / blockers

| Risk | State |
|---|---|
| Download authorisation | **blocked** — none given |
| Linux/WSL2 GPU path | unverified |
| Turing BF16 | uncertain; may need emulation/precision change |
| Peak memory | unknown; 3B BF16 weights alone are not the whole footprint |
| Custom remote code | must be reviewed before enabling |
| Licence compatibility | MIT, compatible with research evaluation; review third-party deps |
| Output editability | unknown; visual fidelity ≠ semantic groups |

## 6. Verdict

Unlimited-SVG local qualification: **BLOCKED_PENDING_AUTHORIZATION**.
No local fit, speed, memory, fidelity or editability result exists.
