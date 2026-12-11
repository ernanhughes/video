# VS-04 — Proposal: animation-ready vector characters

Status: proposal only. VS-03 did not execute a model or an articulated rig.

## 1. Goal

Turn the accepted component contract into characters that can be reused and
animated across shots without frame-wise generation, while preserving the
canonical `VideoProject` timeline and safe SVG profile.

## 2. Character package

A persistent vector character package should include:

- safe SVG source + SHA-256;
- explicit component map (root/head/hair/torso/arms/legs/costume/emblem);
- named anchors (hand, foot, chest, head, ground) and pivots;
- layer ordering and occlusion order;
- palette roles;
- optional attachment points for props/emblems;
- motion/pose variants with bounded transform records;
- provenance, version and digest.

No semantic group is invented from path geometry. Manual or validated
mapping only.

## 3. Motion model

Reuse existing Video IR animation for translation/scale/opacity. Add a
vector pose vocabulary only where needed:

| Pose operation | Backend |
|---|---|
| limb rotation | component transform |
| reach | arm chain transforms + anchor target |
| walk | alternating leg/arm pose cycles |
| look/turn | head/torso transforms |
| expression | component substitution (eyes/mouth) |
| prop attach | anchor + transform |
| visibility | component display state |

Native SVG/SMIL/CSS animation is a separate qualification; the default
renderer path remains per-pose rasterisation or a future native vector
renderer.

## 4. Acceptance targets

1. One character package is reused in wide, close and walking shots with
   stable identity and costume.
2. A prop is attached at an anchor and transferred between characters with
   explicit ownership state (reuse `cinematic.WorldState`).
3. A short deterministic scene (≥10 s) with movement, arm rotation, a
   costume revision and an object exchange renders to a valid MP4.
4. All assets pass the VS-01 safe profile; component maps validate; every
   revision has a structural diff and digest.
5. No frame-wise generative model is used for the character.

## 5. Risks

- Vector character quality may be stylistically limited.
- Pose variants can multiply assets; a motion/pose compiler is needed.
- Native SVG animation in FFmpeg/Remotion is unqualified.
- Perspective and deformation remain weak compared with Blender.
- Component maps are manual until a validated mapping model exists.

## 6. Stop line

Do not claim animation readiness from static component groups. Do not
replace `VideoProject`. Do not start VS-05/VS-06 automatically.
