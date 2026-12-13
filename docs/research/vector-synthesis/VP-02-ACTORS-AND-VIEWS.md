# VP-02 — Actors and views

## 1. Patrick Callaghan

- Actor ID: `CHAR-VP02-PATRICK`.
- Base rig: accepted 14-joint VP-01 Volker rig.
- Scale: 0.92.
- Voice: Microsoft David Desktop.
- Visual identity: brown hair, tired eyes, stubble, grey knit jumper, dark
  trousers.
- Views: front, rear-three-quarter, rear.
- Differences from Volker: hair colour, jumper, removed tie/lapel pin/front
  badge, stubble, changed palette and posture.

## 2. Sheila Murphy

- Actor ID: `CHAR-VP02-SHEILA`.
- Base rig: accepted 14-joint VP-01 Julia rig.
- Scale: 0.84.
- Voice: Microsoft Zira Desktop.
- Visual identity: auburn hair tied in a bun, wet strands, green raincoat,
  brass scarf/collar, dark trousers.
- Views: front, rear-three-quarter, rear.
- Differences from Julia: hair colour and bun, coat, removed notebook, changed
  palette and rain-wet highlights.

## 3. View validation

All six view rigs validate with `validate_rig`:

- 14 joints;
- valid parent chains;
- pivots inside the 512×512 canvas;
- source digest matches each SVG.

Rear views remove face-specific channels and declare no mouth/eyebrow/pupil
capability. They are used for over-the-shoulder composition, not expression.

## 4. What is not claimed

- The views are discrete 2D substitutions, not continuous 3D rotation.
- No profile view is qualified for these actors.
- The actors are new artwork on the accepted rig, not a new rig architecture.
- No cloth/hair simulation or lip-sync was added.
- Perceived identity and performance are **NOT_EVALUATED**.

## 5. Evidence

- `productions/vp-02/characters/view-contact.png`
- `productions/vp-02/assets/assets.json` (contains the six view records)
