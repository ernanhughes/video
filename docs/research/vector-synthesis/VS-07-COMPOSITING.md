# VS-07 — Compositing, shadows and occlusion

## 1. What was added

- authored contact-shadow ellipses at actor roots, blurred and composited
  before the actors;
- a Blender foreground door-frame mask composited after the actors;
- a native 2× stage so close-up crops retain detail;
- retained terminal states on top of the Blender desk/backdrop.

## 2. Ground contact

Shadow position follows the actor root X and the fixed ground line 562. It does
not follow individual foot positions and is not a light-transport result. It is
explicitly labelled an authored 2D shadow.

## 3. Occlusion

`assets/blender/lab-foreground-mask-2560.png` contains the door frame only. The
mask is composited over the actor layer so Theo can be partially behind the
doorway frame. Desk-front occlusion was deliberately removed from the mask so
it cannot hide the terminal hand interaction.

## 4. Layer ordering

```
Blender background → contact shadows → terminal → actors → door mask → captions
```

The terminal is composited before actors so a hand can overlap the screen. The
door mask is left-side only, so it does not occlude the terminal.

## 5. Evidence

- `layers.json`
- `camera.json`
- `reports/contact-sheet.png`
- H3/H4 films

## 6. Limits

- no per-pixel depth compositing;
- no true actor shadows;
- no full collision;
- no parallax experiment (reported `NOT_EVALUATED`).
