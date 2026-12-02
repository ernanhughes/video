# 01 — Method and Performance

## Sprite pipeline (why the new artwork stays sharp)

1. **Master rasters** (`tools/svg01/make_sprites.py`): final SVGs rendered
   with rsvg at native 256, Lanczos-downscaled to mid 96 / field 32,
   embedded as base64 in `renderers/remotion/src/infographic/sprites.ts`
   (78 KB). No per-frame SVG parsing, no network, deterministic.
2. **World cache** bakes **mid-tier** rasters (96 px master → ~22 px cells),
   drawn once on entry and once on conversion — same 2×N budget as v1.
3. **Hero overlay** (`screenSprite > 28 px`): near-camera soldiers are
   overdrawn with 256 px hero rasters — alive march bob, injured breath
   (±1.8 % @ ~0.5 Hz), converted dead/injured overdraw. Far field stays
   the baked texture (one blit/frame).
4. **Anchors**: artwork ground point (128,234)/256 shared by all states
   (ink centroids measured 125.7–129.1 — conversions shift ≤3 px at hero
   size). v1 skeletal pivots intentionally do not apply: single-pose art,
   translation-only motion.

Two real defects were found by inspecting stills and fixed, plus two more
from user review of the motion:
- v1's **unreachable close-up gate** (`pxPerCell > 9` can never fire —
  scale is capped by `vh/contentH`): overlay now keys on screen-sprite
  size (>28 px). The v1 "walking detail" was dead code at 720p.
- **Camera clip-shift at final** (negative `sx` when the fitted view
  exceeds the world): source rect now clamped/blitted centered.
- **Overlay ghost (double image)**: the world baked alive figures at
  `enter` while the hero overlay redrew them offset by `bob`, so near
  cameras showed two figures for one casualty. Fixed by **bake-on-
  conversion** (figures appear exactly when counted) and overlay-only
  alive windows over empty world cells. New invariant
  `enter <= time` verified for all 60k/80k soldiers.
- **Overlay/world misregistration**: the camera clamp fix diverged the
  world blit from overlay coordinates (clamped `sxC` vs raw `sx`),
  shifting overlays ~800 px at tight zoom. Fixed with a shared
  `mapX/mapY` transform identical to the blit.
- Opening beat: first casualty has explicit `enter = 0.3 s`
  (marches ~2 s, falls at ~2.5 s) instead of 2 s of empty field.

## Pacing (exp11)

`schedule.ts` `pacing: "exp11"`: casualty rank maps through
`u = ln(1+rank·(e^11−1))/11`, `time = 2.5 + u·(anim−2.5)`. Population
≈7× per fifth of the animation (measured A: 1s→≤2, 5s→<60, 10s→<400,
15s→<2500, 30s→60000). Legacy curve kept for old configs
(`pacing` unset). Counters derive from the same ordered data —
exact and monotonic by construction, verified programmatically.

## Resolution strategy

4K master (3840×2160) so final-field symbols (~7 px) retain posture
and colour; 1080p/720p/WebM/GIF/PNG are FFmpeg derivatives of the
master (no re-render). HUD (fonts, header/footer, legend) scales by
`k = W/1280` so all sizes share layout.

## Measured performance (RTX 2060 / Chromium headless, concurrency 1)

| Stage | A (60,000) | B (80,000) |
| ----- | ---------- | ---------- |
| Sprite prep (rsvg + base64) | ~5 s | shared |
| 4K master render (912 fr, 3840×2160) | **135 s** (metered) | **154.4 s** (metered) |
| 4K master file | 25.8 MB h264, 38.06 s, silent (empty AAC) | 26.0 MB h264, 38 s |
| Derivatives 1080p / 720p / WebM / GIF / 4K PNG | 3.8 / 1.6 / 1.8 / 2.2 / 6.6 MB | 3.7 / 1.6 / 1.8 / 2.2 / 6.8 MB |
| Peak RAM (world canvas A 8592×4392 ≈ 151 MB) | Chromium held; no crash | (B ≈ 10152×4896 ≈ 199 MB)

## Reproduce

```powershell
venv/Scripts/python.exe tools/svg01/make_sprites.py
venv/Scripts/python.exe tools/svg01/write_v3_configs.py
cd renderers/remotion
npm run render-infographic -- ../../examples/infographics/irish-war-losses/config-a-v3.json ../../examples/infographics/irish-war-losses/irish-war-losses-a-v3-4k.mp4 video
cd ../../examples/infographics/irish-war-losses
venv/Scripts/python.exe ../../tools/infographic/build_v3.py a
```
