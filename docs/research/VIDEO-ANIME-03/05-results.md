# 05 — Experimental Results

## E01 — Extraction

193/193 frames present over t=2–10 s @24 fps, mean visibility 0.69 (best window 0–48: min 0.53). Window [0,72) selected by combined score (visibility + steady travel + oscillation). Annotated overlay frames confirm skeleton lock (see evidence).

## E02 — Representation

Track and anim save/load through `cinematic.py` validators; window-independence shown by differing anim hashes; puppet plays any anim file.

## E03 — Retargeting

All 72 frames drive 10 bones + root. Identity unchanged: identical meshes/materials/skeleton as ANIME-02 (only `appearance`/motion inputs differ per shot).

## E04 — Quality

- **Smoothness:** mean 2.1–2.6°/frame on legs, <1° on spine/arms; max spike 7.9° (no pops).
- **Knee ROM:** L 0.7–17.8°, R 7.5–46.7° — asymmetric, human-like; cf. procedural symmetric ±31.5° swing / 7–36° flexion. No hyperextension flags.
- **Correspondence:** construction-exact for unheld frames; left arm held (frozen at natural hang) rather than hallucinated.
- **Gait:** 2 zero-crossings / 72 frames = step + weight return; reads as a stroll at 0.37 m/s.
- **Foot slide:** present (no contact lock — monocular, no ground truth). Same class of limitation as ANIME-02's procedural slide, now measured on real data. Foot-locking is explicit ANIME-04+ scope.

## E05 — Independence

One anim asset → 4 shots: front camA, side push-in camB, winter garment swap, dusk street. Character/motion blocks identical across manifests except camera/appearance/environment. All 72/72 frames, rc=0.

## E06/E07/E08

See `07-reproducibility.md`, `tests/test_anime03.py` (16 tests), `08-economics.md`.
