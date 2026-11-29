# 07 — Experiment Results and Measurements

All renders: EEVEE Next, 16 samples, 1280×720, 24 fps, 48 frames, RTX 2060 12 GB. GPU column = system-wide used VRAM peak during render (idle baseline ~5.2 GB, so render cost ≈ +0.9 GB).

| Shot | Manifest sha (short) | Blender wall | GPU peak | Frames | MP4 bytes | Encode |
| ---- | -------------------- | ------------ | -------- | ------ | --------- | ------ |
| baseline (E01) | 8bfe088f | 9.2 s | 6087 MiB | 48/48 | 139308 | 0.3 s |
| camera2 (E02) | 1707c22f | 9.4 s | 5446 MiB | 48/48 | 158557 | 0.3 s |
| winter (E03) | 6265b787 | 9.2 s | 6087 MiB | 48/48 | 139663 | 0.3 s |
| street (E06) | 07c882cb | 9.3 s | 6161 MiB | 48/48 | 111898 | 0.2 s |
| replay (E05) | 8bfe088f | 9.2 s | 6108 MiB | 48/48 | 139308 | 0.3 s |

- Frame PNG totals: ~40–45 MB per shot (gitignored). MP4 (crf 20, yuv420p): ~110–160 KB per 2 s shot.
- Human preparation: script authoring ~2 h (incl. 3 documented debug cycles). Automation per shot: ~10 s Blender + <1 s encode. No GUI minutes at all.
- E02 locality: only `camera` block differs between manifests; character+motion blocks byte-identical (see manifests). E03: only `appearance` differs. E06: only `environment_id`+`lighting` differ.

## Debug cycles (kept, not hidden)

1. **PoseBone.animation_data** — read action from the armature object (`arm.animation_data.action`), not pose bones. Failed fast, fixed in 1 line.
2. **EEVEE enum** — Blender 4.5 uses `BLENDER_EEVEE_NEXT`. Try-new-first with fallback.
3. **Keep-transform bind (the significant one)** — manual `matrix_parent_inverse` assignment is silently wrong on 4.5 (RNA parenting resets it; verified by matrix probe: rest offset −0.4 m, scattered-parts sheet). Resolved via operator `parent_set(type='BONE', keep_transform=True)` (bind error → 0.0000001 m) + 15–20% longer limb segments for joint overlap. Three contact-sheet iterations total before acceptance.
4. **`--python-exit-code` ordering** — must precede `--python` (verified EXIT=0 vs EXIT=1 on identical failing script).
5. **Relative render paths** — first run wrote frames to `C:\.tools` (Blender's CWD, not the shell's). Resolved to absolute paths in orchestrator; stray dir removed.
