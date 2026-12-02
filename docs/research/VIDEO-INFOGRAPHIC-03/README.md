# VIDEO-INFOGRAPHIC-03 — Upgraded SVG Artwork, Full 1:1 Population

**Status: IN PROGRESS.** Upgrades VIDEO-INFOGRAPHIC-01 with the supplied
`assets/svg/final/` soldier artwork (genuine vector, 256 viewBox,
transparent, common ground baseline y=234) and a strict 1:1
one-symbol-one-person publication animation (38 s, 4K master).

Primary deliverables (`examples/infographics/irish-war-losses/`,
versioned `*-v3*`; v1 files retained untouched for comparison):

| File | Notes |
| ---- | ----- |
| `config-a-v3.json` / `config-b-v3.json` | 38 s, 3840×2160 @24, 1:1, pacing exp11, sprite_set final |
| `irish-war-losses-a-v3-4k.mp4` | 4K master, config A (40k dead / 20k injured) |
| `irish-war-losses-a-v3-1080p.mp4` | web, FFmpeg-downscaled from master |
| `irish-war-losses-a-v3-720p.mp4` | web, FFmpeg-downscaled from master |
| `irish-war-losses-a-v3.webm` / `.gif` | 1080p VP9 / 640×360 GIF |
| `irish-war-losses-a-v3-final.png` | 4K final frame |
| `...-b-v3-*` | same set for illustrative 60k+20k scenario |
| `video_project_{a,b}_v3.json` | canonical VideoProject (1080p, 38 s) |

Config A = article figures; config B caption explicitly labels the
60,000-death figure illustrative. Subtitle: "each symbol represents one
person". $0, no generative inference, no Blender, no paid services.
No commit/push.
