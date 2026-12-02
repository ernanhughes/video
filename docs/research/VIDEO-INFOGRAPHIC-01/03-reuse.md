# 03 — Reusable Capability

The implementation is deliberately a *config-driven canvas composition*, not
a one-off animation:

- `config.json` controls counts, duration, hold, resolution, fps, colours,
  caption, title, representation scale, seed.
- `schedule.ts` is data-only (pure functions); it can drive other renderers.
- `Infographic.tsx` is generic over the config; only the soldier glyphs are
  subject-specific (a small `sprite()` function).
- `render-infographic.ts` renders any compatible config to MP4 or a still.

Generalisation path for other datasets (population, employment, debt, model
parameters): replace `sprite()` with the relevant glyph and keep layout,
camera, counters and timing. For very large counts, use
`representation_scale` with an explicit on-screen note — the renderer already
multiplies counters by it and the subtitle states the scale.

Do not over-generalise yet: no plugin system, no themes, no multi-series
charts. One well-tested visualization beats a framework built on one example.

Embedding in Hugo: use the 720×405 GIF (11.3 MB) or, preferably, the WebM
(6.0 MB) with the PNG as poster; the 1280×720 MP4 is best for article links.
Recommended `<video autoplay muted loop playsinline poster="...png">` with
WebM + MP4 sources and the GIF as fallback only where video is unsupported.
