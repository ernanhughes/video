# VS-06 — Quality diagnosis and bounded corrections

The film was watched frame-by-frame at representative points and across every
shot. Media encoding success was not treated as a quality verdict.

## 1. Ranked defects

| Rank | Defect | Evidence | Likely cause | Status |
|---|---|---|---|---|
| 1 | 2D cutout stiffness; no fingers, cloth or body turn | every shot; `character-comparison.png` | rig representation | open |
| 2 | Flat, dark lab; weak depth and foothold | every wide shot | environment plate + compositing | open |
| 3 | Dialogue is a static two-shot; no coverage or reaction inserts | s4/s6 | direction/production scope | open |
| 4 | Retreat is root translation; feet can read as sliding | s6 0.1–1.0 s | no reverse contact gait | open (documents as partial) |
| 5 | Contact is an ellipse on a screen; no pressure/fingers | s1 contact | cutout hand + no physics | open |
| 6 | Terminal insert is a separate 2D composition | s5 cut | production design | open |
| 7 | Mouth follows energy, not phonemes | all dialogue | amplitude envelope | open |
| 8 | Environment/actor edges lack shadow integration | wide shots | no lighting model | open |
| 9 | Screen labels are literal UI text | s1/s5/s7 | deterministic state labels | accepted |
| 10 | Captions may carry too much attribution burden | s4/s6 | static staging | open |

## 2. Confirmed causes vs hypotheses

Confirmed:

- the s1 ghost Theo was caused by unconditional actor compositing; fixed;
- the s5 floating terminal was caused by the insert plate lacking a desk/glow;
  fixed;
- the s6 crop clipped the terminal; fixed;
- screen text clipping was inherited from the generated terminal; fixed with a
  bounded layout revision;
- the retreat is a translation, not foot IK; this is a code-level fact.

Hypotheses (not measured):

- that the cutout style is the dominant reason the film feels less cinematic;
- that a viewer reads the side-step as a walk at normal size;
- that the two actors remain distinguishable without captions;
- that the insert reads as a purposeful close-up rather than a discontinuity;
- that Maya/theo emotional contrast is legible to an independent observer.

## 3. Bounded corrections applied

### Correction 1 — remove the pre-entrance Theo

- Before: `reports/defects/before-s1-ghost-theo.png`
- After: `reports/defects/after-s1-only-maya.png`
- Change: actor presence is now shot-scoped; s1 composes Maya only.
- Measurement: s1 frame count and Maya-only trace; no Theo actor record before
  s2.

### Correction 2 — give the terminal insert a plate

- Before: `reports/defects/before-s5-floating-terminal.png`
- After: `reports/defects/after-s5-insert.png`
- Change: desk line, wall seams, glow and vignette behind the terminal.
- Measurement: same terminal state/hash; only compositor environment changes.

### Correction 3 — include the whole terminal in the reaction shot

- Before: `reports/defects/before-s6-crop.png`
- After: `reports/defects/after-s6-crop.png`
- Change: s6 composition zoom 1.25 → 1.18, centre 720 → 760.
- Measurement: terminal right edge now inside the 1280 frame; actors remain
  visible.

No other corrections were attempted. The original VS-06 uncorrected **full
film** was not retained as a separate MP4; only defect stills were captured
before the corrections. This is a process gap for future stages: commit the
first candidate film before bounded corrections. The final corrected film and
the defect stills are retained.

## 4. Most important production defect

The dominant limitation is not a single joint or texture: it is the mismatch
between **film grammar** and a **static two-shot cutout stage**. The film has
seven shots and dialogue, but only one true coverage change (the terminal
insert) and one push-in. A viewer spends most of the dialogue looking at the
same wide composition. That is a direction/production limitation, not a rig
bug. VS-07 should address coverage and staging before adding more character
technology.

## 5. What not to conclude

- A valid 30 s MP4 is not cinematic quality.
- An accepted director proposal is not a good director.
- A measured contact residual is not a convincing physical press.
- Audio-envelope correlation is not lip-sync.
- Two visible actors are not two independently validated characters.
