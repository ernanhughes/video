# VS-08S — Grounded diagnosis

## 1. Original result

VS-08 general prompt (Mimo free):

- strict primary **1/3**;
- shadow → rig (expected compositing);
- seam → artwork (acceptable for rig/artwork);
- retreat → motion (correct);
- proposed UV/normal/skinning mechanisms that do not exist in the SVG cutout
  pipeline;
- used prior shadow coordinates 910.9/923.7 and asked for an s6 close-up
  although F-01 is s4.

## 2. Grounded prompt

The grounded prompt supplied:

- 2D SVG cutout groups, rigid transforms, fixed pivots;
- no UV, normals, skinning or texture padding;
- supported operations: transform, recolour, visibility, layer reorder,
  pivot revision, bounded path revision, mask/shadow compositing;
- actual finding coordinates 930.742/943.544 and s4 shot;
- structured output fields including missing capability.

One call, 94.44 s, `opencode/mimo-v2.6-flash-free`.

## 3. Result

Raw JSON was invalid (extra closing brace between objects). Delimiters were
repaired without changing content; the raw response is retained.

After repair and stated-component classification:

| Symptom | Grounded primary | Expected | Strict |
|---|---|---|---|
| S1 shadow | compositing | compositing | correct |
| S2 seam | rig (layer order/pivot) | rig | correct |
| S3 retreat | root transform/motion | motion | correct |

- strict primary **3/3**;
- unsupported mechanisms proposed: **0**;
- coordinates and shot references corrected;
- missing capabilities explicitly named (no depth shadow solve, no foot IK,
  no UV/normal/skinning).

## 4. Interpretation

Grounding the model in the actual representation improved the primary
attribution and stopped the UV/normal hallucination. The result is one
development comparison, not independent generalisation. The malformed JSON is a
real reliability defect.

## 5. Evidence

- `grounded-diagnosis/request.json`
- `grounded-diagnosis/worker-stdout.txt`
- `grounded-diagnosis/result.json` (raw)
- `grounded-diagnosis/result-parsed.json` (documented repair)
