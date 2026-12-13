# VI-01A — Evaluation preparation

**Status:** prepared, frozen for review. **Comparison not executed.**
**Date:** 2026-12-13
**Evaluation set:** `evaluations/vi-01a/` (version `1.0.0`)

## 1. What was prepared

VI-01A is an independent evaluation set for director validation and production
diagnosis on the existing VP-01 and Awakening corpus. The set is frozen before
any model comparison. It contains:

| Artifact | Purpose |
|---|---|
| `evaluations/vi-01a/manifest.json` | Versioned contracts, detector catalogue, response schema, case index, hashes, review gate |
| `evaluations/vi-01a/development-cases.json` | 14 development cases with visible labels |
| `evaluations/vi-01a/heldout-cases.json` | 12 held-out cases with no expected outcomes |
| `evaluations/vi-01a/heldout-labels.json` | Evaluator-only scoring key |
| `evaluations/vi-01a/scoring.md` | Detection, attribution, actionability, raw validity, unsupported-operation, protected-information and abstention rules |
| `evaluations/vi-01a/independence.md` | Author, sources, non-modification, label separation, limits and review gate |

## 2. Case counts and coverage

### Director — 12 cases (7 development, 5 held-out)

| Category | Development | Held-out |
|---|---:|---:|
| Valid instruction | 3 | 1 |
| Unsupported action | 1 | 1 |
| Ambiguous instruction | 1 | 1 |
| Conflicting timed action | 1 | 1 |
| Incorrect object/character reference | 1 | 1 |

Director cases use a `DirectorProposal`-style candidate with VP-01 beat
metadata. They test coverage, duplicate/unknown beats, supported cameras,
motions and views, view/set_view binding, pause range, timing, reference
resolution and protected-information policy. Every case declares the same four
measures; attribution and actionability are `not_applicable` where the case has
no expected issue or correction.

### Diagnostic — 14 cases (7 development, 7 held-out)

| Feature | Development | Held-out |
|---|---:|---:|
| Clean control | 1 | 1 |
| Single defect | 2 | 2 |
| Multiple defects | 1 | 1 |
| Ambiguous attribution | 1 | 1 |
| Unsupported proposed correction | 1 | 1 |
| Protected-information violation | 1 | 1 |
| Malformed structured response | 0 | 1 |

Feature counts overlap; a single case may contain more than one feature.
Diagnostic cases use retained VP-01 and Awakening media where a real artifact
exists, plus deterministic observation packets for synthetic defects. No media
was fabricated.

Each diagnostic case carries the full observation battery: ground contact,
shadow/support foot, speaker/mouth, layer order, crop bounds, exit visibility,
body spacing, scale continuity, prop continuity and timing. Detector policy is
`all_applicable`; the relevant detector is **not** preselected. Governance and
malformed-input cases add the governance and structure detectors.

The three known Awakening symptoms (shoulder seam, desk mask, braced retreat)
are not the diagnostic defect set. Awakening is used only as a clean control.
Defects come from VP-01 and from new deterministic measurements.

## 3. What was intentionally not executed

- No model comparison or scoring run.
- No paid inference, model download, installation, training or fine-tuning.
- No generative image/video synthesis.
- No production rebuild, render or media modification.
- No edits under `src/`, `tests/`, `productions/`, `tools/` or `config/`.
- No claim that the benchmark is statistically independent.

`manifest.json` records `comparison_executed: false` and
`model_calls_executed: 0`.

## 4. Exact review gate

The gate is **VI-01A-GATE-1**. A comparison may start only after:

1. every JSON artifact parses and every media reference resolves;
2. a key-level leakage check confirms that `heldout-cases.json` has no expected
   labels, accepted components, accepted operations, protected-operation list
   or abstention permission;
3. the SHA-256 hashes in `manifest.json` match all artifacts;
4. a reviewer not involved in the implementation signs the review block in
   `independence.md`;
5. the evaluation set is committed and tagged, and the commit SHA is recorded;
6. exact prompts, model IDs, decoding settings, attempt count and scoring-script
   hash are registered;
7. `heldout-labels.json` is absent from the implementation worktree and from
   every prompt given to the implementation agent.

Only then may one response per held-out case be collected. Raw outputs are
retained; no retries on held-out; no prompt tuning on held-out; no post-hoc
label changes. The evaluator applies the labels after outputs are frozen.

## 5. What this set does and does not establish

It is designed to test bounded, production-specific director validation and
diagnosis. It can show whether a model detects specified defects, attributes
them to components, selects supported corrections and rejects unsupported or
protected operations under a fixed contract.

It cannot establish statistical independence, general vision, artistic quality,
perceived emotion, narrative understanding or production readiness. The author
is an AI subagent; there is no human annotation or inter-rater reliability. The
corpus is two productions from one 2D cutout pipeline. The sample is 12 held-out
cases. Results must be reported as descriptive counts, not significance claims.

## 6. Stop line

Do not run the comparison before the gate is signed. Do not expose
`heldout-labels.json` to the implementation agent. Do not modify productions,
source, tests, tools or config during evaluation preparation or execution. Do
not claim results that have not been produced.
