# VS-07 — Selective artistic synthesis experiment

## 1. Status

**NOT_EVALUATED.** No new Jeveration inference was run in VS-07.

## 2. Exact blocker

- The stage did not authorise new model inference; the accepted baseline and
  hybrid candidates already met the production requirement without it.
- The existing Jeveration adapter was not re-verified for protected-region
  conditioning, depth/mask inputs, or temporal reuse.
- No protected-information test (character identity, terminal text, anchors,
  occlusion) can be claimed without an actual enhanced candidate.
- No exclusive GPU lease was requested for this experiment.

This is a scope/authorisation blocker, not a claim that Jeveration is
incapable.

## 3. What was used instead

- retained raster laboratory for H2;
- Blender RGB/depth/mask for H3/H4;
- deterministic grading/compositing from VS-06A, retained as a reference.

## 4. Future protocol (VS-08/VS-09)

If authorised:

1. use one existing environment or prop, not full frames;
2. define protected regions and masks before generation;
3. make at most three attempts;
4. retain originals and all conditioning inputs;
5. measure identity/text/anchor preservation separately from appearance;
6. reject any candidate that overwrites protected information;
7. do not claim temporal coherence from independent keyframes.

No wholesale per-frame generation is permitted as a replacement for the
persistent scene.
