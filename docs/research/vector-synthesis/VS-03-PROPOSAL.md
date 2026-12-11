# VS-03 — Proposal: text-to-vector through existing providers

Status: proposal only. No inference was executed in VS-00/01/02.

## 1. Objective

Determine whether an authorised existing language model can produce useful,
editable vector assets through a constrained operation language rather than
raw SVG coordinates, and whether iterative render–observe–revise improves
editability without sacrificing visual quality.

## 2. Provider-neutral experiment

Use the existing `Provider`/`GenerationRequest`/`ExecutionReceipt` path and
Worker ownership for model execution. Do not add a second orchestration
framework, model registry or payment path.

Candidate approaches:

A. Direct SVG generation.
B. Constrained SVG generation from the safe profile.
C. Structured component-operation generation compiled by software.
D. Iterative render → validate → observe → revise.

The same asset briefs and acceptance tests apply to all four.

## 3. Constrained operation language (candidate)

```json
{
  "operations": [
    {"op": "create_group", "id": "character.head"},
    {"op": "attach_component", "asset": "face.v1"},
    {"op": "set_fill", "component": "costume", "color": "#2F4C6A"},
    {"op": "set_rotation", "component": "arm-left", "degrees": -18},
    {"op": "set_visibility", "component": "emblem", "visible": false},
    {"op": "render_preview"}
  ]
}
```

Software compiles operations into the VS-01 safe SVG profile; models make
semantic/artistic decisions, not thousands of low-level coordinates. Invalid
or unsupported operations are rejected before rendering, with diagnostics.

## 4. Inputs and outputs

- Input: brief with character/component roles, palette roles, anchors,
  target canvas, allowed operations.
- Output: safe SVG + component map + operation log + preview + digests.
- No paid inference or downloads without explicit approval.
- If no suitable model is available: **NOT_EVALUATED**, not a fabricated
  success.

## 5. Evaluation

Technical validity (safe profile), render success, semantic component
coverage, bounded revision success (recolour/hide/rotate), file complexity,
preview cost, model cost, output tokens, and independent visual review.
Report visual fidelity and editability separately; do not use CLIP alone.

## 6. Dependencies / blockers

- Registry currently has Jeveration (image) and Qwen-VL (observer) only; no
  general text/coding model. This stage therefore needs a model/provider
  decision and authorisation.
- Qwen-SVG weights are not released; do not wait for them to begin VS-03.
- Unlimited-SVG is image-to-SVG, not a substitute for text-to-SVG.

## 7. Stop line

Do not auto-commence VS-03 after VS-01. Do not register a model as a
capability on the basis of a demonstration. Do not let a model mutate source
files outside the bounded operation vocabulary.
