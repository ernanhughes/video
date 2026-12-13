# VP-01 — Corrections

Three production-specific findings were selected from the initial 82-second
film. All three were corrected with bounded changes. The initial film and the
first correction pass are retained.

## F-01 — Close-up edge contamination

- Shots: s4, s10.
- Symptom: Julia’s face/body intruded at the left edge of Volker’s close-up.
- Measured: Julia’s hair right edge 1589.6 stage px; initial crop left 1573.3;
  intrusion 16.3 px. Corrected crop left 1603.3; intrusion 0 px.
- Correction: shift the close-up crop centre right from 2000 to 2030.
- Rerendered: s4, s10.
- Evidence: `diagnostics/evidence/s4-close.png`,
  `s4-corrected.png`, `s10-close.png`, `s10-corrected.png`.

## F-02 — Walking shadow support

- Shots: s1, s11.
- Symptom: the contact shadow was centred between both ankles while one foot was
  planted, so it slid away from the support foot.
- Measured before: max 117.4 px (s1 Julia), 132.1 px (s1 Volker), 130.6 px
  (s11 Volker) at 2560 stage scale. After: 0 px by construction.
- Correction: use the stance-foot ankle for the shadow centre; keep the average
  only when both feet are planted.
- Rerendered: s1, s11.
- Evidence: `diagnostics/evidence/s1-walk.png`, `s1-corrected.png`.

## F-03 — Truncated final exit

- Shot: s11.
- Symptom: the wide shot cut to Julia before Volker cleared the frame.
- Measured: initial cut at 3.0 s left 258.5 px of Volker visible; corrected cut
  at 3.2 s with a faster contact walk leaves 0 px.
- Correction: increase the contact walk cycle rate and cut 0.2 s later.
- Rerendered: s11.
- Evidence: `diagnostics/evidence/s11-exit.png`,
  `s11-corrected-78.png`, `s11-corrected-81.png`.

## Candidate retention

| Candidate | File | SHA-256 |
|---|---|---|
| Initial | `film-initial.mp4` | `f7efd1ad…9f2e80` |
| First correction pass | `candidates/corrected-pass1/film.mp4` | `048416ec…678e38` |
| Final corrected | `film-corrected.mp4` | `7ce83c0c…b67b95` |

The initial candidate was not overwritten. The first correction pass was
retained before the s11 exit correction was applied.

## Protected information

The corrections did not change:

- dialogue text or speaker attribution;
- narrative order;
- actor identities or rigs;
- environment geometry;
- runtime or shot count.

## Limits

- The corrections are production-specific; they are not new general-purpose
  features.
- The shadow correction uses the support-foot ankle; it does not add soft-shadow
  rendering or physical light simulation.
- The final exit correction changes walk speed and cut timing; it does not add
  reverse stepping or a new locomotion system.

