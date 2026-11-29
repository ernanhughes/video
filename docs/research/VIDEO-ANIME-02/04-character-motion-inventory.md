# 04 — Character and Motion Inventory

## Character `aria@v1` (procedural-anime-puppet)

Skeleton (12 bones): `root, hips, spine, head, upper_arm.L/R, forearm.L/R, thigh.L/R, shin.L/R`. Hierarchy: root→hips→{spine→{head, upper_arm.L/R→forearm.L/R}, thigh.L/R→shin.L/R}.

| Part | Mesh | Bone | Costume variants |
| ---- | ---- | ---- | ---------------- |
| Pelvis | cube 0.30×0.20×0.16 | hips | pants (both) |
| Torso | cylinder r0.21/0.24 h0.42/0.46 | spine | casual sky-blue / winter red (mesh swap) |
| Head | sphere r0.21, scaled | head | skin (both) |
| Hair | cap sphere + back box + 2 side locks | head | brown (both) |
| Eyes | white + pupil spheres ×2 | head | both |
| Scarf + tail | torus + box | spine | winter only (hidden otherwise) |
| Upper arms | cylinders + sleeve variants | upper_arm.L/R | sleeve matches costume |
| Forearms + hands | cylinders + spheres | forearm.L/R | skin (both) |
| Thighs | cylinders (extended for joint overlap) | thigh.L/R | navy pants (both) |
| Shins | cylinders (extended) | shin.L/R | skin casual / navy winter |
| Shoes | boxes | shin.L/R | brown (both) |

Costumes: `casual` (blue top, skin shins), `winter` (red coat meshes, red sleeves, navy shins, scarf + tail). The winter change is a **genuine garment replacement** (torso/shin meshes swapped, scarf meshes added), not a recolor — verified on contact sheet.

## Motion `walk-relaxed@v1` (procedural-walk)

- 48 frames @24 fps = 2.0 s; 2 full gait cycles; traveling root x −1.1→+1.1 with ±0.03 bob.
- Thigh swing ±0.55 rad opposite phase; knee flexion clamped ≥ small (backward only); arm swing ±0.30 opposite phase; fixed elbow −0.25; head counter-bob 0.04. Linear interpolation.
- Source skeleton == target skeleton (12-bone puppet rig). Retargeting across topologies is explicitly ANIME-03 scope; this stage proves motion/character separation (same clip drives 4 shots unchanged).

## Inventory counts

Characters: 1 (aria@v1). Costumes: 2. Motions: 1. Environments: 2 (ground-plane-neutral, street-dusk). Cameras: 2 (camA-front static, camB-side-pushin). Shots: 4 manifests.
