# VH-02 — Adapter contract (`video_models.jeveration`, version 0.1)

## Construction (from a registry entry, never from globals)

`JeverationAdapter(installation, python, weights, decoder, source_decoder,
receipts, model_id, checkpoint_repo/revision/digests, evidence_kind)`.
Missing paths raise `AdapterError` immediately — construction never
implies executability. The CLI resolves checkpoint files by Hub-cache
search; the registry records what was resolved.

## Invocation contract (isolated subprocess, per call)

- argv only, no shell; explicit interpreter (model venv); explicit cwd
  (per-run dir); per-run staging dir; wall-clock timeout from
  `request.budget.max_wall_s`.
- Expected outputs declared per task; `publish_outputs` moves them
  staging → `outputs/` atomically. Anything missing/empty aborts with no
  publication. Published paths are contained in the run dir by construction.
- PNG outputs must carry PNG magic and exceed 1 KB (`_validate_png`).
- stdout/stderr captured to files; the last stderr line joins failures.
- Timeout kills the process tree (taskkill /T /F on Windows, killpg on
  POSIX); timeout is a first-class `TIMEOUT` result, never a hang.
- Cleanup must verify (process gone + GPU released by the measurable rule);
  unverified cleanup writes a cooldown marker blocking immediate retry.

## Request mapping

`GenerationRequest(kind="image")` + `conditioning.jeveration_task` in
`{text_to_image (default), hed, depth, colorize, anime, ghibli,
watercolor}` (+ `from_photo` for hed/depth). Non-image kinds, unknown
tasks, and missing source files fail deterministically **before** any
inference. Seed defaults to 0; prompts pass through verbatim.

`predict_dense(DensePredictionRequest)` is a separate narrow contract:
tasks ⊆ {seg, depth, normal}, outputs per task (seg.png / depth.npy+png /
normal.npy+png). Dense results are never represented as artwork.

## Governance (no bypass)

Every route requires `allow_inference=True` **and**
`VIDEO_ALLOW_GENERATIVE=1` (the runtime's gate variable). Refusals return
`REFUSED` with the reason and still write a receipt. The normal execution
shape is `GuardedProvider(adapter).submit(request, allow_inference=True)`.
`run_id` travels in `result.provenance.params` so callers locate receipts
without relying on store order.

## Receipts (one per attempt, including refusals and failures)

Fields per `docs/harness/VH-02-RESULTS.md` evidence plus §D of the
programme: identity (model/adapter/checkpoint+digests), capability,
input digests, prompt/conditioning/seed/dims, environment, authorization
basis, timestamps, load/inference split where observable (null + note
otherwise), wall time, per-PID peak (or null + reason), total-GPU peak +
baseline, exit status/code, output paths + digests, error, evidence kind
(real|fixture), cleanup verification + note. Unsupported measurements stay
null — never zero.

## Adapter obligations (for the next model adapter)

Implement the `Provider` shape (`submit` + `capabilities`), reuse
`run_isolated`/`ReceiptStore`/`publish_outputs`, keep SDK imports inside
`video_models`, declare implemented-vs-exercised-vs-qualified honestly,
and record unknown measurements as unknown.
