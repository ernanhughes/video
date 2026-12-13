# VS-08 — Model-assisted diagnosis

## 1. Route

- Worker → OpenCode ACPX
- model: `opencode/mimo-v2.6-flash-free`
- one call, 94.88 s, no billed cost reported
- request `wrq_376d518fd148594fd534c40f8e8b287f`
- input: three measured symptoms and a component inventory; no images
- output retained at `model-diagnosis/result.json` and raw stdout.

## 2. Results

| Symptom | Model primary | Expected | Strict |
|---|---|---|---|
| S1 shadow offset | rig | compositing | wrong; compositing listed as alternative |
| S2 shoulder seam | artwork | rig/artwork | acceptable as artwork |
| S3 retreat | motion | motion | correct |

Strict primary accuracy: **1/3**. Alternatives include the expected component
for S1 and S2, but primary attribution is wrong for S1 and the proposed S2
texture/UV correction does not apply to a vector cutout pipeline.

## 3. Interpretation

The model is useful for generating verification hypotheses and alternatives.
It is not reliable enough to accept a correction autonomously. No correction was
accepted on model attribution alone.

## 4. Visual observation

No authorised visual model was executed. The Qwen-VL path was not used for this
bounded stage; visual observation is **NOT_EVALUATED**, not replaced by text
model reasoning.

## 5. Limits

- one call, three symptoms;
- prompt supplied measurements, not images;
- no statistical generalisation;
- model alternatives are not counted as strict success.
