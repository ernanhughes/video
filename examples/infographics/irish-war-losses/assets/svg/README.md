# VIDEO-SVG-01 — Soldier Pictogram Set (v1.0.0)

Original vector artwork, programmatically authored in `tools/svg01/`
(`generate.py`, `build_set.py`). No third-party assets, no inference,
no downloads. License: **CC0 (public domain).**

## Recommended selection: direction A, three tiers

| Tier | Files | Display range | Construction |
| ---- | ----- | ------------- | ------------ |
| L1 hero | `hero/soldier_{alive,dead,injured}.svg` | 100–400 px | full detail: helmet, head, neck, torso + belt + highlight, backpack + straps, jointed limbs, boots, puttee/face detail |
| L2 mid | `medium/soldier_{...}.svg` | 20–100 px | same skeleton, thicker strokes (15→18), no straps/folds/face dot |
| L3 field | `field/soldier_{...}.svg` | 4–20 px | chunky single-colour glyphs: posture + colour only |

All tiers: `width=256 height=256 viewBox="0 0 256 256"`, transparent,
ground anchor **(128, 232)**, side view facing right, same character
reposed (alive upright / dead horizontal / injured propped ~30°).

Palette: alive `#78965B`/`#A6BB87`, dead `#858B8E`/`#B9BDBF`,
injured `#B45450`/`#D48178`, on `#111815`. Posture differs as well as
colour: greyscale check passes (`sheet-greyscale.png`).

## Animation

- `animation/walk/soldier_walk_01..08.svg`: 8-frame cycle, sinusoidal
  leg/arm opposition, ≤2 px bob. Frames are complete SVGs (simplest
  reliable representation; no runtime skeletal retarget needed).
- `animation/injured/soldier_injured_01..03.svg`: breathing (±2 px lift).

Groups (`head helmet torso arm_near arm_far upper_leg_near upper_leg_far
boots equipment`) and pivots (shoulder 142,102 · hip 132,158 ·
neck 147,90 · elbow 158,128 · knee 154,186) are documented in
`manifest.json` if the renderer later wants skeletal animation.

## Alternatives (retained, not recommended)

- `alternatives/B-editorial/`: modern geometric pictogram. Loses WWI
  identity (no helmet/backpack read), faces front. Rejected.
- `alternatives/C-articulated/`: thin technical illustration. Too frail
  for a memorial subject, fails below 32 px. Rejected.
- `alternatives/A-historical/`: copies of the recommended hero set.

Reasoning: A wins on human recognizability, historical character,
dignity, large-size quality, small-size survival (chunky field tier),
state consistency and mass-repetition suitability. See
`previews/sheet-alternatives.png`.

## Qualification evidence (`previews/`)

- `sheet-hero-states.png` — three states side by side.
- `sheet-levels-{alive,dead,injured}.png` — tier coherence.
- `sheet-walk.png`, `sheet-injured-breath.png` — animation.
- `sheet-sizes-*.png` — 256→4 px ladders with 6× insets (E04).
- `sheet-greyscale.png` — posture-only distinction.
- `comp-{single,group,mixed,rows,dense}.png` — infographic contexts.
- `compare-old-vs-new.png` — legacy stick-sprite vs hero (§14).

Known limits: hero limbs are tube-style (not anatomical muscle);
dead/injured helmets share one Brodie path; field glyphs are symbolic
below ~12 px (colour-dominant). All acceptable for editorial use.

## Renderer integration recommendations (for VIDEO-INFOGRAPHIC-02)

1. **Pre-rasterize once per tier/state** (9 rasters) with rsvg/resvg at
   build time — never parse SVG per frame or per soldier.
   Native 256 render is the master; downscale with Lanczos.
   ⚠️ `rsvg-convert` 2.x `-w/-h` **crops instead of scaling** these
   files (verified by bbox ground truth); render native, scale in PIL.
2. **Tier switch on on-screen px/cell**: `>100 px` hero,
   `20–100` mid, `<20` field — matches Remotion camera scale
   (`pxPerCell` already computed in `Infographic.tsx`).
3. **Keep the world-cache architecture**: blit cached tier rasters
   instead of vector sprites; per-frame cost stays one blit + HUD.
4. **Hero close-up**: cycle the 8 walk frames for soldiers in
   `enter±0.45 s` window (already isolated in the overlay pass);
   injured breath via 3-frame cycle at low fps (2–3 Hz).
5. **Anchors**: blit with ground anchor at (128,232)/256 so tier
   switches don't shift placement.
6. **No schedule/data changes**: tiers are pure presentation;
   `schedule.ts`, counters, configs and VideoProject stay untouched.

## Reproduce

`venv/Scripts/python.exe tools/svg01/rebuild_all.py` regenerates all
29 SVGs + sheets deterministically (rsvg-convert required only for
previews, not for the SVGs themselves).
