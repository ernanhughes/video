# VS-PAPER-01 — Code-directed production and inverse-render verification

Status: **experimental implementation; focused CPU tests pass; production admission NOT GRANTED.**
Base: `6ad20332f294ef9eb01411e71cdfbdc02f0bf0c2` (main, 2026-12-16).

## Research and architectural decision

* [Coding2Anything, arXiv:2612.11844v2](https://arxiv.org/abs/2612.11844v2), especially sections 3.5, 4.2 and 5.4. This is a survey, not a new inference model. It separates executable correctness, artifact quality and edit consistency. Video already embodies program-first production: preserve the renderer-neutral VideoProject, typed director/compiler, constrained revisions, retained assets and deterministic renderer.
* [Unlimited SVG Works, arXiv:2612.24780v1](https://arxiv.org/abs/2612.24780v1), sections 3 and 4: image-conditioned SVG inverse rendering, reference/render comparison, selected positive/negative examples, RGB and OCR rewards and five-dimensional visual assessment. Its reported 68.6/100 uses a 500-image, 15-category benchmark, not film quality. [Model](https://huggingface.co/baidu/Unlimited-SVG) and [benchmark](https://github.com/ernie-research/Unlimited-SVG-Bench).

These studies support the existing architecture, not replacement of it. The new implementation adds pixel evidence and explicit visual requirements to existing Vector Arena observations. It preserves current ranks, technical gates, human decisions and admission policy; it cannot admit an asset. No new runtime or registry dependency, model SDK, downloads, paid calls or GPU operations. Pillow is already used by the existing SVG rendering path and is required for this optional research utility.

## Existing evidence that constrains adoption

VS-02R on WSL2/RTX 2060 12 GB, pinned checkpoint b6398465…, completed four runs at 1024px; peak 11,700–11,868 MiB. Two of three unique raw outputs passed safety validation; the third (CHAR-001) was rejected. VS-02N produced a separately tracked sanitised derivative of that failure, not a retroactive raw pass. Simple icon edit locality is proved; general semantic groups, animation readiness and 2048px resource suitability are not. Reuse the installed model under the exclusive GPU lease; do not install again, co-load Jeveration or claim accelerated inference from active parameter count.

## Implemented seam

`video_harness.vector_verification`:
- `verify_vector` reads a snapshot, uses the current safe SVG profile before invoking the existing renderer, hashes normalized SVG and exact reference/preview bytes. Optional `preview_path` retains a new preview exclusively; no overwrite.
- `image_metrics` computes RGB MAE, MSE and PSNR on white-composited, aspect-preserving padded images. This is our protocol, not the paper's official aggregate; LPIPS and OCR are not implemented.
- `question_report` records separately the five categories of image-specific questions with externally supplied answers and explicit missing/unknown states. Questions are content-addressed. No autonomous visual judge or independent human review is implied.
- `compare_questions` reports improvements and regressions, including loss of previously passing protected requirements and currently unresolved protected requirements. Compare only the same frozen question set and evaluator; caller must also ensure matched reference and render conditions.
- `record_verification` attaches a report to the existing assessed vector candidate, verifies candidate identity and current artifact digest, and uses optimistic Arena update. It does not modify ranking score or approval state. Observations must come from trusted orchestration (it is not a cryptographic attestation of the renderer or reviewer).

Example (existing Arena candidate, no inference):
```python
from pathlib import Path
from video_harness.arena import ArenaStore
from video_harness.vector_verification import verify_vector, record_verification

report = verify_vector(
    Path("build/asset.svg"), Path("build/reference.png"),
    preview_path=Path("build/verification-preview.png"),
)
record_verification(ArenaStore(Path("build/arena")), "existing-set", "candidate-id", report)
```

Unit test: `python -m unittest discover -s tests -p test_vector_verification.py -v`.
Four focused tests passed against relevant source modules retrieved from pinned main; successful render integration uses a mocked renderer, unsafe input uses a real profile validator. The execution environment had no rsvg-convert, so a fresh actual render was NOT tested. Complete repository/canonical test suite was not available here. No new model execution. `VS-PAPER-01-REPLAY.json` contains real CPU pixel results on two previously retained VS-02R reference/preview pairs (not fresh generation or an independent evaluation).

## Phase 04 workstream handoff

| Stage | Existing owner/seam | Deliverable and gate |
|---|---|---|
| A: verify | Vector Arena / VS-01 | This branch. Local replay and real rsvg smoke test on host; run canonical suite, no rank change. |
| B: project image into reusable components | VART-01 / VM-02 | Freeze 12 representative owned/licensed images (4 props, 4 environment elements, 4 actor views); compare authored/constrained SVG, current Unlimited-SVG, retained raster; use source/preview hashes, 5 dimensions of questions, pixel metrics, safe-profile, component map and explicit editability tests. Report all failures and cost; no safety bypass. |
| C: controlled revisions | VR-01 / VM-02 | For qualified assets, test recolour, movement and object removal with expected and protected checks. Require zero out-of-scope component edits, visual target satisfied, all protected checks passing, existing revision and world-state checks. A static image is not a rig. |
| D: film transfer | VART-01 / VP-03 | Use at least one approved component in the matched 30-second pilot; compare against original path, review actual motion, identity, scene coherence, voice, story and measured build cost. If no improvement, retain fallback. Do not start full film before existing pilot review. |
| E: learning evidence | future VI-02 / learning proposal | Collect versioned reference/program/preview/question/answer/decision pairs with rights and provenance; retain negatives. Separate development from independently withheld evaluation. No training now, no automatic self-improvement claim. |

Stage B is a bounded *proposed* experiment, not yet authorised model spending/downloads or a requirement to block other Phase 04 workstreams. Before B, inventory available assets and freeze the set and comparison budget; baseline already installed models only. VI-01B independence gate unchanged. Prefer actual human review to auto-promoting based on similarity. Update Phase 04 integration ledger after specialist review; no merge or promotion of this experimental branch without normal qualification.
