# VS-08 — Baseline diagnosis

Baseline: accepted H4 hybrid film `29419981…30dd6c`. Findings are in
`productions/awakening-hybrid-v2/diagnostics/findings.json`.

## 1. Actual findings

- **F-01** (s4 13.0 s): native close-up exposes a hard shoulder/arm seam. A
  shoulder-cap correction was attempted and rejected as new visible artifacts.
- **F-02** (s6 22.5 s): authored shadow centre x=910.9 vs foot centre x=923.7
  (12.8 px offset). Component: compositing. Corrected.
- **F-03** (s6 22.1–23.0 s): 34 px root retreat, no planted-foot constraint.
  Component: motion. Correction rejected/limitation.
- **F-04** (s6): desk-front foreground omitted from H4 mask. Component:
  compositing. Corrected with a Blender desk-front mask; hand clearance 137.5 px.

## 2. Symptom vs diagnosis

Each finding retains:

- observed symptom and frame evidence;
- expected condition;
- measured result where available;
- suspected component and alternatives;
- certainty and verification;
- lifecycle and correction.

No finding claims a cause solely from a filename or previous hypothesis.

## 3. Not found / not claimed

- no evidence that all 900 frames are temporally consistent;
- no human-observed quality defects;
- no generative synthesis defect (H5 not run);
- no proof that the model diagnosis is broadly reliable.
