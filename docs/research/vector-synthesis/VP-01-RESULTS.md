# VP-01 — The Corridor

Recorded 2026-12-13. Branch `vp-01-independent-production`. An 82-second
independent production adapted from *Techno Prophet*, chapter 8, using the
accepted 2D cutout rig, vector environment, offline speech and deterministic
compositor. No generative image or video model was used.

**Selected film:** `productions/vp-01/film-corrected.mp4`  
SHA-256 `7ce83c0c…b67b95`, 82.0 s, 1280×720, 30 fps, 3,640,941 bytes.

The initial candidate is retained as `film-initial.mp4`
(SHA-256 `f7efd1ad…9f2e80`). A first correction pass is retained as
`candidates/corrected-pass1/film.mp4` (SHA-256 `048416ec…678e38`). The
corrected film is the production cut.

Canonical regression: **483 passed** (468 at VS-08S; 15 new VP-01 tests).

## 1. What was produced

A two-character scene in a university corridor outside a lecture hall. Victor
Volker stops at a window overlooking eucalyptus and lawn; Julia Chen answers
his questions about the limiting factor for a self-correcting system. The
exchange moves from technical explanation to a quiet instruction: deny the
idea contact with the world, make the work unsafe to stand beside, and keep
Julia in the role of interpreter. Volker walks away; Julia remains.

The film has 11 shots, 15 retained source lines, two persistent actors and a
new persistent environment. The model director proposed the 11-shot 82-second
coverage in one capability-grounded call; all proposed actions resolved to
existing capabilities.

## 2. Source

* Book: *Techno Prophet* by Ernan Hughes.
* Chapter: 8, “The Lecture”.
* Repository: `https://github.com/ernanhughes/techno-prophet.git`.
* Commit: `517673a56fb956bf7c1ae5b29aee999c30c026dd`.
* Chapter SHA-256: `ca5c9812…4c722c`.
* Corridor excerpt SHA-256: `f0db3ff1…f0260`.

The configured local Writer project root (`C:\books\techno-prophet`) was absent.
The public repository at the pinned commit was used as the authoritative
available source. The full chapter and the corridor excerpt are retained. The
selected dialogue is verbatim; intervening technical exchanges and the carriage
scene were omitted and recorded. No new dialogue was invented.

## 3. Capability transfer

| Class | Count | Meaning |
|---|---:|---|
| Supported | 13 | direct reuse or new configuration |
| Requires adaptation | 2 | authored performance/gaze timing on existing channels |
| Unsupported | 5 | reverse stepping, lip-sync, deformable face, collision, 3D orientation |
| New general capabilities | 0 | no new renderer, motion system or asset framework |
| Scene-specific implementations | 2 | corridor blocking coordinates; Julia's rigid notebook accessory |

The existing NarrativeExport compiler compiled the unseen 15-line narrative
without Awakening character or object conditionals. It required a larger
caption limit for one long line and produced a 17-shot, 82-second panel
project. The panel animatic render was not produced because the generated
FFmpeg command exceeded the Windows command-line length; the compiled project
is retained as evidence.

## 4. Director

One free Worker call to `opencode/mimo-v2.6-flash-free` returned valid JSON:
11 shots, 82.0 s, no unsupported actions. Five unsupported requests were
explicitly retained and not executed: ambient crowd audio, cloth/hair motion,
visible students, true depth separation and literal room ownership. The
director’s s4 close-up was executed with a micro-cut to Julia for “Contact.”;
the s9 over-shoulder proposal was executed as a medium with Julia at the frame
edge because no back-view actor art exists. These substitutions are recorded.

## 5. Diagnostics and corrections

Three production-specific findings were selected and corrected:

| ID | Symptom | Component | Result |
|---|---|---|---|
| F-01 | Julia’s face intruded at the edge of Volker’s s4/s10 close-ups | camera/compositing | corrected; crop shifted right |
| F-02 | walking shadow centred between ankles instead of the planted foot | compositing | corrected; support-foot shadow |
| F-03 | final wide cut away before Volker cleared frame | motion/editing | corrected; faster walk, later cut |

The walking-shadow offset reached 132 px (stage) before correction and 0 px
after. The close-up intrusion was 16.3 px before and 0 px after. The final-exit
visible width was 258.5 px before and 0 px after. Initial, first-pass and final
candidates are retained. A full vector clean rebuild (1,380.7 s) reproduced the
selected film byte-for-byte, including all 11 shot hashes.

The new-production diagnostic transfer used 10 frozen fixtures: four clean
controls, four defects, one ambiguous spacing case and one unsupported
correction. One capability-grounded free Worker call returned valid JSON and
scored 10/10 defect detection, 10/10 strict component attribution, 6/6
actionable defect cases, 0 unsupported operations proposed as corrections and
correct rejection of the reverse-stepping proposal. The same agent constructed
the fixtures and prompt, so this is development transfer evidence, not
independent generalisation.

## 6. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **VP-01A Independent source** | **PASS** | pinned public book chapter; different setting and characters |
| **VP-01B Narrative fidelity** | **PASS** | 15 verbatim lines, speaker attribution and order preserved; omissions recorded |
| **VP-01C Persistent actors** | **PASS** | Julia and Volker on accepted rig contract, distinct artwork/palette/scale/voice |
| **VP-01D Art-directed environment** | **PASS** | new 2560×1440 corridor with window, doors, bench, light and foreground pillar |
| **VP-01E Capability transfer** | **PASS with limits** | 0 new general capabilities; 2 scene-specific configurations; compiler caption limit |
| **VP-01F Model direction** | **PASS** | valid 11-shot proposal, all actions resolved, unsupported requests retained |
| **VP-01G Complete production** | **PASS** | actual 82 s audiovisual film, 1280×720, 30 fps, AAC audio |
| **VP-01H Diagnostic transfer** | **PASS with qualification** | 10/10 component and 6/6 actionable; same-agent fixture construction |
| **VP-01I Regression** | **PASS** | Awakening corrected film unchanged, SHA-256 `424654a4…b0285b` |
| **VP-01J Reliability** | **PASS** | 483 tests; full vector rebuild reproduced the selected film byte-for-byte (`7ce83c0c…b67b95`) |
| **VP-01K Artistic assessment** | **NOT_EVALUATED** | blind package retained; no human observer |

**Artistic quality: NOT QUALIFIED. Perceived emotion and audience preference:
NOT_EVALUATED.**

## 7. Honest limits

- The actors remain rigid 2D cutouts. Mouth activity is amplitude-driven, not
  lip-sync. Faces do not deform.
- No vision-language observation model was executed. Deterministic checks and
  visual inspection of stills were used.
- The source excerpt omits substantial material from the chapter; the film is a
  cinematic adaptation, not a complete adaptation of the chapter.
- The diagnostic transfer is a development check by the same agent that built
  the fixtures. It does not establish independent generalisation.
- The panel animatic from the generic compiler was not rendered because the
  FFmpeg command exceeded the Windows command-line limit.
- The clean rebuild is a vector rerender from retained assets, not model
  regeneration.
- The Awakening shoulder-seam finding F-01 remains open for the old artwork; it
  was not claimed fixed by this production.
- The s8 two-shot remains tight; the actors’ arms overlap. True lateral
  restaging is not supported and was not implemented.
- No human has assessed either cut.

## 8. Recommendation

Use this production as the first independent corpus entry. Do not start VP-02
automatically. The next production should test a different interaction and a
different environment while preserving the same rig, motion and compositor
contracts. The highest-value specialist work is now character performance and
orientation, not another complete-frame synthesis attempt.



