# 01 — Method and Performance

## Rendering architecture (why 60–80k symbols are feasible)

Naive approach: one React element per soldier → 60,000+ nodes per frame,
infeasible. Chosen approach: a single `<canvas>` with three layers of caching:

1. **World cache** — an offscreen canvas sized to the final field
   (`cols × 24 px + padding`). A soldier is drawn into it once when it enters
   and redrawn once when it converts (cell cleared first to avoid colour
   residue). Total world draws = 2 × N over the whole animation
   (≈ 120k for config A), not per frame.
2. **Camera blit** — each frame copies the visible rectangle of the world
   cache to the output with `drawImage`, fitting the *filled* bounding box
   (min width/height scale), so the zoom-out is smooth and exact.
3. **Hero overlay** — while the camera is close (first seconds), up to 26
   alive soldiers are redrawn on top with a walking bob, so the opening reads
   as individuals. The bulk field stays static for performance.

Frame determinism: the cache is rebuilt if Remotion requests a frame earlier
than the last built one (defensive); with `concurrency: 1` frames render in
order.

Timing curve: casualty time = `start + span · rank^(1/3)`; the cumulative
share therefore grows ~t³ — few early losses, accelerating later, then a
final hold. Counters derive from the same ordered list, so numbers, colours
and field extent cannot disagree.

Camera: `scale = min(W/contentW, vh/contentH)` over the entered bounding box
plus margin; configurable via CELL/PAD constants (documented, not exposed as
data — deliberate: layout is implementation, counts are data).

## Measured performance (RTX 2060 box, CPU/Chromium)

| Config | Symbols | World canvas | Render wall | Output |
| ------ | ------- | ------------ | ----------- | ------ |
| A 1:1 (40k+20k) | 60,000 | 10,008×3,792 px (~152 MB) | **50.3 s** | MP4 18 MB pre-optimisation |
| B 1:1 (60k+20k) | 80,000 | 11,520×4,344 px (~200 MB) | **50.2 s** | MP4 20 MB pre-optimisation |

Per-frame cost is one canvas blit + text; render time is dominated by
Chromium capture/encode, nearly independent of N.

Publication variants use representation_scale=10 (6,000/8,000 symbols): A 50.0 s, B 49.4 s. Derivatives: GIF 720×405 @12 fps ≈ 2 s; WebM VP9 ≈ 17 s; PNG still
≈ 4 s. Browser download on first run: Chrome Headless Shell 113 MB.

## Reproduce

```powershell
cd renderers/remotion
npm install
npm run render-infographic -- ../../examples/infographics/irish-war-losses/config-a.json ../../examples/infographics/irish-war-losses/irish-war-losses-a.mp4 video
# still: ... final.png still 719
cd ../../examples/infographics/irish-war-losses
ffmpeg -y -i irish-war-losses-a.mp4 -vf "fps=12,scale=720:405:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5" -loop 0 irish-war-losses-a.gif
ffmpeg -y -i irish-war-losses-a.mp4 -c:v libvpx-vp9 -crf 36 -b:v 0 -row-mt 1 -an irish-war-losses-a.webm
```
