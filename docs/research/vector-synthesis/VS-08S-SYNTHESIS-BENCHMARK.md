# VS-08S — Synthesis benchmark

Source: `productions/awakening-synthesis-v1/synthesis.json`, raw images and
receipts.

## 1. Attempts

### S2 — depth-conditioned environment

- conditioning: Blender depth resized 512 + caption
- output: `assets/generated/s2-depth-lab.png`, 512×512
- generation: 260.27 s, receipt `R-20261213T163433-534fce`
- observations: stylized teal lab, doorway closed, generic terminal, low detail
- integration: vector actors/terminal over 512 background, 3 s probe
- verdict: **REJECTED** — doorway/terminal/depth correspondence lost, 512
  softness, no native close-up support.

### S4 — complete-frame anime probe

- input: deterministic 512 keyframe at 13.0 s
- output: `assets/generated/s4-anime-keyframe.png`, 512×512
- generation: 120.65 s, receipt `R-20261213T163922-ebf034`
- observations: Maya identity/hair/face changed, Theo cropped, terminal text
  destroyed, composition changed
- verdict: **REJECTED**; keyframe only, no temporal claim.

## 2. Budget

Maximum four attempts; two used. S1/S3 were not executed because S2 failed
geometric correspondence and S4 damaged protected information. No repeated
generation until an attractive result appeared.

## 3. Selected production

No generated asset qualified. S0 corrected deterministic film retained.

## 4. Evidence

- `reports/s2-integration-comparison.png`
- `reports/s4-keyframe-comparison.png`
- `candidates/s2-generated-s1/film.mp4`
- receipts in `receipts/`
- raw images under `assets/generated/`

## 5. Limits

- 512 resolution;
- no masked editing or depth-conditioned protected-region capability;
- no visual model;
- no temporal synthesis.
