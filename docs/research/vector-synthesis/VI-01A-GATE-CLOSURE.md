# VI-01A — Gate closure

**Gate:** VI-01A-GATE-1  
**Status:** **CLOSED_WITH_LIMITATION**  
**Independent held-out qualification:** **NOT ESTABLISHED**  
**Comparison executed:** **NO**  
**Model calls executed:** **0**

## 1. What was reviewed

The evaluation preparation at branch `vi-01a-evaluation`, commit `15c5fdb`, was
reviewed:

- `evaluations/vi-01a/manifest.json`
- `development-cases.json` — 14 cases
- `heldout-cases.json` — 12 cases, no expected-label keys at the JSON level
- `heldout-labels.json` — evaluator-only
- `scoring.md`
- `independence.md`
- `VI-01A-EVALUATION-PREPARATION.md`

All JSON parses. The manifest’s file hashes and byte counts match the retained
artifacts. The held-out inputs do not contain the expected-label keys checked by
the author. No labels were used to tune the implementation during this review.

## 2. Roles

| Role | Assignment | Status |
|---|---|---|
| Evaluation author | VI-01A independent evaluation subagent (`ses_d8edcd813ffetsYV3EtW46GGGJ`) | assigned |
| Implementation owner | VM-01 implementation agent | assigned |
| Held-out label custodian | none | **NOT ASSIGNED** |
| Execution owner | none | **NOT ASSIGNED** |
| Scoring owner | none | **NOT ASSIGNED** |
| Reviewer | none | **PENDING** |

## 3. Access-control finding

`heldout-labels.json` is in the `vi-01a-evaluation` worktree on the same
filesystem as the implementation worktree. The implementation agent has
filesystem and Git access. There is no OS-level ACL, encrypted store, separate
custodian or execution boundary preventing the labels from being read.

Separate filenames are not access control. The held-out set is therefore
**procedurally separated but not genuinely sealed**.

This is the exact blocker to claiming an independent held-out qualification.

## 4. Gate checks

| Check | Result |
|---|---|
| JSON artifacts parse | PASS |
| Held-out inputs contain no expected-label keys | PASS |
| Manifest hashes match artifacts | PASS |
| Human reviewer signed | **FAIL / PENDING** |
| Evaluation committed | PASS (`15c5fdb`) |
| Evaluation tagged | PASS (`vi-01a-evaluation-v1.0.0`) |
| Prompts registered | **NO** |
| Model route registered | **NO** |
| Decoding settings registered | **NO** |
| Attempt policy registered | **NO** |
| Scoring-script hash registered | **NO** |
| Held-out labels absent from implementation filesystem | **NO** |

## 5. Decision

**Do not execute VI-01B as an independently sealed held-out benchmark.**

The prepared set may be used only as a **separate-author, non-blind operational
comparison** if the owner explicitly accepts that limitation. Results from such
a run must be labelled `SEPARATE_AUTHOR_NON_BLIND`, not
`INDEPENDENT_HELDOUT`.

Genuine independent qualification requires:

1. a human or access-isolated held-out custodian;
2. labels moved outside the implementation filesystem/Git history or protected
   by enforceable access control;
3. an execution owner and scoring owner distinct from the implementation agent;
4. reviewer sign-off in `independence.md`;
5. registered prompts, model route, decoding settings, attempt policy, budgets
   and scoring-script hash;
6. confirmation that held-out labels are absent from every prompt and
   implementation worktree.

## 6. Stop line

Do not run the comparison until the owner either:

- appoints an independent custodian and reviewer, or
- explicitly accepts the separate-author, non-blind limitation.

Do not use held-out labels to improve production behaviour. Do not report
results that have not been produced.
