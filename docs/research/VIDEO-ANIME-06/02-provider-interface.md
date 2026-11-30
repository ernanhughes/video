# 02 — Provider Interface (ANIME-06)

## Design (minimal, reuses existing patterns)

`src/video_runtime/providers.py` (~200 lines). Mirrors the existing
external-command philosophy (CommandPlanner/CommandReviser keep provider
dependencies outside the runtime): no model SDK imports, typed JSON
contracts only.

- `GenerationRequest {id, kind: image|video, prompt, reference_images[],
  source_media?, conditioning{}, duration/resolution/frames?, seed?, budget,
  provider?}` + content `fingerprint` (budget/provider excluded).
- `GenerationResult {request_id, status, outputs[], provenance{provider,
  model?, seed, params, recorded?, simulated?}, cost{wall_s, dollars}, error?}`.
- Statuses: pending/running/succeeded/failed/cancelled/timeout/refused.
- `Provider` protocol: `capabilities()`, `submit(request, allow_inference)`.
- `ReplayProvider(root)`: serves recorded `GenerationResult` fixtures by
  request id, stamps `recorded=True`. Deterministic, GPU-free, always allowed.
- `SimulatedProvider`: labeled synthetic stand-ins (`simulated=True`);
  orchestration-only evidence, never presented as real media.
- `GuardedProvider(inner)`: refuses real inference unless `allow_inference`
  AND `VIDEO_ALLOW_GENERATIVE=1` (default False = the separate authorization);
  maps timeouts; stamps wall cost. Replay/simulated bypass the gate by design.

## What was deliberately NOT built

No runtime adapter shelling out to gen_wan/gen_anim/gen_vace (that would
invite inference runs); they remain documented CLI references. No provider
registry, no queue, no multi-GPU scheduling — unjustified at this scale.

## Tests

`tests/test_providers.py` (7 tests): validation, fingerprint stability,
replay roundtrip/missing/malformed, simulated labeling, default refusal,
timeout mapping, replay-without-authorization. All CPU, <1 s.
