# VS-02R — Security review

Source pins (2026-12-11):

- Hugging Face model revision `b639846504cd82058351bd2db65da17c4a848b6c`
  (`baidu/Unlimited-SVG`, MIT, 3,336,106,240 BF16 parameters, 6,680,375,917 B
  reported storage).
- GitHub `baidu/Unlimited-SVG` HEAD `d6460dc16fc7c1daba989afedf7c86dcb60ce481`
  (MIT).

## 1. Files reviewed

`infer_hf.py`, `infer_vllm.py`, `modeling_unlimitedsvg.py`,
`modeling_deepseekv2.py`, `deepencoder.py`, `conversation.py`,
`config.json`, `processor_config.json`, `tokenizer_config.json`, README and
LICENSE.

## 2. Findings

| Finding | Risk | Mitigation |
|---|---|---|
| `trust_remote_code=True` executes bundled model code | high | pinned local source copy; no auto-update; reviewed patch |
| `eval(outputs)` / `eval(ref_text…)` in `modeling_unlimitedsvg.py` (7 sites) | code execution on model output if save-results branch reached | patched to `ast.literal_eval`; `eval_mode=True` returns before the branch, but patch applied regardless |
| unused `import requests` in model code | latent network capability | removed in reviewed copy |
| file writes to `output_path` (`result.mmd`, `bbox` images) | filesystem writes | smoke uses a temporary directory; eval-mode path returns before save-results |
| PIL `Image.open` on input | malformed image risk | controlled input corpus; Pillow guards |
| custom model code imports matplotlib in optional branch | dependency surprise | not exercised in eval mode |
| generated SVG is untrusted | script/external refs/XSS-style content | every output passes VS-01 safe profile before rendering; raw output retained separately |
| vLLM path | larger dependency surface | not used initially; HF path only |
| model licence | MIT; third-party deps have their own licences | recorded; no redistribution of weights in repo |

## 3. Reviewed patch

`security.patch` (retained in WSL working evidence) changes:

- adds `import ast`;
- replaces all seven `eval(...)` calls with `ast.literal_eval(...)`;
- removes unused `requests` import.

`modeling_unlimitedsvg.py` reviewed SHA-256:
`2df564f3a75d0ec0c2afba199daaa3825b698fb2d21879f1f158f5cf3331a424`.
`deepencoder.py` SHA-256:
`0ae2fb6d1e5ae8cf100fc32f854830acd08c821a0a1f23a94a76588c222ddcf2`.

## 4. Execution decision

Allowed for a bounded local smoke test **only** using the patched pinned
copy, a temporary output directory, no network in the inference process, and
the existing exclusive GPU lease. Generated SVG is never rendered before
safe-profile validation. No `trust_remote_code` auto-download of a different
revision is permitted.

## 5. Verdict

Security review: **PASS WITH REQUIRED PATCHES** for the bounded experiment.
Unpatched upstream remote code is not approved.
