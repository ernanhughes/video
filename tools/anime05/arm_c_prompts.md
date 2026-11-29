# Arm C prompts (frozen 2026-11-28, before any finishing)

Base style (verbatim): `polished anime film frame come to life, clean cel shading, soft cinematic lighting, detailed cozy cafe interior, smooth natural motion, no text, no watermark`

- **C1 (plain V2V, all shots)**: "[style]. The same anime girl with brown bob hair and sky-blue top performs the same action in the same cafe; preserve her identity, the cup, the books, the camera framing and the timing exactly; only improve rendering quality."
- **C2 (character-masked)**: "[style]. Restyle only the masked anime girl into clean cel-shaded anime: brown bob hair with side locks, big blue eyes, sky-blue top; keep her pose, motion and timing exactly."

Negative (all): "static, blurred details, subtitles, deformed, disfigured, ugly, low quality, extra fingers, face morph, clothes change, vanishing objects"

Params: 832x480 native (resampled from 720p B1), 16 fps native output, steps 20, guidance 5.0, seed 11. C1: all-white mask. C2: Blender matte frames as mask (background must verify pixel-identical post-pass; check frame-hash of unmasked region).
