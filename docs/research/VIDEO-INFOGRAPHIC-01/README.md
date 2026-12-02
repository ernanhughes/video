# VIDEO-INFOGRAPHIC-01 — Animated Historical Data Visualisation

**Status: COMPLETE.** Independent of the ANIME programme.
A publishable 30-second animation of Irish First World War losses, produced
from data by our own application.

## Primary deliverables — `examples/infographics/irish-war-losses/`

Publication variants use a **labelled 1:10 representation** (each symbol is 10
people; counters show the true totals). A 1:1 archival render is also kept.

| File | Size | Notes |
| ---- | ---- | ----- |
| `irish-war-losses-a.mp4` | 3.7 MB | 1280×720, 24 fps, 30.1 s, config A (40k dead / 20k injured, 1:10) |
| `irish-war-losses-a.webm` | 2.2 MB | VP9 CRF 42, silent |
| `irish-war-losses-a.gif` | 6.2 MB | 720×405, 12 fps, palette-optimised |
| `irish-war-losses-a-final.png` | 0.34 MB | final frame |
| `irish-war-losses-b.*` | 4.2 / 2.5 / 7.0 MB | illustrative 60k+20k scenario |
| `irish-war-losses-a-1to1.mp4` | 9.5 MB | archival 1:1 render (each symbol = 1 person) |
| `config-a.json`, `config-b.json` | <1 KB | 1:1 data configurations |
| `config-a-published.json`, `config-b-published.json` | <1 KB | 1:10 publication configs |
| `video_project_a.json`, `video_project_b.json` | <1 KB | canonical VideoProject wrappers |
| `video_project_a_render.mp4` | 6.5 MB | proof the FFmpeg path accepts the project |

Config A matches the article: 40,000 dead · 20,000 seriously injured or
traumatised. Config B is labelled as an illustrative 60,000 + 20,000 scenario.
The on-screen subtitle states the representation scale in both variants; the
1:1 variant says “each symbol represents one person”.

## Method

- Deterministic Remotion composition (`renderers/remotion/src/infographic/`)
  drawing to one Canvas with **incremental world caching**: each pictogram is
  drawn once on entry and once on conversion; every frame blits the cached
  field through a moving camera. No per-frame 60k-node React tree.
- Pure `schedule.ts` derives casualty order, state, counters and camera from
  config; counters are multiplied by `representation_scale` for display.
- `render-infographic.ts` renders video or stills through
  `@remotion/renderer` (concurrency 1). FFmpeg produces GIF/WebM/PNG
  derivatives and the VideoProject integration render.
- No Blender, no PyTorch, no generative inference, no paid services.

## Verified

- Final counters exact for A and B at both scales; counters monotonic at 0.5 s
  samples; 6,000 / 8,000 symbols at 1:10, 60,000 / 80,000 at 1:1.
- MP4 1280×720 @ 24 fps; GIF 720×405; WebM 1280×720; PNG full resolution.
- VideoProject A/B validate; FFmpeg re-renders project A in 30.0 s.
- Render cost: **A 50.0 s, B 49.4 s** (1:10); 1:1 ≈ 50 s each. GIF ≈ 2 s,
  WebM ≈ 17 s.
- Tests: 113/113 (7 infographic-specific).

## Limitations (recorded)

- At 1:1 the final field is effectively texture; the 1:10 publication variant
  is used so figures remain legible, and the scale is labelled.
- Walking animation is visible only while zoomed in; the field is static for
  performance.
- Silent by design; caption is burned in (no WebVTT).
- Re-rendering requires Node/Remotion and a one-time Chromium download;
  outputs are committed as assets? No — files remain local/untracked per
  repository policy.
- The accumulation curve is an illustration, not historical timing.

## Files

`01-method.md` · `02-qa.md` · `03-reuse.md` · `04-regression.md`.
Evidence: `evidence/` (final frames A/B, mid-frame, preview sheet, configs,
1:1 archival MP4).
