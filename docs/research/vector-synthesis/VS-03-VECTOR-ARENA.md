# VS-03 — Vector Arena

Vector Arena reuses the accepted Shot Arena (`video_harness.arena`). There is
no competing ranking database.

## 1. Additive representation

`CandidateRecord` gains:

- `representation`: `raster` | `vector` | `geometry` (default raster);
- `approach`: e.g. `direct-svg`, `constrained-svg`, `operations`.

`AssessmentRecord` gains:

- `representation`;
- `vector_metrics` (profile metrics);
- `editability` (locality/revision results).

Existing ranking semantics are unchanged: technical validity is the primary
key, so an unsafe/invalid vector document cannot outrank an eligible one.
`pass_rate` remains the semantic requirement coverage on the decided set.

## 2. Adapter

`video_harness.vector_arena.add_vector_candidate`:

- writes the exact SVG bytes to the candidate artifact path;
- records the SHA-256 digest and safe-profile/compiler diagnostics;
- builds structural requirement verdicts (`evidence_source:
  vs03-structural`);
- stores vector metrics and editability evidence;
- persists through `ArenaStore` (atomic save/revision checks).

`measure_editability` applies bounded revisions, compares per-component
signatures, and reports changes outside the selected component (including
ancestor allowances).

## 3. What the accepted metrics mean

| Dimension | Measurement |
|---|---|
| Safe-profile validity | `compiled.ok` / `validate_svg_text` |
| Required semantic groups | explicit presence checks in the requirement list |
| Structural metrics | element/path/group/command counts, depth, bytes |
| Revision locality | changed components outside target = 0 |
| Render evidence | preview path recorded in the assessment |
| Human preference | separate; no fabricated assessment |

## 4. Tests

`tests/test_vector_ops.py`:

- a valid operation candidate and a technically invalid candidate are
  ranked with the valid one first;
- the invalid candidate retains structural metrics but cannot win;
- requirement coverage is `1.0` only when all declared groups are present;
- revision locality reports `outside_change_total == 0`.

## 5. Limitations

- No model candidates exist in this pass; the arena has only fixture
  candidates.
- Structural requirement coverage is not an artistic quality score.
- Human acceptance/admission remains the existing explicit path; vector
  candidates cannot auto-admit.
- Visual attractiveness is deliberately not used to overrule safety.
