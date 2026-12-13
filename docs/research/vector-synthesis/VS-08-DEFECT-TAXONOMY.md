# VS-08 — Defect taxonomy and finding contract

## 1. Categories and evidence

| Category | Deterministic detector | Visual/model | Actual evidence |
|---|---|---|---|
| Artwork | emblem/component presence | seam/appearance | F-01 seam |
| Rig | joint/limits/attachment | deformation | F-01 |
| Motion | ground, foot, discontinuity | naturalness | F-03 |
| Interaction | IK reach/contact | contact plausibility | benchmark |
| Camera | clipping/framing/native detail | composition | native metric |
| World | positions/state/overlap | spatial coherence | manifest |
| Compositing | shadow/mask/layer order | integration | F-02/F-04 |
| Dialogue | speaker/text/audio timing | attribution | benchmark |
| Performance | mouth/gaze/gesture | acting | benchmark |
| Director | supported camera/action | intent | generalisation |
| Synthesis | identity/text preservation | appearance | not run |
| Production | assets/media/reproducibility | — | project tests |

## 2. Finding contract

`diagnostics/findings.json` records: stable id, production/film digest, shot,
frame interval, coordinate space, region, symptom, expected condition, evidence
artifacts, detection mechanism, measured result, severity, certainty, suspected
component, alternatives, verification, lifecycle.

## 3. Lifecycle

Observed → diagnosed → correction proposed → rendered → verified/rejected →
human review pending/accepted. A revision alone does not mark a finding fixed.

## 4. Abstention

The benchmark detectors return a binary defect decision; unsupported cases are
reported as unsupported rather than forced. Model uncertainty is retained.
