# VS-05 — Performance refinement results

Recorded 2026-12-11. Branch `vs-05-performance`, built on accepted VS-04
`c2e10dc`. No new model download, no paid inference, no Ollama, no VH-10.
Canonical regression: **418 passed, 0 failed, 0 skipped** (400 at VS-04).

VS-05 is a performance stage, not a new infrastructure stage. Its claim is
narrower than “better animation”: the same accepted artwork is driven by a
refined rig, a deterministic IK solver, a contact-gated interaction, a
contact-constrained approach, and authored gaze/expression/speech channels.
Every mechanical claim below has a measurement or a framed counter-example.

## 1. Deliverables

| Artifact | Path |
|---|---|
| Refined rig (14 joints) | `examples/harness/vector-actor/v2/assets/engineer-rig-v2.svg` |
| Rig description / joints / limits | `examples/harness/vector-actor/v2/assets/rig-v2.json` |
| Rig build evidence | `examples/harness/vector-actor/v2/rig-v2-build.json` |
| Rest pose | `examples/harness/vector-actor/v2/assets/rest-pose.png` |
| IK reach fixture | `examples/harness/vector-actor/v2/assets/ik-test.png` |
| Terminal signal / ready revisions | `examples/harness/vector-actor/v2/assets/terminal-{signal,ready}.svg` |
| Main 12 s film | `examples/harness/vector-actor/v2/film.mp4` |
| Contact-constrained approach | `examples/harness/vector-actor/v2/walk-contact.mp4` |
| Three emotional clips | `examples/harness/vector-actor/v2/emotions/{excited,frightened,concealed}.mp4` |
| Emotional contact sheet | `examples/harness/vector-actor/v2/emotions/contact-sheet.png` |
| VS-04 vs VS-05 comparison | `examples/harness/vector-actor/v2/comparison.mp4` |
| Contact-frame comparison | `examples/harness/vector-actor/v2/comparison-frame.png` |
| Canonical project | `examples/harness/vector-actor/v2/project.json` |
| Production manifest | `examples/harness/vector-actor/v2/manifest.json` |
| Per-frame walk/reach/speech trace | `examples/harness/vector-actor/v2/trace.json` |
| Emotional performance spec | `examples/harness/vector-actor/v2/emotions/performance-spec.json` |
| Clean-clone rebuild report | `examples/harness/vector-actor/v2/clean-rebuild.json` |

The VS-04 baseline directory is untouched. VS-05 lives under `v2/`.

## 2. Measured evidence

### Rig and IK

- 14 joints: root, hips, torso, head; upper/lower arm and forearm per side;
  thigh, shin and foot per side. Every joint has a pivot and, where relevant,
  a recorded limit enforced by `evaluate_pose`.
- Rig SVG: 7,697 bytes, 84 elements, 30 paths, 24 groups, safe-profile valid.
- Reach target: shoulder `(316,192)`, 2-link lengths `67.05` / `63.15`
  (maximum reach `130.20`), target `(400,285)`, distance `125.33` px
  (96.3 % extension).
- Solver result: reachable, elbow `(346.26, 251.83)`, residual **0.00 px**,
  no limit violations. The hand target lands at terminal-local
  `(241.94, 213.61)`, inside the screen. Unreachable targets are reported and
  clamped for display; they are never stretched into apparent contact.

### Interaction

- The terminal is fixed in world space; it no longer follows the actor.
- The press is gated at shot-local frame **102** (3.4 s): IK reachable,
  residual ≤ 2 px, authored reach blend complete.
- The screen revision changes `SIGNAL` → `OK` only after that gate. Before the
  gate the signal asset is shown.
- Per-frame evidence is retained in `trace.json`: actor X/root Y, stance side,
  contact X, sole height, slide and swing lift for 120 walk frames; blend,
  reachability, residual, contact flag and terminal state for 120 reach
  frames; audio level and mouth openness for 36 speech frames.
- The interaction is recorded as a **press** with before/after state. A press
  is not represented as a `WorldState` pickup/release, because that would be
  semantically false. `WorldState` remains the canonical object state and is
  not mutated by this press.

### Approach / locomotion

| Measure | Value |
|---|---|
| Start → final X | 100.0 → 462.006 px |
| Duration | 4.0 s / 120 frames |
| Stance intervals | 5 |
| Foot horizontal slide, max | **0.000 px** |
| Foot vertical planting error, max | **0.000 px** |
| Swing-foot lift, max | **10.942 px** |
| Ground penetration, max | **0.060 px** |
| Root speed, mean / max | **90.5 / 95.57 px/s** |
| Root Y range | −0.459 … 7.537 px |

The root is derived from the planted foot each frame, with the sole
counter-rotated to stay level. This is endpoint planting, not a full foot-roll
gait; the 0.06 px penetration is the measured residue of the swing profile.

### Performance channels

- Gaze: independent pupils; gaze offsets up to 2.5 px during the film.
- Expressions: `neutral`, `concerned`, `surprised`, `happy`, `tense`,
  `speaking`; eyebrows, smile/tense mouth variants and mouth-open shape are
  driven by the pose.
- Speech: SAPI David, rate 2, **1.1894 s**, 52,498-byte WAV committed.
  Mouth openness is derived from the waveform RMS envelope, not from a fixed
  oscillation. Over the 36 speech frames, audio level and mouth openness
  correlate at **0.9904**. This is still amplitude-driven mouth activity,
  **not lip-sync**.

### Film and comparison

- Final film: **12.000 s, 1280×720, 30 fps, AAC audio, 225,514 bytes**,
  SHA-256 `21aa4df8…20c85f`.
