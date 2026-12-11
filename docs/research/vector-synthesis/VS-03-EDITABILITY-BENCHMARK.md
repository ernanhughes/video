# VS-03 — Editability benchmark

Status: infrastructure and deterministic asset measurements are complete.
Model-generated assets: **NOT_EVALUATED** (no text model executed).

## 1. Measurement method

`measure_editability(svg, component_map, revisions)`:

1. snapshot a signature for every component group;
2. apply one bounded VS-01 revision;
3. recompute signatures;
4. report changed components and changes outside the selected component
   (ancestors of the target are allowed);
5. update the map digest and continue;
6. retain per-edit structural diff and revised digest.

A revision is technically successful only if it validates and produces no
out-of-scope changes. This is separate from whether the visual result is
artistically correct.

## 2. Operation-built assets (deterministic)

`tools/vs03/build_demo.py` compiles four assets and applies four revisions:

| Asset | Revision | Result |
|---|---|---|
| CHAR-AVERY-OPS | rotate left arm −28° | independent component transform |
| PROP-DOOR-OPS | rotate door −68° around hinge | open/closed state |
| PROP-TERMINAL-OPS | update text to “SIGNAL: RECEIVED” | text-only change |
| PROP-LAMP-OPS | recolour lens to grey | illumination state |

All revisions validate under the safe profile; the character map digest is
rebound after each revision. Contact sheet and revision SVGs are retained.

## 3. Locality evidence

`tests/test_vector_ops.py::test_editability_locality` applies a costume
recolour and emblem hide to the operation-built character:

- successful revisions: 2/2;
- outside-component changes: **0**;
- unrelated torso/head/label groups preserved.

## 4. What is not measured

- Model revision success, correction count, latency or output tokens.
- Human visual judgement of whether the edit “looks right”.
- Complex component replacement, attachment, perspective or deformation.
- Semantic correctness beyond declared structural requirements.

## 5. Verdict

Revision locality and deterministic editability: **PASS for the demo
assets**. Model editability benchmark: **NOT_EVALUATED**.
