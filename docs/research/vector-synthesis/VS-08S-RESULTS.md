# VS-08S — Selective artistic synthesis and grounded diagnosis

Recorded 2026-12-13. Branch `vs-08s-artistic-synthesis`. Two actual Jeveration
generations, protected-information rejection, a grounded diagnostic comparison,
and retention of the deterministic corrected film.

Canonical regression: **468 passed** (461 at VS-08).
No new checkpoint downloads, no paid inference, no Ollama, no VH-10.

## 1. Result

No synthesized asset qualified for production. The selected film remains the
VS-08 corrected hybrid:

`productions/awakening-hybrid-v2/film-corrected.mp4`
SHA-256 `424654a4…b0285b`, 30 s, 1,971,439 bytes.

## 2. Jeveration attempts

| Experiment | Output | Resolution | Verdict |
|---|---|---|---|
| S2 depth-conditioned lab | `assets/generated/s2-depth-lab.png` | 512×512 | **REJECTED** |
| S4 complete-frame anime probe | `assets/generated/s4-anime-keyframe.png` | 512×512 | **REJECTED** |

S2 reasons: closed doorway (Theo entrance correspondence lost), generic
terminal region with no text/anchors, soft at 1280/native close-ups, no
geometry-backed depth for the altered image.

S4 reasons: Maya identity/hair/face changed, Theo cropped/missing, terminal text
destroyed, composition/framing not preserved. Keyframe only; no temporal claim.

A 3 s S2 integration probe was rendered and rejected:
`candidates/s2-generated-s1/film.mp4`. Comparisons:
`reports/s2-integration-comparison.png`, `reports/s4-keyframe-comparison.png`.

## 3. Grounded diagnosis comparison

Original general prompt (VS-08): strict primary **1/3**, coordinate/shot
inconsistencies, unsupported UV/normal/skin proposals.

Grounded prompt with actual representation/capability inventory:

- strict primary **3/3** after a documented JSON delimiter repair;
- unsupported mechanism proposals **0**;
- coordinates corrected to 930.742/943.544;
- shot reference corrected to s4;
- raw response was **invalid JSON** and is retained;
- classification was by the response's stated component, not by expected
  labels.

This is one development comparison, not independent generalisation.

## 4. Diagnostic maintenance

- F-01 remains **open**; its correction is **rejected**.
- F-03 remains **open/capability-blocked**; correction rejected.
- F-02/F-04 resolved/applied.
- Shadow coordinate discrepancy: findings 930.742/943.544; original model
  prompt used 910.9/923.7 from a prior sample; offset 12.8 unchanged.
- S2 shot reference: finding s4, model asked for s6; retained as model error.
- H-09 multi-detector evaluation now finds both ground and shadow conditions.

## 5. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **A. Diagnostic maintenance** | **PASS** | lifecycle separation, coordinate/shot investigation, multi-finding H-09 |
| **B. Grounded diagnosis** | **PARTIAL/PASS** | one comparison; 3/3 after repair, 0 unsupported; raw JSON invalid |
| **C. Artistic synthesis** | **EXECUTED, REJECTED** | two actual Jeveration attempts; no production-qualified asset |
| **D. Geometric preservation** | **FAIL for S2** | doorway/terminal/depth correspondence lost |
| **E. Protected information** | **FAIL for S4** | identity, actor count, text, composition damaged; rejected |
| **F. Hybrid integration** | **EXECUTED, REJECTED** | 3 s S2 composite retained as failure |
| **G. Complete film** | **PASS fallback** | deterministic corrected film retained; no forced synthesis |
| **H. Economics** | **PASS** | actual calls, times, receipts, no cost reported |
| **I. Reliability** | **PASS** | VS-08 clean rebuild applies; 468 tests |
| **J. Artistic assessment** | **NOT_EVALUATED** | blind package retained |

**Artistic quality: NOT QUALIFIED. Audience preference: NOT_EVALUATED.**

## 6. Honest limits

- Only two Jeveration attempts; S1/S3 were not run after S2 failed geometry and
  S4 damaged protected information.
- Jeveration outputs are 512×512; not native 2560.
- No visual-model observation was executed.
- Grounded response required delimiter repair; it is not a clean structured
  output.
- No human observer.
- The selected production is deterministic; no generative asset was used.
- Clean rebuild uses retained Blender plates and corrected assets; no Blender
  rerender.
- H5 remains outstanding.

## 7. Recommendation

Do not integrate these Jeveration outputs. The deterministic corrected film
remains the production. Before another synthesis attempt, require a model/route
that supports persistent environment conditioning at sufficient resolution and
a protected-region protocol; otherwise return to a second narrative production
to test reusability.
