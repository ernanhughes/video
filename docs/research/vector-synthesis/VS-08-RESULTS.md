# VS-08 — Evidence-grounded diagnosis and bounded correction

Recorded 2026-12-13. Branch `vs-08-diagnosis-correction`. Four actual findings,
a controlled defect benchmark, model-assisted diagnosis, two applied
compositing corrections, one rejected motion correction, one rejected shoulder
correction, and a complete corrected film.

Canonical regression: **461 passed, 0 failed, 0 skipped** (453 at VS-07).
No new checkpoint downloads, no paid inference, no Ollama, no VH-10.

## 1. Corrected production

`productions/awakening-hybrid-v2/film-corrected.mp4`

| Item | Value |
|---|---|
| Duration | 30.000 s |
| Format | 1280×720, 30 fps, H.264/AAC |
| Size | 1,971,439 bytes |
| SHA-256 | `424654a4…b0285b` |
| Original H4 | retained at `awakening-hybrid-v1/film.mp4` (`29419981…30dd6c`) |
| Corrections applied | B foot-relative shadows, C desk-front occlusion |
| Rejected | A reverse retreat, shoulder-cap attempt |
| Clean rebuild | see `VS-08-CLEAN-REBUILD.md` |

## 2. Actual findings

| ID | Shot | Symptom | Component | Lifecycle |
|---|---|---|---|---|
| F-01 | s4 | hard shoulder/arm seam at native close-up | rig/artwork | observed/diagnosed; correction rejected |
| F-02 | s6 | shadow centre offset 12.8 px from foot centre | compositing | corrected |
| F-03 | s6 | 34 px root retreat; no planted-foot constraint | motion | rejected/limitation |
| F-04 | s6 | desk-front foreground excluded from mask | compositing | corrected |

Findings retain evidence frames, alternatives, certainty, verification and
protected information.

## 3. Diagnostic benchmark

Controlled synthetic fixtures, clean controls, dev/held-out split:

- development: 4 defects + 4 clean controls → TP 4, FP 0, FN 0, TN 4
- held-out: 5 defects + 4 clean controls → TP 5, FP 0, FN 0, TN 4
- held-out precision **1.0**, recall **1.0**, component attribution **5/5**
- negative correction (global frame shift fixes ground but damages terminal/
  anchor) → **REJECTED**

The sample is small and authored by the same agent; this is a contract test,
not statistical generalisation.

## 4. Model-assisted diagnosis

`opencode/mimo-v2.6-flash-free` via Worker, 94.88 s, one call.

Strict primary component accuracy: **1/3**.

| Symptom | Model | Expected | Strict |
|---|---|---|---|
| S1 shadow | rig | compositing | wrong primary; listed compositing as alternative |
| S2 seam | artwork | rig/artwork | correct for artwork; ambiguous category |
| S3 retreat | motion | motion | correct |

This is a **partial negative result**, not hidden. The model gave plausible
alternative causes but misattributed the shadow primary and used a texture/
artwork explanation for the seam. No visual model was executed; visual
observation remains `NOT_EVALUATED`.

## 5. Corrections

| ID | Operation | Outcome |
|---|---|---|
| A | reverse contact stepping | **REJECTED**; no reverse gait; original braced root retained |
| B | foot-relative contact shadows | **APPLIED**; shadows now follow foot centres |
| C | Blender desk-front foreground occlusion | **APPLIED**; desk edge occludes lower body; hand clearance 137.5 px |
| — | shoulder caps | **REJECTED** as new visible artifacts; original retained |
| — | global image shift | **REJECTED** in benchmark; damages protected anchors/text |

## 6. Gate verdicts

| Gate | Verdict | Basis |
|---|---|---|
| **A. Diagnosis** | **PASS** | four actual findings with frame evidence and component attribution |
| **B. Controlled detection** | **PASS (small sample)** | 9/9 held-out cases, clean controls, precision/recall 1.0 |
| **C. Model intelligence** | **PARTIAL** | one real model call; 1/3 strict primary; alternatives recorded; visual NOT_EVALUATED |
| **D. Correction** | **PASS** | B/C applied; A and cap attempt rejected and retained |
| **E. Protected information** | **PASS** | audio/captions/emblem/joints/causality preserved; unsuitable correction rejected |
| **F. Motion** | **PARTIAL** | reverse step not implemented; exact limitation retained |
| **G. Hybrid integration** | **PASS** | foot-relative shadows + desk-front occlusion, actual before/after |
| **H. Complete production** | **PASS** | 30 s corrected film, media-probed |
| **I. Independent assessment** | **NOT_EVALUATED** | blind package retained; no observer |
| **J. Reliability** | **PASS** | clean rebuild + 461 tests |

**Artistic quality: NOT QUALIFIED. Human preference: NOT_EVALUATED.**
**Physical contact, natural gait and lip-sync remain unclaimed.**

## 7. What this demonstrates

- Video can detect controlled defects with explicit measurements and clean
  controls.
- It can attribute actual production symptoms to components, while retaining
  alternatives and uncertainty.
- It can apply bounded corrections and reject unsuitable ones.
- It can preserve protected information through compositing-only corrections.
- It can retain a complete corrected film and original.
- It can report a partial model diagnosis rather than relabeling it as success.

## 8. What it does not demonstrate

- broad real-world diagnostic reliability;
- visual-model observation;
- correct component attribution by the model (1/3 strict);
- reverse contact stepping;
- an accepted shoulder/rig correction;
- human preference or artistic improvement;
- generative synthesis;
- incremental frame-cache correctness.

## 9. Recommendation

Accept VS-08 as a bounded diagnosis/correction qualification with a mixed model
result. Prioritise reverse stepping and a more art-directed environment next;
do not treat synthetic benchmark precision as broad intelligence.
