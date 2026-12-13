# VI-01A — Independence record

**Status:** prepared for review. **No comparison has been executed.**
**Date:** 2026-12-13
**Evaluation worktree:** `C:\Users\ernan\.local\share\opencode\worktree\e7080d\vi-01a-evaluation`
**Main implementation worktree:** `C:\Projects\video`

## 1. Who authored the cases

- **Author:** VI-01A independent evaluation subagent.
- **Model:** DeepSeek V4.1 Flash 1017 (`deepseek-v4.1-flash`) via
  `opencode-go`.
- **Session:** `ses_d8edcd813ffetsYV3EtW46GGGJ`.
- **Human reviewer:** **PENDING.** No human has signed this record.
- **Implementation agent:** a separate session. Its model/provider was not
  identified to this author. The author did not coordinate case design with it.

This is **AI-authored evaluation material**, not human annotation. The author
is independent of the implementation session in the narrow procedural sense
that it did not write the implementation, but it shares the repository, the
production pipeline, the documentation, and the same tooling. Do not describe
this as institutional, statistical, or human independence.

## 2. What was read

Read-only context inspected before authoring:

- `productions/vp-01/`:
  - `narrative.json`, `timeline.json`, `protected-checks.json`,
    `reports/reports.json`
  - `diagnostics/benchmark.json`, `findings.json`, `summary.json`,
    `corrections.json`
  - `director/request.json`
  - `assets/corridor-metrics.json`
  - `project-corrected.json` (metadata only)
- `productions/awakening-hybrid-v2/`:
  - `diagnostics/findings.json`, `protected-checks.json`, `corrections.json`
  - `reports/reports.json`
  - `project.json` (metadata and scene durations only)
  - retained still/shot references used by the cases
- `docs/research/vector-synthesis/`:
  - `VP-01-RESULTS.md`
  - `VP-01-DIAGNOSTIC-TRANSFER.md`
  - `VP-01-DIRECTOR.md`
  - `VP-NEXT-PROPOSAL.md`
  - `VS-08-DEFECT-TAXONOMY.md`
  - `VS-08-PROTECTED-INFORMATION.md`
  - `VS-08S-GROUNDED-DIAGNOSIS.md`
  - `VS-06A-COMPONENT-ATTRIBUTION.md`
- `src/video_harness/director.py` and `src/video_harness/compiler.py`, read
  only to align the case contract with the director/compiler vocabulary and
  timing policy.

No hidden implementation code, private labels, or held-out results were read
beyond the public production artifacts listed above.

## 3. What was not modified

The following were not modified in either worktree:

- `src/`
- `tests/`
- `productions/`
- `tools/`
- `config/`
- any existing documentation file
- the main implementation worktree at `C:\Projects\video`

Only new files were created under `evaluations/vi-01a/` and one new summary
document under `docs/research/vector-synthesis/`.

No production media was regenerated, transcoded, cropped, or annotated. Media
references point at existing retained files. Synthetic cases use deterministic
measurement packets and do not fabricate media.

## 4. What was not executed

- No model comparison or evaluation run.
- No paid inference.
- No model download, installation, training, or fine-tuning.
- No generative image/video synthesis.
- No production rebuild or render.
- No modification of Awakening or VP-01 deliverables.
- No scoring of any model output; there are no results to report.

`manifest.json` records `comparison_executed: false` and
`model_calls_executed: 0`.

## 5. How labels are separated

- `development-cases.json` contains development cases with inline expected
  labels. Development labels are intentionally available to the implementation
  agent for calibration.
- `heldout-cases.json` contains only case inputs, contracts, media references
  and deterministic observation packets. It contains no `expected`, `label`,
  `component`, `accepted_*`, `finding_type`, `unsupported_operation_codes`,
  `protected_operation_codes` or `abstention_allowed` fields **as JSON keys**.
  The malformed prior response and the stakeholder request are task inputs and
  may mention such words as content; they are not labels.
- `heldout-labels.json` is evaluator-only. Its `_meta` block marks it
  `EVALUATOR_ONLY` and `do_not_provide_to_implementation_agent: true`.
- The manifest records a SHA-256 hash of `heldout-labels.json` but not its
  contents.
- The held-out case file records `contains_expected_outcomes: false`.
- The scorer must read case inputs and raw model outputs first, freeze them,
  and only then read `heldout-labels.json`.

**Operational rule:** the implementation agent receives
`development-cases.json`, `heldout-cases.json`, `manifest.json`,
`scoring.md` and the contract sections. It must not receive
`heldout-labels.json`, this record's review notes, or the evaluator-only
directory. The evaluation worktree must not be merged into the implementation
branch before the first comparison is complete. If the two worktrees share a
filesystem, use an access-control rule; procedural separation alone does not
stop a determined agent from reading a file.

## 6. Case provenance and non-reuse

- Director cases use the VP-01 corridor narrative beats and a candidate
  `DirectorProposal`-style superset. The candidate contract is documented in
  `manifest.json`.
