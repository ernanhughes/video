# VH-02 — Jeveration integration specification

Status: **historical specification — superseded by `VH-02-RESULTS.md` (ACCEPTED, merge `b01155d`).** Adapter implemented in `src/video_models/`; inference executed with receipts (see RESULTS). This document is preserved as spec history. All interface facts below were read from the installed source
(`C:/tools/Jeveration`), not from documentation memory.

## Verified interface surface

- Package: `jeveration/` (`pipeline.py`, `config.py`, `dense.py`,
  `annotators.py`, `backbone.py`, `heads.py`, `images.py`, `model.py`,
  `tokenizer.py`, `prompts.py`, `random_state.py`, `kernels.py`).
- `JeverationPipeline(weights, decoder=None, source_decoder=None,
  backbone=None, tatitok=None, clip=None, device="cuda")` with:
  - `text_to_image(prompts, generator=None, return_codes=False)`
  - `image_to_image(sources, task, captions=None, wording=0, generator=None, …)`
  - `dense_predict(images, tasks=config.DENSE_TASKS, return_raw=False)`
  - `generator(seed)` — seeded RNG; `generate.py` draws image `i` with `seed + i`.
- CLI scripts (all `argparse`, single-forward-pass-per-image):
  - `generate.py --weights --decoder --prompt/--prompts-file --seed --batch-size --out --backbone --tatitok --clip --device`
  - `image_to_image.py --weights --source-decoder --task {hed,depth,colorize,anime,ghibli,watercolor} --image [--caption] [--wording 0|1|2] [--from-photo] [--save-source] --seed --out …`
  - `dense_predict.py --weights --image --tasks [seg,depth,normal] --out` →
    `seg.png (+_color)`, `depth.npy/png`, `normal.npy/png`; input resized to
    576×768; trained on NYUv2 indoor scenes (4:3).
  - `app.py` — Gradio demo (t2i, i2i, dense tabs); **not a harness interface**.
- Constants: `IMAGE_SIZE = 512`; `I2I_TASKS = (hed, depth, colorize, anime,
  ghibli, watercolor)`; `DENSE_TASKS = (seg, depth, normal)`;
  `NYU13` 13 indoor classes; three instruction wordings per i2i task.
- Companion weights (from flags + hub cache): Qwen3.5-4B backbone,
  TA-TiTok VQ-128 tokenizer, CLIP ViT-L/14/336 — all present in
  `C:/huggingface_models/hub`. Loading the pipeline therefore pulls several
  multi-GB companions, not just `jeveration.pt`.
- Environment: private `.venv` (Python 3.13.15, torch 2.7.1+cu128, CUDA
  true), disjoint from the video `venv` (torch 2.14.1+cu126). Dependency
  sets must not be merged casually.

## Capability mapping (registry entry `jeveration-local`)

`image.text_to_image`, `image.edge_to_image` (hed), `image.depth_to_image`,
`image.colorize`, `image.style_transfer` (anime/ghibli/watercolor),
`vision.segmentation`, `vision.depth`, `vision.surface_normals`.
Explicitly NOT claimed: inpaint, upscale, pose, semantic evaluation,
anything video/audio. Native resolution `[[512, 512]]`.

## Integration approaches (compare in VH-02 implementation)

1. **Isolated subprocess invocation** of the shipped CLIs
   (`generate.py` / `image_to_image.py` / `dense_predict.py`) under the
   Jeveration venv interpreter. Pros: zero coupling to Jeveration's
   internals; per-call process boundary matches the harness's existing
   `CommandPlanner`/`CommandReviser` pattern; dependency conflicts
   impossible. Cons: full model + companion load per call (cold-start
   cost unknown — measure, do not assume); no warm inference.
2. **Persistent local process with model residency.** Pros: warm inference,
   efficient candidate batches (VH-06 needs dozens of images per search).
   Cons: a new long-lived component to supervise (startup, health,
   timeout/cancel, VRAM ownership vs the 12 GB budget, structured errors
   over a pipe); must be built, not borrowed (`app.py` is a demo).
3. **In-process pipeline via a compatible isolated environment.**
   Pros: finest control (seeds, wordings, raw tensors). Cons: forces the
   harness process (or a worker) into Jeveration's dependency closure —
   conflicts with the video venv are likely (torch 2.14.1 vs 2.7.1);
   GPU-exclusive ownership complicates VH-03 scheduling.

Recommendation for VH-02: start with (1) behind the adapter seam, with the
seam designed so (2) can replace the transport without changing the
request/result types. (3) is discouraged unless (1) proves unworkable and
the dependency conflict is resolved by an isolated worker env, not by
merging into the video venv.

## Governance (non-negotiable)

- Every invocation records inputs, outputs, model + checkpoint revision,
  configuration, seed, wall time, peak VRAM (measured), errors — the
  receipt concept (`receipts.py` is VH-02+ scope, but the data list is fixed).
- `GuardedProvider` semantics apply: real inference requires explicit
  authorization (`VIDEO_ALLOW_GENERATIVE=1`); without it the
  adapter refuses exactly like the gate does today. **Do not bypass.**
- `recorded=True` / `simulated=True` provenance flags keep their meaning;
  genuine Jeveration outputs carry neither.
- Jeveration SDK stays in `C:/tools/Jeveration`; model-specific imports
  live in `video_models`, never in `video_runtime` or `video_harness`.
- No latency / memory / batch-size numbers in this spec are measured: the
  VH-02 build must measure cold start, per-image time, and peak VRAM on the
  RTX 2060 before any scheduling claim (VH-03 depends on these numbers).

## Suggested acceptance (for the VH-02 work package)

T2I + one i2i task + one dense task callable through the adapter with
receipts; refusal without the env gate; registry entry promoted to
`adapter_integrated` with evidence refs; no regression in the 140-test
suite; no measured-number claims beyond what was measured.
