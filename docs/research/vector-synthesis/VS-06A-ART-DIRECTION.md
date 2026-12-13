# VS-06A — Art-direction candidate

## 1. Candidate

`candidates/v4-art/film.mp4` — 30 s, 1280×720, same framing, motion, dialogue
and audio as V1.

This is a **compositing/colour art-direction pass**, not new drawn artwork and
not a generated asset.

Changes:

- cool-shadow / warm-highlight grade;
- gentle contrast and saturation lift;
- bloom from bright terminal areas;
- radial vignette;
- soft teal terminal glow and amber doorway glow;
- retained captions and audio.

## 2. What was deliberately not done

- no character or environment regeneration;
- no new checkpoint/model;
- no change to silhouette, costume, rig or semantic component map;
- no replacement of the terminal or lab plate.

This keeps the actor identity and editability intact, but limits the quality
ceiling: the flat cutout geometry remains.

## 3. Evidence

- overlay asset: `assets/lighting-overlay.png`
- comparison: `reports/comparison-v4-art.mp4` (V1 left, V4 right)
- technical delta: mean absolute pixel difference **5.911** on 10 sampled
  frames.

## 4. Limits

- A grade cannot add true lighting, contact shadows or depth.
- The glow/vignette can obscure detail if overdone; it is intentionally subtle.
- No claim of improved attractiveness or cinematic quality.
- Human preference is **NOT_EVALUATED**.

## 5. Verdict

**PASS as a bounded art/compositing candidate.** The broader artwork weakness
(native character/environment art) remains open for hybrid synthesis.