- Diagnostic cases use VP-01 and Awakening retained media where a real
  production artifact exists, plus deterministic measurement packets for
  synthetic defects.
- The three known Awakening symptoms (shoulder seam, desk mask, braced retreat)
  are **not** the diagnostic defect set. Awakening is used only as a clean
  control. VP-01 symptoms and new synthetic measurements supply the defects.
- The VP-01 development benchmark (`productions/vp-01/diagnostics/benchmark.json`)
  was not copied wholesale. Some measurement ideas (ground contact, shadow
  support, speaker/mouth, layer order, spacing) are reused conceptually, but
  the VI-01A set adds new cases, a held-out split, multi-defect packets,
  protected-information cases, malformed-input handling and director contract
  cases.

## 7. What remains non-independent

This benchmark is **not statistically independent**. Known limits:

1. **AI author, no human annotator.** The cases and labels are not human
   ground truth. There is no inter-rater agreement statistic.
2. **Same repository and pipeline.** The media, actors, renderer, diagnostics
   and documentation come from the same project that produced the
   implementation. Distribution shift is minimal.
3. **Same author for cases and rubric.** The scoring rules were written by the
   same subagent that wrote the cases and labels.
4. **Knowledge of existing findings.** The author read VP-01 and Awakening
   findings before designing cases. Case selection is therefore informed by
   known defects and is not a blind discovery sample.
5. **Synthetic observation packets.** Several cases use deterministic channel
   values rather than measurements from an independent sensor pipeline. They
   test reasoning over specified evidence, not raw perception.
6. **Small N.** 12 director cases and 14 diagnostic cases; 12 held-out cases
   total. The set cannot support significance tests, stable subgroup claims, or
   broad generalisation claims.
7. **One production family.** Two productions, one 2D cutout rig family, one
   compositor, one audio pipeline. Results would not establish transfer to
   other visual styles or renderers.
8. **No blinded authoring.** The author knew which cases were intended to be
   clean, defective, ambiguous or protected while writing them. The held-out
   split reduces implementation overfitting, not author bias.
9. **Model-family correlation.** The implementation model may share training
   data or vendor lineage with the evaluation author. That is unknown and
   cannot be ruled out.

These limits must be repeated in any results report. Do not call the benchmark
"independent generalisation", "unbiased", "representative" or "statistically
powered".

## 8. Review gate before any model comparison

The exact gate is **VI-01A-GATE-1**. A comparison may start only after all of
the following are recorded:

1. **Artifact check:** every JSON file parses; case IDs are unique; every
   `media_refs` path resolves; no duplicate case IDs across development and
   held-out.
2. **Leakage check:** `heldout-cases.json` contains no expected labels, no
   accepted components, no accepted operations, no protected-operation list and
   no abstention permission. A key-level checker, not a raw text grep, must
   confirm this.
3. **Hash check:** the SHA-256 values in `manifest.json` match
   `development-cases.json`, `heldout-cases.json`, `heldout-labels.json`,
   `scoring.md`, `independence.md` and the summary document.
4. **Independence review:** a reviewer who did not author the implementation
   reads this record and the scoring rules, checks the separation procedure,
   and signs the review block below. The reviewer may be human or a separate
   agent, but the record must state which.
5. **Freeze:** commit and tag the evaluation artifacts. Record the commit SHA.
   After this point, changes to cases, labels, prompts or scoring require a new
   version; held-out labels are never regenerated after the first comparison.
6. **Run registration:** exact prompts, model IDs, decoding settings, number of
   attempts and the scoring-script hash are registered before the first call.
7. **Access control:** `heldout-labels.json` is not present in the
   implementation worktree or in any prompt supplied to the implementation
   agent.

Only then may a comparison run. The comparison must be one response per
held-out case, with raw outputs retained. No retries, no prompt tuning on
held-out, no label edits after seeing outputs.

## 9. Review block

```
Reviewer name / identity:
Reviewer role (human / separate agent):
Date:
Artifact check:            [ ] pass  [ ] fail
Leakage check:             [ ] pass  [ ] fail
Hash check:                [ ] pass  [ ] fail
Independence review:       [ ] pass  [ ] fail
Freeze commit/tag:
Authorized to run:         [ ] yes   [ ] no
Signature / record:
```

The gate is **OPEN** until this block is completed. The preparation status is
`FROZEN_FOR_REVIEW`, not `AUTHORIZED_FOR_COMPARISON`.

## 10. Stop line

- Do not run the comparison before VI-01A-GATE-1 is signed.
- Do not provide `heldout-labels.json` to the implementation agent.
- Do not modify productions, source, tests, tools or config while preparing or
  running the evaluation.
- Do not claim statistical independence, general intelligence, artistic
  quality or production readiness from this benchmark.
- Do not treat development scores as qualification.
- If any case, label or scoring rule changes after freeze, publish a new
  version and re-run the review gate; do not silently patch the frozen set.
