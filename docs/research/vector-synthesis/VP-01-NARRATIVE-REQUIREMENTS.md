# VP-01 — Narrative requirements

Source: `productions/vp-01/source/source.json`. The frozen narrative export is
`productions/vp-01/narrative.json`.

## 1. Frozen narrative facts

- Book: *Techno Prophet*, chapter 8, “The Lecture”.
- Selected passage: corridor outside the lecture hall.
- Characters present: Julia Chen and Victor Volker.
- Offscreen: Sultan and students in the lecture hall.
- Environment: university corridor, late afternoon; large window overlooking
  eucalyptus and lawn; lecture-hall doors; bench.
- Initial state: Volker stops at the window; Julia stands a half-step behind.
- Final state: Volker has instructed Julia that her role is interpretation, not
  advocacy, and walks away; Julia remains.
- Causal change: Julia answers a technical question precisely, and Volker turns
  the answer into a plan to deny the idea contact with the world.

## 2. Requirement ledger

| ID | Requirement | Classification | Evidence |
|---|---|---|---|
| R-01 | Source identity and provenance | supported | `source/source.json` |
| R-02 | Julia present and identifiable | supported | `characters/julia-rig.svg` |
| R-03 | Volker present and identifiable | supported | `characters/volker-rig.svg` |
| R-04 | Corridor outside lecture hall | supported | `assets/corridor.svg` |
| R-05 | Window with eucalyptus and lawn | supported | `assets/corridor.svg` |
| R-06 | Fifteen retained dialogue lines | supported | `audio/dialogue.json` |
| R-07 | Speaker attribution | supported | `audio/dialogue.json` |
| R-08 | Volker controls; Julia recognises complicity | requires adaptation | authored gaze/posture/timing |
| R-09 | Walk, stop, turn, final exit | supported | `shots/corrected/s1.mp4`, `s7.mp4`, `s11.mp4` |
| R-10 | Julia carries a notebook | supported | rigid accessory in `julia-rig.svg` |
| R-11 | Eyeline and reaction timing | requires adaptation | gaze/head channels |
| R-12 | Narrative order of retained lines | supported | `timeline.json` |
| R-13 | Volker walks away; Julia remains | supported | `film-corrected.mp4` closing |
| R-14 | No physical contact or object transfer | supported | not required by excerpt |
| R-15 | 60–90 second runtime | supported | 82.0 s measured |
| R-16 | Reverse stepping | unsupported | not required; F-03 Awakening remains open |
| R-17 | True lip-sync | unsupported | amplitude mouth only |
| R-18 | Photoreal facial performance | unsupported | cutout expression channels |
| R-19 | Physical collision / 3D orientation | unsupported | 2D layer ordering only |
| R-20 | Complete-frame generative synthesis | unsupported | suspended after VS-08S |

Counts: **13 supported, 2 requires adaptation, 5 unsupported**.

## 3. Dialogue retained

The 15 retained lines are listed in `audio/dialogue.json` with source line
numbers. d09 and d12 combine adjacent source sentences across omitted
narration; this is marked `combined` in `source/source.json`. The following
material was omitted and recorded rather than silently rewritten:

- hardware-scale exchange;
- update-path exchange;
- academic-containment exchange;
- Julia’s interior policy catalogue;
- Julia’s interpretation of the cage;
- carriage scene.

## 4. What counts as evidence

A caption saying “Julia reacts” is not evidence that she reacted. Evidence is a
rendered frame, a shot file, a measured motion trace, a dialogue WAV and a
speaker-attribution check. The film is the primary evidence; the JSON records
are the audit trail.
