# VS-07 — Resource profile

Measured on the canonical Windows host, 2026-12-13. Unknown values are marked
unknown. No model inference was run for VS-07.

## 1. Media

| Item | Value |
|---|---|
| H4 film | 1,969,106 bytes, 30.000 s, 1280×720, 30 fps, H.264/AAC |
| H2 shot | 3 s, 110,808 bytes |
| H3 shot | 4 s, 273,790 bytes |
| Blender RGB/depth/mask | 2560×1440 each |
| Blender scene | 825,706-byte `.blend` |
| Native comparison | 1280×390 pair |

## 2. Blender

| Step | Wall time |
|---|---|
| RGB 2560×1440 | 41.5 s |
| Depth Z pass | 1.96 s |
| Foreground mask | 0.72 s |
| **Total Blender pass** | **≈44.2 s** |

EEVEE Next, 64 samples. Peak GPU memory not instrumented. Blender scene and
Python builder are retained.

## 3. Vector/hybrid build

| Step | Wall time |
|---|---|
| H4 initial full build (900 frames, 2× stage) | 645.06 s |
| H4 close-up repair + project render | 262.66 s |
| H4 clean rebuild | **542.11 s** |
| H1 native comparison | unknown (short) |
| H2 raster shot | unknown (short) |
| H3 Blender shot | unknown (short) |

H2/H3 are included in the initial candidate build but were not separately
instrumented. No invented numbers are supplied.

## 4. Regression

- Full suite: **453 passed** (to be confirmed at final acceptance run).
- `VideoProject` validation for H4: `OK`.
- Clean rebuild: **PASS**, no dirty files.

## 5. Model/economics

- model calls: **0** in VS-07;
- checkpoint downloads: **0**;
- paid inference: **0**;
- Ollama: **0**;
- H5 Jeveration: not run, no cost.

## 6. One-time vs repeated

One-time: Blender scene, RGB/depth/mask, actor rigs, terminal states, retained
audio, camera/layer manifests.

Repeated: actor SVG evaluation, 2× compositing/crop, Blender plate reuse,
FFmpeg encoding, project render.

The dominant cost is per-frame vector rasterisation/compositing at 2×, not
model inference.
