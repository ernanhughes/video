# VS-02R — Installation

Status: **installed in isolated WSL2 environment; model checkpoint download
authorised and in progress**. Nothing was installed into the canonical Video
`venv/`.

## 1. Host / WSL audit

| Item | Value |
|---|---|
| Host | Windows 11 |
| WSL distro | Ubuntu 24.04 (WSL2, kernel 6.18.58.1) |
| GPU | NVIDIA GeForce RTX 2060, 12,288 MiB, driver 591.44 |
| Compute capability | 7.5 (Turing) |
| WSL Python | 3.12.3 |
| WSL RAM | 62 GiB total |
| WSL disk | 896 GiB free |

The GPU is visible inside WSL2 (`nvidia-smi` reports the RTX 2060).

## 2. Isolated environment

Location: `/home/ernan/vs02r/.venv-svg-hf` (WSL), separate from
`C:\Projects\video\venv`.

Installed from pinned requirements:

- `torch==2.6.0+cu124`, `torchvision==0.21.0+cu124` (CUDA 12.4 wheels);
- `transformers==4.46.3`, `tokenizers==0.20.3`, `safetensors==0.8.0`;
- `accelerate==1.16.0`, `huggingface_hub==0.36.0`, `pillow==13.0.0`,
  `einops==0.8.2`, `addict==2.4.0`, `easydict==1.14`.

Verification:

```text
torch 2.6.0+cu124 cuda 12.4
cuda available True
device NVIDIA GeForce RTX 2060
bf16 supported True
```

`bf16 supported True` is the framework's report; actual model operations and
numerical stability are tested separately, not assumed from this flag.

## 3. Source / checkpoint pins

- Hugging Face `baidu/Unlimited-SVG` revision
  `b639846504cd82058351bd2db65da17c4a848b6c`
- GitHub `baidu/Unlimited-SVG` HEAD
  `d6460dc16fc7c1daba989afedf7c86dcb60ce481`
- Checkpoint: single `model-00001-of-000001.safetensors`, 3,336,106,240 BF16
  parameters (6.68 GB reported storage).
- Reviewed local code replaces the downloaded custom modules; no unpinned
  remote code is loaded.

## 4. GPU governance

- One GPU-resident model at a time.
- Jeveration must not be resident during Unlimited-SVG inference.
- Use the existing exclusive GPU lease for real runs.
- Smoke test only until it succeeds; at most five conversions before review.
- Stop on OOM, unverified cleanup, unsafe output or numerical instability.

## 5. Canonical environment

`C:\Projects\video\venv` is unchanged. The canonical regression suite is not
executed under the model environment; model output is validated by the
canonical repo tooling.

## 6. Checkpoint download result

Completed 2026-12-11. Model directory: `/home/ernan/vs02r/model`.

| Item | Value |
|---|---|
| Weight file | `model-00001-of-000001.safetensors` |
| Bytes | 6,672,547,088 |
| SHA-256 | `50b172bc0f6537cb5c941f3fd0e449e0a96758f2dafde79d42799c648f818cdc` |
| `modeling_unlimitedsvg.py` (reviewed patch) | `2df564f3a75d0ec0c2afba199daaa3825b698fb2d21879f1f158f5cf3331a424` |
| `deepencoder.py` | `0ae2fb6d1e5ae8cf100fc32f854830acd08c821a0a1f23a94a76588c222ddcf2` |
| `config.json` | `3e2add1fd92fdb163f02be3af1ae9b765f3e1bf3cd018ea0b6fbce9207ca3f7f` |

The single-shard checkpoint has no safetensors metadata, so the official
`infer_hf.py` fallback (`state_dict=load_file(...)`, `low_cpu_mem_usage=False`)
was required. This is recorded in the smoke receipt.

## 7. Verdict

Installation: **PASS** (isolated). Checkpoint download: **AUTHORISED and
attempted**. Execution result: see `VS-02R-RESULTS.md`.
