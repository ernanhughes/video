# 03 — Reuse

- Sprite set (`assets/svg/final/` + `sprites.ts`) is renderer-agnostic:
  any canvas/WebGL pipeline can blit the 9 rasters with anchor (128,234).
- `pacing: "exp11"` is one string in config; any future dataset gets the
  same slow-open/fast-close rhythm without code changes.
- Tier thresholds (`screenSprite > 28`, `WORLD_TIER = 'mid'`) are constants
  at the top of `Infographic.tsx`, documented for tuning.
- `build_v3.py` pattern (master → FFmpeg derivatives → VideoProject →
  integration render) reuses v1's proven flow; extend with new tags.
- v1 vector path untouched: old configs render byte-identical output.
