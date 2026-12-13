# VS-07 — Native-resolution vector camera

## 1. Path

The accepted 1280 stage was replaced in H4 with a **2560×1440 native stage**:

- vector actors rendered at 2× local scale;
- vector terminal rendered from the 1024 source and placed at 2×;
- Blender background at 2560×1440;
- camera crops evaluated on the 2560 stage, then resized to 1280×720.

This is a 2D orthographic camera crop, not a 3D camera rotation. It avoids
upscaling an already rasterised 1280 frame.

## 2. Matched comparison

`reports/native-vs-crop.png`:

- left: accepted raster crop of the same actor/pose/terminal at 1280;
- right: native 2x render of the same composition;
- same actor pose, terminal state and camera center/zoom.

Measured edge variance (FIND_EDGES variance):

| Path | Variance |
|---|---|
| Raster crop | **190.28** |
| Native 2x | **371.59** |

This shows more high-frequency detail in the native path; it is not a
perceptual quality score.

## 3. H4 framing

- s4 Maya close-up: zoom 2.20, centre (980, 330).
- s4 Theo close-up: zoom 2.00–2.10, centre (580, 330).
- s6 Theo close-up: zoom 2.00; Maya reaction: 2.20.
- s7 push-in: 1.0→1.2 at 2D crop level.

Native close-ups expose cutout seams and flat faces more clearly. This is a
real trade-off, not a defect hidden by the native path.

## 4. Limits

- The environment is Blender RGB; native vector rendering does not increase
  its source detail.
- 2D crop/scale is not equivalent to a 3D camera transform.
- Close-ups are still planar cutout art.
