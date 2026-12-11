# VS-03 — Results and acceptance verdicts

> Superseded for model execution by VS-03R-RESULTS.md (actual free-model
> nine-cell benchmark). The infrastructure verdicts below remain accepted.

Recorded 2026-12-11. Baseline `5635535` (VS-00/01). Branch continuing
vector work. No model inference was executed; no paid service or new model
download for VS-03.

## 1. Separate verdicts

| Area | Verdict | Basis |
|---|---|---|
| Direct SVG generation | **NOT_EVALUATED** | no authorised text/coding model |
| Constrained SVG generation | **NOT_EVALUATED** | no model run |
| Operation-based construction | **PASS (infrastructure + deterministic demo)** | closed schema, compiler, 11 tests |
| Semantic component usefulness | **PASS for operation assets; model NOT_EVALUATED** | explicit real groups, maps validate |
| Revision locality | **PASS (deterministic)** | zero out-of-scope changes in tests |
| Iterative improvement | **NOT_EVALUATED** | no observer loop with a model |
| Model economics | **NOT_EVALUATED** | no tokens/cost measured |
| Animation readiness | **PARTIAL** | arm pose variant + translation; no rig |
| Production integration | **PASS (technical)** | 6.000 s MP4, validate OK |
| Regression suite | **PASS** | 394 passed, 0 failed, 0 skipped |

The deterministic operation results must not be presented as evidence of
model graphical intelligence.

## 2. Infrastructure delivered

- `src/video_harness/vector_ops.py` — closed graphical operation schema
  (`create_group`, primitives, fill/stroke/transform/visibility/text/anchor)
  compiled to VS-01 safe SVG + component map; deterministic; rejects unknown
  ops, fields, ids, colours, transforms and groups.
- `src/video_harness/vector_arena.py` — Shot Arena adapter for vector
  candidates, requirement coverage, structural metrics, editability evidence;
  technical validity still gates ranking.
- `measure_editability` — component-signature locality measurement.
- Demo `examples/harness/vector-operations/` — operation-built character,
  door, terminal, lamp; four bounded revisions; two-shot MP4.

## 3. Model inventory

`config/models.json` has only `jeveration-local` (image) and
`qwen-vl-local` (vision observer). No text/coding model or Worker text route
is registered. Ollama was not used; no download was made. See
`VS-03-MODEL-INVENTORY.md`.

## 4. Production evidence

| Item | Value |
|---|---|
| Film | 6.000 s, 1280×720, 30 fps, 48,444 bytes |
| Project validation | OK |
| Character reuse | same component map, second shot uses arm-rotated revision |
| Object states | door closed→open; lamp on→off; terminal label changed |
| Build/render wall | 1.44 s / 1.05 s |
| Safe profile | all operation assets validate |

## 5. Limitations

- No model-generated SVG or operation sequences; no visual or semantic model
  comparison.
- No token/cost measurements; no iteration/correction loop.
- No native SVG animation; asset variants + VideoProject motion only.
- No skeletal rig; arm rotation is a static pose revision.
- No audio track in the demo.
- No claim of general graphical intelligence.

## 6. Next steps

1. Authorise a specific text/coding model through Worker and run the frozen
   six-objective benchmark before making any model claim.
2. Keep the operation compiler closed and validated; do not grow it into a
   general graphics language until benchmark evidence justifies it.
3. VS-04 should focus on animation-ready vector characters and motion
   contracts; native SVG animation remains separately qualified.
