# VM-01 — Multi-view actors

## 1. Selected actor set

Two persistent actors received alternate 2D views:

- **Volker** — primary multi-view actor: front, three-quarter,
  rear-three-quarter, rear.
- **Julia** — front, three-quarter, rear-three-quarter, rear; the rear view is
  used for the Corridor over-the-shoulder composition.

The views are deterministic derivations of the accepted VP-01 artwork. They are
not independent generated portraits. The original front rigs remain the source
of truth.

## 2. Construction

Files:

- `productions/vm-01/characters/volker-*.svg` and `*-rig.json`
- `productions/vm-01/characters/julia-*.svg` and `*-rig.json`
- `productions/vm-01/views.json`
- `productions/vm-01/reports/multi-view-sheet.png`

Rear views:

- remove face-specific components (eyes, brows, nose, mouth, age lines);
- replace the face with a back-of-head hair mass and centre part;
- remove front costume details (tie, badge, front pockets, lapels);
- add back yoke, centre seam, rear collar and vent;
- retain silhouette, hair colour, suit palette, ground anchor and joint
  hierarchy.

Three-quarter views:

- shift face details laterally;
- add a side hair mass and a visible ear;
- retain the front torso and costume.

Rear-three-quarter views:

- start from the rear construction;
- add a narrow cheek/jaw edge and one ear;
- retain the back costume.

## 3. Rig contract

All eight views use the accepted 14-joint hierarchy. The view rigs were
validated with `validate_rig`:

- 14 unique joints;
- parent chains valid;
- pivots inside the 512×512 canvas;
- source digest matches each SVG.

Rear and rear-three-quarter rigs declare empty mouth/eyebrow IDs and no pupil
or emblem channels. They are not expression-capable.

## 4. What is not claimed

- These are discrete 2D views, not a 3D character or continuous rotation.
- The three-quarter views are approximations, not perspective-correct 3D.
- Rear views hide the face by orientation; that is not identity loss.
- The view set is qualified for Volker and Julia, not for arbitrary actors.
- No cloth, hair or facial deformation simulation was added.

## 5. Evidence

- Contact sheet: `reports/multi-view-sheet.png`
- Manifest: `views.json`
- Correspondence: `view-correspondence.json`
- Rear-view over-the-shoulder clip: `clips/corridor-ots.mp4`
