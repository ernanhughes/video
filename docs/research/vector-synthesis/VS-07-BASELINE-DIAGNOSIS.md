# VS-07 — Baseline diagnosis

The accepted V5 authored candidate and V6 model-directed candidate were
inspected before hybrid work. This is a production diagnosis, not a ranking.

## 1. Highest-impact deficiencies

| Rank | Deficiency | Evidence | Component |
|---|---|---|---|
| 1 | Flat environment and weak actor/environment integration | V5 wide shots | environment/compositing |
| 2 | Dialogue close-ups are raster crops and soften | V2/V5 s4 close-ups | camera path |
| 3 | Cutout actors remain planar; no body turn | all shots | rig/artwork |
| 4 | Contact shadows are absent/weak | V5 floor | compositing |
| 5 | No foreground occlusion in dialogue/entrance | V5 doorway | compositing |
| 6 | Retreat still root translation | V3/V5 s6 | motion |
| 7 | Director resolver only tested on known warnings | VS-06A | director |
| 8 | No generative/hybrid environment test | V5 | art direction |

## 2. VS-07 response

- Native 2x vector stage for actors, terminal and close-ups (H1/H4).
- Blender laboratory with RGB/depth/foreground mask (H3/H4).
- Authored contact shadows and door-frame occlusion (H4).
- Native coverage in s4/s6 (H4).
- Held-out director resolution set (3 valid, 6 invalid).
- H5 synthesis left unexecuted with an exact blocker.
- Retreat measured and disclosed as a limitation, not silently claimed fixed.

## 3. What was deliberately not done

- no wholesale frame generation;
- no new character or rig generation;
- no 3D actor mesh claim;
- no physical light transport or collision claim;
- no claim that mean pixel change equals quality.
