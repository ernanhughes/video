# VS-05 — Performance, channels and production

This note describes what the 12 s film and the three emotional clips actually
show. Intended emotion is kept separate from observable channels.

## 1. Film

`v2/film.mp4`: 12.000 s, 1280×720, 30 fps, AAC audio, 225,514 bytes,
SHA-256 `21aa4df8…20c85f`. Validated as a canonical `VideoProject`
(`python -m video_cli.main validate …` → `OK`). A second render is
byte-identical.

| Shot | Time | Content | Evidence |
|---|---|---|---|
| 1 | 0–4 s | actor approaches the fixed terminal with contact-constrained stepping | `walk-contact.mp4`, walk metrics |
| 2 | 4–8 s | gaze/concern, target-directed IK reach, contact at 3.4 s local, screen `SIGNAL→OK` | `manifest.json` contact gate, `comparison-frame.png` |
| 3 | 8–12 s | surprise, then speech-shaped mouth follows the SAPI envelope; then a smile | `speech` block, audio track |

Captions are part of the canonical project text layers, not baked into the
shot frames.

### Staging change

| Item | VS-04 | VS-05 |
|---|---|---|
| Actor size | ~280 px tall in frame | ~480 px tall |
| Terminal | relative to actor X; different baseline | fixed world X; scale 0.62; base on 470 px ground |
| Contact | approximate reach | IK target on screen, residual 0 px |
| Screen text | clipped generated text | layout revision before `SIGNAL→OK` |

The size change is intentional for readability. It also means the VS-04/VS-05
comparison is a code/performance comparison, not a matched-camera comparison.

## 2. Interaction semantics

- The terminal is an accepted generated asset with its backdrop removed by
  bounded visibility revisions.
- The screen text is corrected by a bounded `set_text_layout` revision, then
  changed by `update_text` only after the contact gate.
- The press is recorded as:

```
type          press
control       terminal-control
anchor        screen
state_before  SIGNAL
state_after   OK
gate          IK reachable + residual <= 2 px + full blend
```

A press is not a pickup. `WorldState` remains the canonical object-state
contract, but it is not mutated with a misleading pickup/release pair for this
interaction.

## 3. Channel evidence

### Gaze and expression

Pupils are independent and translated by `VectorPose.gaze`. The face supports
`neutral`, `concerned`, `surprised`, `happy`, `tense` and `speaking`.
`concerned` rotates the eyebrows inward; `surprised` raises them and opens the
mouth; `happy`/`tense` swap in dedicated mouth shapes.

### Speech

- WAV: `assets/voice-line.wav`, 52,498 bytes, 1.1894 s, SAPI David rate 2.
- Mouth openness is computed from per-frame RMS of that WAV:
  `0.05` below a 0.12 level gate, otherwise `0.2 + 0.8 · level`.
- Over 36 speech frames: audio level range 0.0–1.0, mouth range 0.05–1.0,
  correlation **0.9904**.
- The mouth stops tracking the envelope after the speech window; it does not
  claim phoneme alignment or lip-sync.

### Emotional clips

`emotions/contact-sheet.png` shows two moments per clip. The channel ranges in
`emotions/manifest.json` are:

| Clip | Upper arm max | Forearm max | Torso | Head | Gaze | Root offset | Expressions |
|---|---|---|---|---|---|---|---|
| excited | 93° | 15° | −2…2° | −3…3° | 2.24 px | 2.5 px | happy |
| frightened | 68° | 45° | −8° | −10° | 2.5 px | 5.5 px | tense |
| concealed | 40° | 28° | −3…2° | −5…2° | 2.24 px | 0 px | surprised → tense → neutral |

These are authored poses. `blind_assessment` and `model_direction` are
`NOT_EVALUATED`; no observer study was run.

## 4. Production quality

What is visibly better than VS-04:

- elbows and knees articulate; arms no longer swing as single sticks;
- the right hand reaches a real screen point and the terminal answers after
  that contact;
- the terminal no longer slides with the actor;
- screen text fits;
- the mouth follows the actual speech energy;
- three distinct emotional clips and a side-by-side comparison exist.

What is still visibly limited:

- 2D cutout seams at shoulders/hips; rigid sleeves and trousers;
- the hand is an ellipse without fingers;
- the actor overlaps the terminal and the terminal overlaps the environment
  desk/monitor;
- the approach is a stylized side-step; feet alternate wide/together;
- facial motion is small at the full-frame scale;
- static camera and simple captions;
- the actor is much larger than the VS-04 baseline.

## 5. Comparison assets

- `comparison.mp4`: VS-04 baseline (left) and VS-05 (right), 640×360 each,
  12 s, labelled.
- `comparison-frame.png`: both at 7.5 s, where VS-04 is still reaching and
  VS-05 has contacted the screen.
- `emotions/vs04-contact.png`, `emotions/vs05-contact.png`: source frames for
  the still comparison.

The comparison is honest about the staging-scale difference. It is not a
claim that the same camera/size was used.

## 6. Verdict

The performance is meaningfully improved and mechanically evidenced, but it is
still a stylized 2D cutout production. It is suitable as the VS-05 acceptance
baseline and as the vector-side input to a future comparison, not as a claim of
production-grade character animation.
