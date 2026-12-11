# VS-02 — Raster-to-vector benchmark results

Status: **EXECUTED — see VS-02R-BENCHMARK-RESULTS.md**; original plan below retained. Execution blocked pending weight
download authorisation (VS-02 qualification). Keep this document honest: no
fidelity, editability, resource or comparison claims are made.

## 1. Corpus (retained)

`docs/research/vector-synthesis/evidence/benchmark-corpus.json` defines eight
existing assets with paths, existence and SHA-256:

| ID | Asset | Status |
|---|---|---|
| simple-soldier | `tools/svg01` simple soldier | ready |
| detailed-soldier | detailed/historical soldier | ready |
| char001-reference | CHAR-001 accepted raster | ready (local run artifact) |
| emblem-crop | VH-05 emblem source | local/optional |
| terminal-panel | Awakening s1 panel | ready |
| jeveration-lab | Jeveration laboratory image | local/optional |
| generated-character | CHAR-001 contract | ready |
| complex-scene | Awakening s4 panel | ready |

Missing/local-only entries are marked; they must not be silently substituted.

## 2. Planned comparison vectors

A. Original raster.
B. Classical raster→vector (not installed; no `potrace`/`autotrace`/`magick`).
C. Unlimited-SVG (blocked).
D. Existing language-model SVG (no general coding/LLM registered; not executed).

## 3. What was executed

- Existing SVG profile baseline: **33/33** SVGs from `tools/svg01` validate;
  elements 6–40, paths 0–25, path commands ≤157. See
  `evidence/existing-svg-metrics.json`.
- Deterministic rsvg previews for the VS-01 demo character/environment/prop.
- Bounded vector editability operations on the demo character: costume
  recolour, emblem hiding, arm rotation (structural diffs retained).

These are VS-01 baselines, not model benchmark results.

## 4. Planned measures

Technical validity, render success, visual fidelity (independent review, not
CLIP alone), shape agreement, colour agreement, region preservation, text
preservation, semantic group usefulness, editing complexity, file size,
render cost, inference cost, peak resource usage.

Editability will be measured by actual operations, not file-size proxies:
recolour a costume, remove an emblem, replace a label, rotate a component,
move a limb, replace one component without touching others.

## 5. Semantic recovery hypothesis

Vectorisation does not guarantee semantic groups. A visually excellent SVG
with thousands of unlabelled curves may be no more animatable than a raster.
Any group mapping must be explicitly validated against real ids, as in
`VS-01-COMPONENT-CONTRACT.md`. Automatic discovery is not claimed.

## 6. Verdict

Unlimited-SVG benchmark: **BLOCKED_PENDING_AUTHORIZATION**.
Classical vectoriser baseline: **NOT_AVAILABLE**.
No comparative claim is accepted until vectors B–D execute on the retained
corpus under the same inputs.
