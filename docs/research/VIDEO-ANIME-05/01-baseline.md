# 01 — Baseline and Environment Report (ANIME-05 entry)

- Worktree: same uncommitted set as ANIME-04 exit (`docs/`, `cinematic.py`, `tests/test_anime02-04.py`, `tools/`). Nothing overwritten.
- Tests: **72/72 pass** (`pytest -o addopts=""`; the aitest-plugin "no tests ran" behavior from ANIME-04 persists intermittently — counts verified via JUnit XML + this bypass, recorded, not "fixed" by config change).
- Hardware: RTX 2060 12 GB (sm_75, driver 591.44, CUDA runtime 13.1), 84 GB RAM free, 1.9 TB disk free.
- New since ANIME-04: PyTorch 2.14.1+cu126 (real CUDA op verified: 512² matmul on cuda:0, 11.7 GB free), diffusers 0.43.0, transformers 5.24.1, accelerate, safetensors, HF hub. Core runtime (`video_runtime/`, `video_cli/`) imports zero torch/diffusers symbols — research deps live in the venv only.
- No ComfyUI, no Ollama, no video/image checkpoints cached (hub holds only NLP models; `c:\huggingface_models` holds text LLMs). No Worker model-provider integration for video found (worker/ dirs are unrelated harness infra).
- Preserved: Aria, cafe@v1, walk-sands anim (`9aaa94f2…`), FK + IK variants, W1–W5 manifests/evidence, integration project, Blender 4.5.16, FFmpeg 9.
- B0 hashes (frozen reference outputs): W1 mp4 `148dfa9e…`, W2 `c557ace2…`, W3 `c420b073…` (re-rendered post lighting-layering; content-identical to ANIME-04 acceptance renders).
