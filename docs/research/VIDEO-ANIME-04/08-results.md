# 08 — Experiment Results

- **E01**: 8 Kenney GLBs + 2 fixtures assemble into cafe@v1; W1 establishing shot (72f, 22 s, 4.5 GB peak) shows room, furniture, rug, windows, chair. Ground aligned (floor z=0 = feet), no penetration.
- **E02**: walk-sands anim drives Aria through the room; desk occludes correctly (depth order right); 11 cm clearance at closest approach; identity and motion unchanged (same anim sha `9aaa94f2…`).
- **E03**: see `06-contact-ik.md`. Slide −98%/−90%, ROM preserved, visuals stable.
- **E04**: cup attaches at f40 (measured offset), follows the hand through f55 carry, releases at f75 onto placement-b; arm returns by f90. Rigid hold — labeled, not a grasp.
- **E05**: full 6-step sequence logged: rest → approach(stand) → reach(16–40) → attach(40) → carry(40–75) → release(75 @ PLACE_B) → return(90). State transitions mirror the WorldState methods.
- **E06**: book variant (same structure, different grasp/release; cup untouched) and dusk variant (same action, PSNR 21 dB lighting change, long shadows) both render clean.
- **E07**: W1→W2→W3 boundary checks pass in the builder; 3-scene VideoProject validates OK and renders 10.0 s via existing FFmpeg path with per-scene shot metadata.
- **E08**: 14 seeded failures detected (see `13-regression.md`); spatial failures the validators cannot catch (e.g. a release pose intersecting another prop) are listed in `14-limitations.md`.
- **E09**: see `11-reproducibility.md`, `12-economics.md`.
