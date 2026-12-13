# VS-08S — Hybrid integration

## 1. S2 integration probe

A 3 s shot was rendered with vector actors/terminal over the generated 512
environment stretched to 2560.

- file: `candidates/s2-generated-s1/film.mp4`
- comparison: `reports/s2-integration-comparison.png`
- result: **REJECTED**

Problems:

- closed door conflicts with the entrance;
- generated monitor/terminal region does not match the terminal asset or text;
- 512 source is visibly soft at 1280;
- no depth/mask correspondence for the altered environment;
- contact shadows/foreground occlusion do not align with generated geometry.

## 2. S4 keyframe probe

- comparison: `reports/s4-keyframe-comparison.png`
- result: **REJECTED**
- reasons: identity change, missing Theo, destroyed terminal text, changed
  composition.

## 3. Selected fallback

The corrected deterministic film remains selected. No generated asset is used
in a complete production.

## 4. Conclusion

A visually attractive 512 image is not a production asset. The persistent scene
requires doorway/terminal/ground/camera correspondence and native-resolution
compatibility. The current Jeveration route does not supply those conditions in
a demonstrated, controlled way.
