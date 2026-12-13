# VS-07 — Blender integration

## 1. H3 shot

`candidates/h3-blender-shot/film.mp4` — 4 s, vector actors and terminal over the
Blender laboratory, native 2× stage, authored contact shadows and door mask.

This is a genuine vector/Blender hybrid shot: the environment is a Blender RGB
render with a real depth pass and object mask, while the actors remain
persistent vector rigs.

## 2. H4 complete film

`film.mp4` extends the same hybrid composition to all seven shots and 30 s,
with native close-ups and the retained dialogue.

## 3. Passes

| Pass | Generated | Use |
|---|---|---|
| RGB | yes, 2560×1440 | background |
| Depth (Z) | yes, 2560×1440 | retained evidence; not per-pixel compositing |
| Foreground mask | yes, 2560×1440 | door-frame occlusion |
| Normals | no | not claimed |
| Shadow pass | no | not claimed |

The `.blend` file is retained; the render is deterministic from the scene and
the Python builder.

## 4. Mismatch and limits

- Vector actors are planar; the Blender room has perspective/lighting. They are
  composited, not lit by the 3D scene.
- The orthographic Blender camera and the 2D stage share a coordinate mapping,
  but this is not a full 3D projection of the actor.
- Contact shadows are authored ellipses, not Blender shadows cast by the actors.
- The Blender set is primitive geometry, not a finished art-directed lab.
