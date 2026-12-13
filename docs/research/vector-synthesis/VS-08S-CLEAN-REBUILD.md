# VS-08S — Clean rebuild

## 1. Selected production

No synthesized asset qualified. The selected film is the VS-08 corrected
deterministic hybrid:

`productions/awakening-hybrid-v2/film-corrected.mp4`

The VS-08 clean-clone rebuild at `7391646` produced the same SHA-256
`424654a4…b0285b` with no media changes. VS-08S does not alter that film or its
inputs.

## 2. Synthesis evidence

Generated S2/S4 images, receipts and the 3 s S2 integration probe are retained
as experimental artifacts. They are not production inputs and are not part of
the clean rebuild gate.

## 3. What is not claimed

- clean rebuild of Jeveration generation (nondeterministic inference; not
  rerun);
- clean rebuild of the Blender scene (retained RGB/depth/mask used);
- synthesis-enhanced complete film (none qualified);
- artistic quality.

## 4. Regression

- Full suite: **468 passed**.
- Selected corrected film unchanged and validated.
