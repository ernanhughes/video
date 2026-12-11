# VS-02N — Static analysis and sanitisation of rejected CHAR-001

No GPU inference was used. Raw output remains preserved; the sanitised
document is a **derived** asset, not a retroactive pass.

## 1. Raw diagnosis

`build/vs02r/runs/char001-bf16/raw.svg` (18,118 bytes):

- 216 elements, 119 paths, 440 path commands, 10 groups, 24 ids;
- one `<pattern id="stubble">` with `patternUnits`;
- duplicate ids: `neck`, `hair`;
- safe-profile errors: unsupported `<pattern>`, `patternUnits`, duplicate ids,
  recursive local reference.

The raw document is well-formed XML but not an accepted production SVG.

## 2. Sanitisation actions (conservative)

1. Remove the unsupported `<pattern>` subtree; replace `url(#stubble)` with a
   solid fallback `#8A8A8A`.
2. Rename later duplicate ids to `neck__dup2` / `hair__dup2`; references keep
   the first id (ambiguous references are not silently reassigned).
3. Re-run cycle detection; the earlier "recursive" finding was tied to the
   duplicate-id graph and disappeared after deduplication.
4. Validate the result with the accepted profile.

Result: **valid** safe SVG, 18 KB, 216 elements, 24 unique ids. Raw and
sanitised files are retained separately. A sanitised file is not a claim that
the model output was safe.

## 3. Visual / structural result

- Rendered preview preserves the portrait, navy uniform, face and emblem.
- Basic fidelity vs source: MAE **12.63/255**; note the generated background/
  stubble differs and the mask IoU is uninformative because both images fill
  the frame.
- Component map over real group ids (`uniform`, `face`, `facial-features`,
  `hair__dup2`, `collar-and-insignia`, etc.) validated.
- Bounded uniform recolour `#2C4874`: **PASS**, **0 out-of-scope changes**.
- The sanitised asset is a useful static vector portrait, not an animation
  rig.

## 4. Limits

- One artifact only; no general sanitisation guarantee.
- Pattern fallback visibly changes stubble.
- The raw model output remains unsafe and must never be rendered as-is.
- No independent human artistic review.

## 5. Verdict

Static analysis: **PASS**. Conservative sanitisation: **PASS for this
artifact**. Production qualification of the model: **NOT GRANTED**.
