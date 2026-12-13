# VS-07 — Hybrid scene and compositing

## 1. Layers

`productions/awakening-hybrid-v1/layers.json` records:

| Layer | Source | Role |
|---|---|---|
| background | `assets/blender/lab-rgb-2560.png` | Blender RGB laboratory |
| depth | `assets/blender/lab-depth-2560.png` | Z pass mapped to 0–1 |
| foreground door | `assets/blender/lab-foreground-mask-2560.png` | authored object mask |
| terminal | `assets/terminal/terminal-*.svg` | vector prop states |
| actors | `assets/characters/*-rig.svg` | vector cutouts |
| shadows | procedural | authored ground ellipses |

Ordering is explicit 2D layering. It is **not** geometry-derived depth and does
not establish 3D spatial truth.

## 2. Blender scene

- Blender 4.5.16 LTS, EEVEE Next, 64 samples.
- Orthographic camera, 12.8 m width, 100 px/m at 1280; 200 px/m at 2560.
- Room: floor, back/side walls, doorway, desk, racks, ceiling strips.
- Passes actually rendered: **RGB, depth, foreground object mask**.
- Normals and a separate shadow pass were not generated and are not claimed.
- `.blend` retained at `assets/blender/awakening-lab.blend`.

## 3. Ground alignment

- Stage ground line y=562 at 1280; Blender floor plane maps to the same line.
- Actor feet at y=562; terminal base at y=562.
- Contact shadows are authored ellipses at each actor root, blurred; they are
  not physically accurate light transport.

## 4. Foreground occlusion

The door-frame mask is composited after the actors and before the terminal in
H4. It demonstrates a genuine occlusion at the doorway. The mask is authored
from the Blender foreground collection; it is not a full collision system.

## 5. Camera relationship

The Blender camera is static orthographic. H4's push-in is a 2D crop/scale, not
a Blender camera animation. No parallax experiment was executed; this is
reported as `NOT_EVALUATED`, not silently claimed.

## 6. Limits

- 2D actors do not receive Blender lighting or cast true shadows.
- The depth pass is generated but not used for per-pixel actor occlusion.
- The room is primitives, not detailed art direction.
- Door mask alignment is checked visually, not with a formal temporal metric.
