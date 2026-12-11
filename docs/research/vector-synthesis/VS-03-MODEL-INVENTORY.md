# VS-03 — Model inventory

## 1. What is authorised and wired into Video

`config/models.json` currently contains exactly:

| Model | Adapter | Modality | VS-03 suitability |
|---|---|---|---|
| `jeveration-local` | Jeveration | image generation | not a text/code model |
| `qwen-vl-local` | Qwen-VL | blind visual observation | observer only; not a constructor |

No general language/coding model is registered, no Worker text route is
configured, no free OpenCode route is exposed to the CLI, and no Ollama or
new model download was used. **No model inference was executed for VS-03.**

## 2. Model discovery result

| Candidate | Availability | Action |
|---|---|---|
| Existing local coding model | none registered | not executed |
| Existing general reasoning model | none registered | not executed |
| Free OpenCode route | not exposed as a Video provider | not executed |
| Ollama | installed on host but not authorised for this task | not used |
| Paid providers | not authorised | not used |
| Qwen-SVG | no weights/inference released | not a capability |
| Unlimited-SVG | image→SVG only, qualification blocked | not a text-to-SVG model |

> Update: VS-03R executed the free route opencode/muse-ember-1.1-free.
> See VS-03R-MODEL-RUNS.md and VS-03R-RESULTS.md.

## 3. Consequence

The model comparison in VS-03 is **NOT_EVALUATED**. The operation compiler,
Vector Arena adapter and editability measurement are implemented and tested
with deterministic fixtures, which proves the production machinery but is
not evidence of model intelligence.

## 4. Required next action for model work

Select an authorised model through Worker, record its exact identity,
context/output limits and cost, and then run the frozen six-objective
benchmark. Do not substitute the deterministic fixture results for a model
verdict.
