# VS-04 — Articulated vector actor results

Recorded 2026-12-11. Built from the accepted constrained engineer; no new
model download, no paid inference, no Ollama. Canonical regression:
**400 passed, 0 failed, 0 skipped**.

## 1. What was built

`examples/harness/vector-actor/`:

- `assets/source-engineer.svg` — original accepted model-generated artwork,
  preserved byte-for-byte.
- `assets/engineer-rig.svg` — derived articulated rig: real groups wrapped
  with joint transforms; legs/shoes split; head/hair/face under a head joint;
  mouth-open ellipse added.
- `assets/rig.json` — 8 joints with pivots (root, hips, two legs, torso, two
  arms, head) and source digest.
- `assets/rig-components.json` — explicit component map over the rig groups.
- `assets/terminal-signal.svg` / `terminal-ready.svg` — terminal derived from
  the accepted constrained terminal, backdrop removed and screen state
  changed.
- `pose-sheet.png` — idle, walk-contact, point, reach, concerned, surprised,
  speaking.
- `walk-strip.png` — 12-frame continuous walk cycle.
- `walk-demo.mp4` — 2 s continuous walk, environment background.
- `project.json` — canonical 3-shot, 12 s VideoProject.
- `film.mp4` — final audiovisual performance.

## 2. Rig / articulation

| Joint | Parent | Pivot | Evidence |
|---|---|---|---|
| actor-root | — | translation | root pose |
| hips | actor-root | 256,300 | body assembly |
| leg-left-joint | hips | 248,300 | walk swing |
| leg-right-joint | hips | 264,300 | walk swing |
| torso-joint | hips | 256,300 | lean/breath |
| arm-left | torso-joint | 196,192 | point/reach |
| arm-right | torso-joint | 316,192 | point/reach |
| head-joint | torso-joint | 256,165 | concern/surprise |

Pose evaluation is deterministic: repeated evaluation of the same pose is
byte-identical. The rig and every posed SVG pass the accepted safe profile.
Invalid pivots and missing joints fail validation.

## 3. Performance

The 12-second film has three 4-second shots:

1. engineer enters and **walks** from left toward the terminal (articulated
   legs/arms, plus whole-character translation);
2. he stops, **concerned** expression, reaches toward the control; the
   terminal changes from SIGNAL to OK;
3. **surprised**, then **speaking** (approximate mouth opening) with the line
   “It answered.” (SAPI voice) and a caption.

| Evidence | Path |
|---|---|
| Final film | `film.mp4` |
| Walk demo | `walk-demo.mp4` |
| Pose sheet | `pose-sheet.png` |
| Walk strip | `walk-strip.png` |
| Project | `project.json` |
| Manifest | `manifest.json` |

Film: **12.000 s, 1280×720, 30 fps, audio**, 189,433 bytes; final render
reproduced byte-identically on a second render. Walk demo: 2 s, 60 frames.

## 4. Expressions

- `concerned`: eyebrows rotated inward, head tilt; visible in pose sheet and
  shot 2.
- `surprised`: eyebrows raised, mouth open; shot 3.
- `speaking`: mouth-open ellipse animated; **approximate mouth movement, not
  lip-sync**.
- Emblem and badge remain persistent components; badge rotation is a bounded
  revision, not a regenerated appearance.

## 5. Object interaction and world state

The terminal is a persistent generated asset with its backdrop removed and
screen text changed by bounded component revision. The actor reaches toward
the control; the terminal switches SIGNAL→OK. A canonical
`cinematic.WorldState` records the press as a symbolic pickup/release of
`terminal-control` by `engineer`.

This is a **visible 2D reach + symbolic state transition**, not a rigged hand
contact or physical button simulation.

## 6. Resource measurements

| Measure | Value |
|---|---|
| Pose sheet (7 poses) | 0.75 s |
| Walk demo generation | 5.72 s |
| Walk encode | 0.39 s |
| Shot 1/2/3 generation | 11.6 / 10.3 / 13.3 s |
| Final VideoProject render | 1.53 s |
| Total build | 46.0 s |
| Frames | 60 walk + 360 shot frames |
| Peak GPU | none (CPU/rsvg/PIL/FFmpeg) |

## 7. Reproducibility

- Source artwork preserved with SHA-256 in `rig-build.json`.
- Rig source digest verified before every pose.
- Same pose → identical SVG; same project → byte-identical final film.
- Canonical `venv/` used; no new model dependencies.

## 8. Deficiencies (honest)

- 2D cutout rig, not a skeletal/mesh rig; limbs are rigid groups.
- Shoulder/hip seams and arm shapes can look pasted; the badge/arm rotations
  are small.
- Walking is in-place articulation plus translation, not foot-contact IK;
  feet can slide/floating relative to ground.
- Reach does not land precisely on the control; terminal state is symbolic.
- Speaking is approximate mouth opening; **no lip-sync**.
- No independent eye gaze, fingers, cloth or facial deformation.
- Film staging is simple; the terminal asset's screen text inherited a
  generated clipping defect (SIGNAL/OK sizing) that was not regenerated.

## 9. Verdicts

| Area | Verdict |
|---|---|
| Articulated SVG character | **PASS (2D cutout)** |
| Rig hierarchy/pivots | **PASS (validated)** |
| Continuous walking | **PASS (articulated in-place + translation)** |
| Point/reach gestures | **PASS (approximate)** |
| Facial expression controls | **PASS (eyebrows + mouth open)** |
| Lip-sync | **NOT_EVALUATED** |
| Persistent costume/emblem | **PASS (component map)** |
| Object interaction | **PASS symbolic + visible reach; geometry approximate** |
| Actor reuse across ≥3 shots | **PASS** |
| 10–15 s animated scene | **PASS (12 s)** |
| Reproducibility | **PASS** |
| Production quality | **NOT GRANTED — performance is functional, not polished** |

No VS-05 work was started. The next stage should improve motion/performance
intelligence rather than add more infrastructure.
