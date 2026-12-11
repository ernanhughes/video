# VS-00 — Research review (verified 2026-12-11)

Scope: Qwen-SVG, Baidu Unlimited-SVG, Qwen-MM-Plugins `code2video`, and the
existing Video SVG pipeline. Sources were fetched on 2026-12-11. Claims are
separated from verified release state.

## 1. Qwen-SVG

| Item | Verified state |
|---|---|
| Repository | `github.com/QwenLM/Qwen-SVG` (public, ~1.4k stars, 17 commits) |
| Files | README, README.zh-CN, `Qwen-SVG-tech-report.pdf` |
| Representation | CodeImage (paths/shapes/gradients), CodeVideo (`animateTransform`/CSS), CodeLanguage (`text` and glyph paths), CodeAudio (`<cosine>`/`<band>` + JS decoder) |
| Demonstration artifacts | Sample SVG/MP4/GIF assets linked from the README (including third-party characters) |
| Downloadable model weights | **No** |
| Inference implementation | **No** |
| Parameter count | **Undisclosed** |
| Quantitative benchmarks | **None found** in the repository; HN discussion notes no eval table |
| Licence | **Not established** in the repository |
| Release verdict | **Research representation + demonstrations only; NOT installable, NOT executable** |

Qwen-SVG is architecturally relevant because it treats editable code as the
medium, but it cannot be registered as a model capability. Its CodeAudio
representation is a research format; the production baseline remains
WAV/MP3/Opus. Any coefficient decoder would have to be fixed, reviewed and
validated separately; no such decoder was executed here.

## 2. Baidu Unlimited-SVG

| Item | Verified state |
|---|---|
| Repository | `github.com/baidu/Unlimited-SVG` (public, MIT, ~4.7k stars) |
| Files | README, `infer_hf.py`, `infer_vllm.py`, assets, LICENSE |
| Model | `huggingface.co/baidu/Unlimited-SVG` (MIT; 3B params; BF16; ~0.5B activated) |
| Input / output | image → structured SVG; 2048×2048 global inference |
| Runtime | x86-64 **Linux**, `uv`, BF16-capable NVIDIA GPU; Transformers 4.46 / vLLM 0.33 paths |
| Weights | **Available** on Hugging Face / ModelScope; reported ~6.69 GB (not independently re-measured) |
| Local execution | **Not performed** — no download approval was given |
| Licence | MIT (repository and model card) |
| Release verdict | **Installable in principle; BLOCKED_PENDING_AUTHORIZATION locally** |

Hardware uncertainty: the README requires a BF16-capable GPU and Linux.
The local RTX 2060 is Turing; native BF16 support is limited compared with
Ampere+, and the documented path is Linux-only (WSL2 is plausible but not
verified). Activated parameters are not GPU memory. No fit claim is made.

## 3. Qwen-MM-Plugins `code2video`

| Item | Verified state |
|---|---|
| Repository | `github.com/QwenLM/Qwen-MM-Plugins` (Apache-2.0, ~3.2k stars) |
| Release | `code2video` source preview announced 2026-12-08 |
| Status | **Not in the released installer or marketplace**; source-preview only |
| Stack | Blender, Three.js, Remotion, HyperFrames; needs ffmpeg/ffprobe and the rendering stack |
| Windows route | Documented via WSL2 / manual harness setup |
| Action | Source review only; not installed; no orchestration copied into Video |

## 4. Hacker News discussion (thread 50837516)

Useful engineering points, treated as discussion rather than evidence:

- tool-operation sequences may produce cleaner SVGs than one huge document;
- path complexity is an editability problem, not just a file-size problem;
- render-and-inspect loops are needed during generation;
- raster textures can be legitimate hybrid fill/brush assets;
- SVG is executable and must be sanitised;
- a model may be able to use a constrained graphical operation language
  rather than emit raw coordinates.

No claim from the thread was promoted to a qualified capability.

## 5. Existing Video SVG pipeline (overlap assessment)

- `tools/svg01` is an authoring/preview pipeline (generator, compose,
  previews, validator), not a runtime SVG renderer.
- 33 existing SVGs were validated with the new safe profile: **33/33 pass**.
  Sizes are small (6–40 elements, 0–25 paths, ≤157 path commands).
- It supports basic shapes, paths, groups, ids, `rotate` transforms, text
  (currently forbidden by the old validator), and raster previews through
  `rsvg-convert`.
- It does not use gradients, masks, clip paths, symbols, CSS animation, or
  runtime vector animation in these assets.
- `VideoProject` has no SVG layer kind. The FFmpeg renderer consumes raster
  images; Remotion uses browser `<Img>` and could consume SVG via static
  files, but this was not exercised.
- `AssetEntry`/`Catalogue` can carry SVG paths and SHA-256 without a new
  catalogue.

## 6. Recommendation

1. **Adopt the representation principles now** (safe SVG assets, explicit
   components, bounded revisions, deterministic raster preview/render).
2. **Do not register Qwen-SVG as a capability.** It is a research release.
3. **Keep Unlimited-SVG as a blocked qualification candidate** until the
   owner authorises a download and a Linux/WSL2 environment with measured
   BF16 support.
4. **Do not replace VideoProject with SVG.** SVG is an asset source and an
   optional rendering representation; the canonical timeline remains Video IR.
5. Review `code2video` source for ideas only; do not import its orchestration.

## 7. Verdict

VS-00 research audit: **PASS** (sources verified, release states separated,
overlap assessed). Local model execution: **BLOCKED_PENDING_AUTHORIZATION**.