- A second render of the same project is byte-identical (`reproducible: true`).
- Three emotional clips are 5.0 s each: excited 230,423 bytes, frightened
  130,248 bytes, concealed 54,209 bytes.
- A clean clone rebuilt the rig, film, walk, comparison and all three clips
  with identical SHA-256 values. See `VS-05-CLEAN-REBUILD.md`.

## 3. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **VS-05A** Rig refinement | **PASS (2D cutout)** | 14 joints, segmented arms/legs, feet, gaze pupils, mouth variants; limits enforced |
| **VS-05B** Target reaching | **PASS** | deterministic 2-link IK; reachable/unreachable/limit/singularity tests; residual 0 px at the authored target |
| **VS-05C** Object interaction | **PASS for visible, gated contact; physical contact NOT GRANTED** | hand lands on the screen; terminal revision and press record gated by measured contact; no force/finger/physics model |
| **VS-05D** Locomotion | **PASS for endpoint contact-constrained stepping; full gait NOT GRANTED** | 0 px slide, 0 px vertical planting error, 0.06 px penetration, 10.9 px lift, measured root speed; no heel/toe roll; footfalls alternate wide/together |
| **VS-05E** Performance channels | **PASS (authored)** | gaze, head/torso, expressions, mouth variants, audio-envelope mouth; no lip-sync or phoneme alignment |
| **VS-05F** Directorial intelligence | **NOT_EVALUATED** | no director model was run in this bounded stage |
| **VS-05G** Emotional performance | **PASS as authored performance; audience recognition NOT_EVALUATED** | three clips with distinct channel signatures and contact sheet; no observer study |
| **VS-05H** Production | **PASS (bounded)** | 12 s film + 3 clips + comparison + contact sheet + canonical project; static camera, simple staging |
| **VS-05I** Reliability | **PASS** | 418 tests; project validates; fresh-clone rebuild reproduces all committed media hashes |

## 4. Defects fixed from VS-04

Confirmed defects, not hypotheses:

1. **Terminal followed the actor.** VS-04 pasted the terminal relative to the
   actor's X; VS-05 pins it in world space.
2. **Terminal/actor ground and scale mismatch.** VS-04 staged the actor and
   terminal on different baselines. VS-05 uses one ground line (470 px), a
   0.62 terminal scale, and a target that lies on the screen.
3. **Screen text clipping.** VS-04 inherited clipped generated text. VS-05
   adds a bounded `set_text_layout` revision (x/y/font-size/anchor) before the
   `SIGNAL→OK` text revision.
4. **Ungated terminal state.** VS-04 changed the screen without a measured
   contact. VS-05 changes it only when IK reachability, residual, and blend
   pass the gate.
5. **Emotional arm signs folded inward.** The first VS-05 pass raised arms
   behind the torso; the signs were corrected and verified in the contact
   sheet.
6. **Mouth motion was independent of speech.** VS-04 used an approximate
   oscillation. VS-05 uses the SAPI waveform envelope over the speech window.
7. **Misleading WorldState interaction.** The first VS-05 pass reused
   pickup/release for a screen press; this was removed in favour of a typed
   press record and terminal revision.

## 5. Remaining deficiencies (confirmed)

- The rig is still a 2D cutout. Limbs are rigid groups; shoulder and hip seams
  are visible at some angles; there are no fingers or cloth deformation.
- Contact is a 2D hand ellipse against a screen rectangle. There is no
  fingertip, pressure, collision response, or rigid-body simulation.
- Walking is lateral stepping with endpoint planting. It has no heel-toe roll,
  pelvis rotation, or depth; the footfall pattern alternates wide (≈144 px)
  and together (≈1 px), so it reads as a stylized side-step/shuffle rather
  than a natural walk.
- The actor overlaps the terminal body in the contact composition, and the
  terminal overlaps the environment desk/monitor. The staging is readable but
  not spatially clean.
- The VS-05 actor is staged much larger than the VS-04 actor. The comparison
  is a like-for-like code baseline, not a like-for-like camera scale.
- Speech is amplitude-driven only. There is no lip-sync, viseme, or phoneme
  timing claim.
- Emotional differences are authored through upper-body/face channels. There
  is no observer study, recognition score, or director model.
- The 12 s film uses a static camera and three fixed 4 s shots; there are no
  cuts, reframing, or camera performance.

## 6. Hypotheses not yet verified

These are plausible but were not measured; they must not be reported as
results:

- That the raised-arm and recoil poses read as “excited” and “frightened” to
  independent viewers.
- That the side-step walk reads as locomotion rather than sliding at normal
  viewing size.
- That the larger actor improves readability without making the terminal
  interaction feel cramped.

The contact sheet and comparison exist to support a future observer study.
`blind_assessment` and `model_direction` are explicitly `NOT_EVALUATED` in
`emotions/manifest.json`.

## 7. Reproduction

```powershell
# canonical environment
cd C:\Projects\video
$env:PYTHONPATH = "src"

# rebuild rig, terminal revisions, shots, film, walk
python tools/vs05/build_rig_v2.py
python tools/vs05/build_performance.py

# emotional clips + comparison
python tools/vs05/emotions.py

# clean clone replay (run from a fresh clone)
python tools/vs05/rebuild_clean.py

# regression
python -m pytest -q
python -m video_cli.main validate examples/harness/vector-actor/v2/project.json
```

## 8. Recommendation

Accept VS-05 as a **performance-quality pass over VS-04**: the actor is more
articulated, the reach is geometric and gated, the approach is measured, the
mouth follows speech energy, and the production is reproducible from a clean
clone. Do not claim physical contact, natural gait, lip-sync, directorial
intelligence, or audience-validated emotion. VS-06 must not start
automatically; see `VS-06-PROPOSAL.md`.
