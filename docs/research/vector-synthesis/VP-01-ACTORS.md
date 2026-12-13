# VP-01 — Actors

## 1. Julia Chen

- Actor ID: `CHAR-VP01-JULIA`.
- Rig: `productions/vp-01/characters/julia-rig.json`.
- Artwork: `characters/julia-rig.svg`.
- SHA-256: `047bf24e…57612f`.
- Scale: 0.80.
- Voice: Microsoft Zira Desktop, rate 1.
- Visual distinction: shorter silhouette; black bob; plum blazer; brass scarf;
  small gold earrings; notebook attached to the left forearm.
- Rig contract: accepted `vs04-rig/0.1` 14-joint cutout rig. Joint pivots and
  limits are reused; artwork, palette and accessory are new.

## 2. Victor Volker

- Actor ID: `CHAR-VP01-VOLKER`.
- Rig: `productions/vp-01/characters/volker-rig.json`.
- Artwork: `characters/volker-rig.svg`.
- SHA-256: `3bb539a6…dd181a`.
- Scale: 0.90.
- Voice: Microsoft David Desktop, rate 0.
- Visual distinction: taller silhouette; silver swept hair; charcoal suit;
  white shirt; dark red tie; pocket square; lapel pin; age lines.
- Rig contract: same accepted 14-joint cutout rig. Theo’s glasses and service
  tablet were removed; the suit and head artwork were replaced.

## 3. Validation

Both rigs were validated with `validate_rig`:

- 14 unique joints;
- joint groups present;
- parents valid and acyclic;
- pivots inside the 512×512 canvas;
- limits within [-180, 180];
- source digest matches the SVG.

The actor sheet is `productions/vp-01/reports/actor-sheet.png`. It shows neutral,
speaking and concerned probes for both actors.

## 4. Identity and performance

The actors are distinguishable by silhouette, height, hair, costume, palette,
accessory and voice. They are not colour swaps of the Awakening actors.

Supported channels:

- whole-actor translation;
- joint rotation;
- gaze offset;
- eyebrow expression;
- amplitude mouth;
- emblem visibility.

Not supported:

- deformable face;
- true lip-sync;
- independent finger articulation;
- cloth or hair simulation;
- 3D orientation;
- back view.

Julia’s notebook is a rigid SVG accessory attached to the left forearm. It is
not a new interaction system.

## 5. Shoulder seam

The Awakening shoulder-seam finding F-01 remains open for the old artwork. The
new close-ups did not produce a confirmed shoulder-seam finding in this
production, but this is not evidence that the underlying cutout limitation is
solved. It is a different artwork and a different shot set.

## 6. Perceived emotion

The intended performance is authored. No observer has assessed whether the
performances communicate the intended emotions. Perceived emotion is
**NOT_EVALUATED**.
