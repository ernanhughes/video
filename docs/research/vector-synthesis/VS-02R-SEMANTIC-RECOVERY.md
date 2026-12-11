# VS-02R — Semantic recovery

Status: partial. Visual vectorisation is not the same as semantic
reconstruction, and one model output failed the safe profile entirely.

## 1. Raw group structure (A)

| Output | Groups | Named ids | Assessment |
|---|---|---|---|
| simple soldier | 9 | background, ground-shadow, legs, torso, utility-belt, neck-and-head, helmet, backpack, boots | useful semantic structure |
| editorial soldier | 5 | background, body, body-shadow, head, arm-contours | partial; arms not independently grouped |
| CHAR-001 | 10 groups / 24 ids | face, hair, collar, uniform, etc. | **unsafe document** (pattern, duplicate ids, recursion) |

The simple-soldier output is genuinely more than a pile of paths: it names
the torso, head, helmet, legs, belt, backpack and boots. That is model-
produced structure, not a mapping we invented.

## 2. Deterministic grouping (B)

Not implemented. No claim is made that deterministic geometric clustering
would recover these groups.

## 3. Human-defined semantic mapping (C)

For the simple soldier, a `VectorComponentMap` was authored over the actual
group ids and bound to the exact source digest. Validation passed. No bbox
or anchors were invented; the map carries roles/parents only.

Three bounded revisions were applied and retained:

1. torso recolour to `#3A5F8A`;
2. backpack hidden;
3. legs rotated −8°.

Locality measurement: 3/3 successful, **0 out-of-scope component changes**.
The result is a static vector asset with independently addressable costume/
backpack/leg groups; it is not an animation rig.

For the editorial soldier, the body/head groups are mappable, but the arms
are merged into `arm-contours`/body contours; no independent arm control.

For CHAR-001, component mapping is blocked by safe-profile failure. Raw ids
exist but cannot be trusted or rendered under the accepted profile.

## 4. Model-assisted mapping (D)

Not evaluated. No authorised mapping model/observer was used; Qwen-VL is a
vision observer, not a component mapper, and no inference was spent on it.

## 5. Qualification levels

| Level | Simple soldier | Editorial | CHAR-001 |
|---|---|---|---|
| Valid safe SVG | PASS | PASS | FAIL |
| Visual resemblance | moderate | weak | not rendered |
| Named semantic groups | PASS | partial | raw only, unsafe |
| Component map valid | PASS | not tested | blocked |
| Bounded revisions | 3/3, locality 0 | not tested | blocked |
| Animation-ready rig | **no** | no | no |

## 6. Verdict

Semantic recovery: **PARTIAL**. One simple asset yielded useful, editable
groups; one was weak; the Jeveration reference failed safety. No automatic
semantic recovery or animation readiness is claimed.
