# VS-07 — Production comparison

## 1. Candidates

| ID | Production | Duration | Role |
|---|---|---|---|
| H0 | V5 combined authored | 30 s | accepted reference |
| H1 | native vs raster shot | — | matched camera detail comparison |
| H2 | vector + raster lab | 3 s | raster integration shot |
| H3 | vector + Blender lab | 4 s | Blender integration shot |
| H4 | complete hybrid | 30 s | selected production |

## 2. Matched comparison

`reports/native-vs-crop.png` is the controlled comparison:

- same actor, pose, terminal state and framing;
- same vector environment;
- only the camera evaluation path differs (1280 raster crop vs 2560 native).

Edge variance: native **371.59**, raster **190.28**. This is a detail metric,
not preference.

H0 vs H4 is **not** a matched comparison: H4 changes framing, performance and
environment. It is a production comparison, not an isolated component study.

## 3. Hybrid integration

- H2: vector actors over a retained 1280 raster plate; no shadows/occlusion.
- H3: vector actors over Blender RGB, with depth/mask retained.
- H4: full 30 s; native close-ups, Blender background, shadows, door mask,
  retained dialogue.

## 4. What is visibly different

- Blender background adds wall/floor perspective, lighting falloff and
  equipment separation.
- Native close-ups retain edge detail; raster crops soften.
- Door mask gives one genuine foreground occlusion.
- Authored contact shadows reduce floating.

## 5. What is not established

- H4 is not proven artistically superior to H0.
- The Blender set is not detailed art direction.
- No human preference; blind package is retained but unscored.
- No parallax or true 3D actor integration.
- H5 synthesis was not run.

## 6. Verdict

**Production comparison is meaningful but not a controlled quality experiment
for the complete films.** Only H1 is a matched camera comparison.
