# VS-06 — Actors, laboratory and canonical world

## 1. Maya — accepted actor reuse

Maya is the accepted VS-05 engineer, unchanged:

- rig: `assets/characters/maya-rig.svg` / `maya-rig.json`
- rig SHA-256: `c2525521…6634a5`
- 14 joints, joint limits enforced by `evaluate_pose`
- voice: Microsoft Zira Desktop
- stage scale: 0.82
- costume: night-shift uniform, silver emblem

Appearance evidence: `assets/characters/character-comparison.png`.

## 2. Theo — derived second actor

Theo is a deterministic derivative of the accepted engineer rig, not a new
model generation and not an unexplained recolour. The skeleton and pivots are
reused; appearance is changed through retained source structure:

| Distinction | Implementation |
|---|---|
| Face | darker skin tone; glasses with bridge/temples |
| Hair | brown swept hair; changed hair silhouette and shorter sideburns |
| Costume | teal field vest, amber trim, brown boots, ID card; emblem removed |
| Silhouette | service tablet attached to the left forearm |
| Height | stage scale 0.78 vs Maya 0.82 |
| Voice | Microsoft David Desktop |
| Rig | 14 joints, same hierarchy; rig SHA-256 `585953d8…d6ca52` |

Theo's source provenance is the accepted VS-05 engineer SVG; the original is
retained at `assets/source/source-engineer.svg`. The tablet prop is retained at
`assets/props/service-tablet.svg` and is also embedded in the rig.

## 3. Laboratory

Asset: `assets/environment-lab.svg` (1280×720), SHA-256 `814b2e01…62d3d4`.

- ground/floor line: **y = 562**
- doorway opening: x ≈ 86–242, y ≈ 206–562; frame and “EAST LAB” label
- terminal plate: fixed at x=970, scale 0.60, base y=562
- background equipment racks, ceiling lights, wall seams, floor seams
- no actor is keyed to the terminal's screen; the terminal is world-fixed

The environment is a 2D plate. It is not a collision mesh and has no lighting
simulation.

## 4. Staging and occlusion

| Actor | Dialogue position | Scale | Feet |
|---|---|---|---|
| Maya | x = 735 (701 after retreat) | 0.82 | y = 562 |
| Theo | enters x=105; dialogue x=396.5 (362.5 after retreat) | 0.78 | y = 562 |
| Terminal | x=970, scale 0.60, base y=562 | — | y = 562 |

- Maya's body intentionally occludes the left edge of the terminal casing; it
  does not pass through the screen. Her hand reaches the screen at
  world `(1075.6, 382.0)`.
- Theo stands clear of Maya (visual body gap ≈ 180 px at dialogue positions).
- The terminal insert (s5) is a separate 2D close composition. It is not a
  hidden 3D camera position.

## 5. Terminal states

Source: accepted VS-05 terminal plate, with bounded revisions.

| State | Screen text | Estimated text width | Use |
|---|---|---|---|
| idle | IDLE | 52.8 px | s1 before 2.2 s |
| self-updating | UPDATING | 105.6 px | s1 after 2.2 s, s2–s5 0.8 s |
| pattern-b | PATTERN B | 118.8 px | s5 after 0.8 s, s6–s7 |

Screen width is 160 px; every label fits with margin. No model regeneration was
used for the correction.

## 6. Canonical contracts

- **CharacterRef**: `characters/maya.json`, `characters/theo.json`.
- **MotionRef**: `motion/idle.json`, `walk.json`, `reach.json`, `reaction.json`,
  `listen.json`.
- **PoseTrack**: `motion/pose-track-maya-idle.json` (60 frames, 14 joints;
  contract validation track, not delivered performance).
- **ShotManifest**: 12 per-shot/actor bindings in `shot-manifests/`, including
  one actor-free terminal insert. They carry camera, motion, appearance,
  character, world and metadata.
- **WorldBlock/WorldState**: `world/world.json`; terminal/doorway/tablet
  instances; tablet held by Theo; terminal state initial/after.
- **Catalogue**: `catalogue/catalogue.json` with character, motion, environment,
  prop and recipe entries.
- **VideoProject**: `project.json`, seven scenes, 30.0 s.

The shot manifests record `renderer: "vector-svg + FFmpeg"` in metadata. The
`OutputConfig.engine` field is a legacy cinematic-contract field and is not a
claim that Blender rendered these shots.
