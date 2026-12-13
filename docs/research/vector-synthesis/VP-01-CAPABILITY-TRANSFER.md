# VP-01 — Capability transfer

## 1. Frozen inventory

The pre-production inventory is `productions/vp-01/capability-inventory.json`.
It records the actual mechanisms inspected before new scene work:

- NarrativeExport v0.2 and FilmCompiler;
- 14-joint 2D cutout ActorRig and VectorPose;
- contact-constrained walk and idle;
- performance recipes (gaze, posture, expression);
- native SVG rendering;
- hybrid vector/raster compositing and foot shadows;
- offline SAPI dialogue and amplitude mouth;
- deterministic findings and bounded corrections;
- Worker capability-grounded direction;
- VideoProject publication and media probe.

Unsupported: reverse stepping, true lip-sync, deformable face, physical
collision, full 3D orientation and complete-frame generative synthesis.

## 2. Transfer measurement

| Class | Count | Examples |
|---|---:|---|
| A. Direct reuse | 8 | rig, walk, recipes, SVG renderer, compositor, SAPI, findings, VideoProject |
| B. New configuration | 4 | new actor artwork on rig, new corridor SVG, new narrative export, new shot timeline |
| C. New artwork | 2 | Julia and Volker |
| D. General capability extension | 0 | none |
| E. Scene-specific implementation | 2 | corridor blocking coordinates; Julia’s rigid notebook accessory |
| F. Unsupported requirement | 5 | reverse stepping, lip-sync, deformable face, collision, 3D orientation |

The production did **not** add a new renderer, motion system, asset framework,
world-state model or compiler. The scene-specific work is configuration and
artwork, not a new production architecture.

## 3. Compiler behaviour on an unseen narrative

The generic compiler accepted the new narrative without Awakening character or
object conditionals. One long line exceeded the default caption limit
(161 characters vs 110). The compile succeeded with `max_caption_chars=220`
and produced a 17-shot, 82.0-second panel project. This is a configuration
limit, not a scene-specific hardcode. The compile used the public
`CompileOptions`, `FilmCompiler`, `FixtureSpeech` and `TemplatePanels` APIs;
the resulting project is `productions/vp-01/compiled/project.json`.

The panel animatic was not rendered because the FFmpeg command for 17 scenes
exceeded the Windows command-line length. The compiled project is retained at
`productions/vp-01/compiled/`. This is a tooling limitation, not a narrative
compiler failure.

## 4. Director transfer

The director prompt supplied the frozen narrative, actual actor/environment
capabilities, supported actions and unsupported operations. The model returned
valid JSON with 11 shots, 82.0 s and no unsupported actions. All proposed
actions resolved to existing capabilities. The model’s five unsupported
requests were retained and not executed.

This is a genuine transfer improvement over a generic prompt: the proposal was
executable without a scene-specific translator.

## 5. Diagnostic transfer

The new-production benchmark contains 10 frozen fixtures: 4 clean controls, 4
defects, 1 ambiguous spacing case and 1 unsupported correction. One
capability-grounded call returned valid JSON and scored:

- defect detection **10/10**;
- strict component attribution **10/10**;
- actionable defect cases **6/6**;
- unsupported operations proposed as corrections **0**;
- missing capabilities named **3**;
- V-10 reverse-stepping correction rejected **yes**;
- raw structured output valid **yes**.

The same agent built the fixtures and prompt. This is development transfer
evidence, not independent generalisation.

## 6. What transferred and what did not

Transferred:

- the actor rig and pose evaluator;
- contact-constrained walk;
- gaze/expression recipes;
- SVG rendering and compositing;
- SAPI dialogue and amplitude mouth;
- finding/correction lifecycle;
- VideoProject rendering;
- capability-grounded direction.

Did not transfer:

- back-view actor art (s9 over-shoulder became a medium);
- true lateral restaging for the tight s8 two-shot;
- panel animatic rendering at 17 scenes due to command length;
- lip-sync, facial deformation and 3D orientation.

## 7. Cost of the production

The production required new artwork, environment, narrative configuration and
direction, but no new general-purpose subsystem. The measured production curve
is therefore favourable: the next film should need less engineering than the
first, provided its interaction and orientation requirements remain inside the
same rig contract.
