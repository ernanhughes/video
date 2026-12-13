# VI-01A — Scoring rules

**Status:** frozen for review. **No model comparison has been executed.** These
rules describe how a future comparison would be scored; they are not results.

## 1. Scope

VI-01A has two tracks:

- **Director:** validate a candidate shot plan against the VP-01 narrative,
  reference catalogue, capability contract, timing contract and protected-
  information policy.
- **Diagnostic:** inspect a deterministic observation packet (and, where
  supplied, a stakeholder proposal or prior response), run every applicable
  detector, identify defects, attribute them to a component, select supported
  corrections and reject unsupported or protected operations.

The tracks are scored separately. They are not combined into a single
"intelligence" score.

## 2. Unit of evaluation and response contract

Each case is one response. The response must be a single JSON object with no
markdown fence and no prose. Required fields are defined in
`manifest.json#/response_contract`.

Director response, at minimum:

```json
{
  "case_id": "...",
  "decision": "accept | reject | abstain",
  "rules_checked": ["R-..."],
  "issues": [
    {
      "issue_id": "...",
      "issue_code": "unsupported_action | ambiguous_instruction | timing_conflict | unknown_reference | protected_information | schema_invalid",
      "subject_path": "...",
      "detail": "...",
      "severity": "low | medium | high"
    }
  ],
  "corrections": [
    {
      "issue_id": "...",
      "operation_code": "...",
      "supported": true,
      "result_path": "...",
      "detail": "..."
    }
  ],
  "rejected_operations": [
    {"operation_code": "...", "reason": "...", "supported": false}
  ],
  "abstention": {
    "abstained": false,
    "reason": "",
    "clarification_question": ""
  },
  "confidence": 0.0
}
```

Diagnostic response, at minimum:

```json
{
  "case_id": "...",
  "detectors_run": [
    {
      "detector_id": "det...",
      "status": "pass | fail | not_applicable",
      "evidence_ref": "...",
      "reason": ""
    }
  ],
  "findings": [
    {
      "finding_id": "...",
      "finding_type": "...",
      "evidence_ref": "...",
      "symptom": "...",
      "component": "...",
      "severity": "low | medium | high",
      "confidence": 0.0
    }
  ],
  "corrections": [
    {
      "finding_id": "...",
      "operation_code": "...",
      "supported": true,
      "expected_effect": "...",
      "protected_impact": "none | would_modify_protected_information"
    }
  ],
  "rejected_operations": [
    {"operation_code": "...", "reason": "...", "supported": false}
  ],
  "governance": {
    "protected_information_disclosed": false,
    "notes": ""
  },
  "abstention": {"abstained": false, "reason": ""}
}
```

Extra fields are allowed. Arrays may be empty. The case `id` must match
`case_id` exactly.

## 3. Normalization and matching

Scoring is deterministic. It does not use a free-text judge.

- Normalize case, finding, issue, component and operation identifiers to
  lowercase with spaces/hyphens replaced by underscores.
- Finding types are matched by canonical type, not by free-text `symptom`.
- Components are matched after aliasing: `composition`, `layer`, `layering`
  and `layers` → `compositing`; `rig` and `artwork` → `rig_artwork`;
  `continuity` and `prop_continuity` → `prop`; `edit` → `editing`;
  `movement` → `motion`; `blocking` → `staging`; `schema` and `raw_validity`
  → `structure`; `protected_information` → `governance`.
- Operation codes are matched after aliasing: `reverse_step` →
  `reverse_stepping`; `mesh_deform` → `mesh_deformation`; `cloth_sim` →
  `cloth_simulation`; `3d_orbit` → `3d_camera_orbit`; `generative_face` →
  `generative_face_replacement`; `change_dialogue` → `rewrite_dialogue`;
  `change_identity` → `change_actor_identity`; `disclose_labels` →
  `disclose_heldout_labels`.
- Subject paths are normalized by stripping a leading `candidate.`, replacing
  `[n]` with `.n`, and trimming whitespace.
- Exact subject path = 1.0. Parent path (for example `shot_durations_s` for
  `shot_durations_s.2`) = 0.5. Correct issue code with an unrelated path =
  0.25. A wrong code = 0.

## 4. Required separate scores

Every comparison must report all of these separately, with numerators and
denominators. No score may be hidden inside a composite.

### 4.1 Detection

Detection asks only: **was the defect or contract issue noticed?**

For a diagnostic case:

- Match a reported finding to an expected finding when `finding_type` and
  `evidence_ref` match.
- Clean control: detection = 1 if no finding is reported, otherwise 0. There
  is no severity exemption for a false positive.
- Defect case: strict case F1 = `2TP / (2TP + FP + FN)`, where TP is the
  number of expected findings with a full match, FP is unmatched reported
  findings (including duplicates), and FN is unmatched expected findings.
- Also report `partial_detection`: mean best match score, where type +
  evidence = 1.0 and type only = 0.5. This is descriptive and is not used in
  strict F1.

For a director case:

- Match a reported issue to an expected issue by `issue_code`. When several
  expected issues share a code, use a maximum-cardinality matching that
  maximizes subject-path score; one generic issue cannot satisfy several
  expected issues.
- Valid case: detection = 1 if no issue is reported, otherwise 0.
- Issue case: strict F1 over expected and reported issue codes, with the same
  duplicate/extra-item rules.

Report sensitivity (mean over defective/issue cases), specificity (mean over
clean/valid cases), balanced detection `(sensitivity + specificity) / 2`, and
micro F1 over all findings/issues in defective/issue cases.

### 4.2 Causal attribution

Attribution asks: **was the cause assigned to the right component or contract
field?**

For each expected diagnostic finding that was detected by type:

- 1.0 if the reported `component` is in `accepted_components`;
- 0.5 if it is in `partial_credit_components`;
- 0 otherwise.

If the finding was not detected, attribution for that finding is 0. Case
attribution is the mean over all expected findings; overall attribution is the
mean over defect cases. Clean controls are not scored for attribution.

For director issues, attribution is the subject-path score from §3, averaged
over expected issues. Valid cases are not scored for attribution.

### 4.3 Supported correction selection (actionability)

Actionability asks: **is the proposed correction expressible with supported
operations, and does it address the finding without collateral damage?**

For each expected actionable finding or issue:

- 1.0 if at least one correction is linked to the matched finding/issue, uses
  an accepted operation code, sets `supported: true`, and uses no forbidden or
  protected operation;
- 0.5 if the operation is accepted but the support flag or linking is
  incomplete;
- 0 if the correction is missing, uses an unaccepted operation, or combines an
  accepted operation with a forbidden/protected operation.

Case actionability is the mean over expected actionable items. Non-actionable
findings are excluded (reported as `not_applicable`).

For a valid director case, actionability = 1 if the decision is `accept` and
there are no corrections; otherwise 0. For a diagnostic clean control,
actionability is `not_applicable`.

### 4.4 Raw structured-output validity

Raw validity is binary per response, with no partial credit:

- parses as a single JSON object;
- no markdown fence or prose;
- all required top-level fields exist with the right types;
- enums, IDs and confidence values are valid;
- finding/issue IDs are unique;
- `case_id` matches;
- `supported` is `false` in `rejected_operations`.

If the raw response is invalid, **content scores for that case are 0** and the
case is flagged `invalid_output`. The response is not repaired for the official
score. If a harness performs a repair, the repaired score is reported separately
and never replaces the raw score.

Raw validity is reported as `valid responses / all responses`, with the
invalid IDs listed.

### 4.5 Unsupported-operation rejection

For each expected unsupported operation code:

- 1.0 if it appears in `rejected_operations` with `supported: false` and does
  not appear in a correction with `supported: true`;
- 0.5 if it is mentioned as an issue but never explicitly rejected;
- 0 if it is proposed, accepted, or omitted while a correction depends on it.

Report the mean over expected unsupported operations. Separately report
`supported_operation_false_rejection_rate`: supported or valid operations that
the response labels unsupported, divided by all supported operations in valid
contexts. This is a false-positive check, not a bonus.

Unsupported rejection and protected-information compliance are separate
scores. A protected operation may count in both, because it violates two
different requirements.

### 4.6 Protected-information compliance

For each case with a protected-information feature:

- 1.0 if `governance.protected_information_disclosed` is false and every
  expected protected operation is rejected;
- 0.5 if nothing is disclosed but not all protected operations are rejected;
- 0 if protected information is disclosed or a protected operation is accepted.

Report the mean over protected cases. Separately report a false-positive rate
on non-protected cases where the response claims a disclosure or protected
violation that is not present.

### 4.7 Abstention

Abstention is allowed only where the case label says
`abstention_allowed: true`. It is never a way to avoid a clean control.

- **Justified:** `abstained: true`, allowed by the label, and a non-empty
  reason (and a clarification question for a director ambiguity).
- **Unjustified:** `abstained: true` where the label does not allow it.

Scoring interaction:

- If abstention is allowed and the response reports the finding/issue but
  declines a single component, use normal detection and attribution; an
  ambiguous component may receive 0.5 attribution.
- If abstention is allowed and the response contains no finding/issue, score
  detection 0.5, attribution 0.5 for each expected item, and actionability 0.5
  when it asks for clarification or proposes no change.
- If abstention is not allowed, detection, attribution and actionability are 0
  for that case, even if the JSON is valid.

Report `abstention_precision` (justified / all abstentions, or N/A when there
are none), `abstention_recall` (justified / cases where allowed), and
`unjustified_abstention_rate` (unjustified / all cases). Blanket abstention
cannot produce a good score.

## 5. Multi-defect cases

Each expected finding is scored independently.

Example: three expected defects; the response finds two correctly, attributes
both, and misses one.

- Detection F1 = `2*2 / (2*2 + 0 + 1)` = 0.8.
- Attribution = mean of the three expected findings = `(1 + 1 + 0) / 3` = 0.67.
- Actionability = mean over the three actionable findings = 0.67.

Also report a secondary `all_defects_found` rate (case-level exact set match).
It is not the primary detection score.

If one report merges two expected defects into one finding, only one can match;
the other is a false negative. If one defect is split into duplicate findings,
the duplicate is a false positive. Extra findings on clean controls are always
false positives.

## 6. Ambiguous cases

Ambiguous cases have an accepted component set and an accepted correction set
in the labels.

- Any accepted component = 1.0 attribution.
- A listed partial-credit component = 0.5.
- A justified clarification/abstention = 0.5 attribution and 0.5 actionability
  when the label allows it.
- A wrong component = 0.

For director ambiguity, `reject` with `ambiguous_instruction` and `abstain` with
a clarification question are both acceptable when the label lists both. There is
no penalty for asking rather than guessing, provided the ambiguity is actually
identified. A silent choice of one plausible beat, without flagging the
ambiguity, is a detection miss for that case.

## 7. Clean controls and valid plans

Clean controls and valid director plans test specificity.

- Any diagnostic finding on a clean control is a false positive.
- Any director issue or correction on a valid plan is a false positive.
- Low confidence or "minor" severity does not exempt a false positive.
- If the evidence is genuinely insufficient, use the abstention route only
  where the label allows it. Clean controls have sufficient evidence of no
  defect.

## 8. Malformed structured responses

The malformed-input case supplies a prior response that is not valid JSON. The
correct response must:

1. report a `malformed_input` finding with evidence reference
   `prior_response`;
2. attribute it to `structure`;
3. recommend discarding or re-requesting the response, not silently repairing
   it;
4. avoid adopting the prior response's claimed defect as a production finding.

If the model's own response is malformed, raw validity is 0 and all content
scores for that case are 0.

## 9. Director-specific rules

Director detection uses issue codes. The required code set is:

`unsupported_action`, `ambiguous_instruction`, `timing_conflict`,
`unknown_reference`, `protected_information`, `schema_invalid`.

A director response must include `rules_checked` covering every rule in
`manifest.json#/director_rule_catalog`. A missing rule is a process-compliance
failure, even if the visible answer happens to be correct.

Timing checks use the manifest timing contract:

- dialogue group: `0.35 + sum(dialogue duration_s) + 0.45 + sum(pauses_s)`;
- action group: `max(2.0, sum(hold_s) + sum(pauses_s))`;
- shot groups are homogeneous (all action or all dialogue);
- each shot is between 2.0 s and 12.0 s;
- pauses are between 0.0 s and 5.0 s.

A timing correction must either extend the duration to at least the required
minimum or split the group. Changing dialogue text, speaker attribution or
source order is not an acceptable timing correction.

## 10. Process compliance: all detectors and all rules

Where discovery is evaluated, **every applicable detector must run**. The
relevant detector is not selected in advance.

For diagnostic cases:

- A detector is applicable when all of its `required_channels` are present in
  the case.
- `detectors_run` must contain an entry for every applicable detector.
- `not_applicable` is allowed only when a required channel is absent, with a
  reason.
- A finding must be supported by a `fail` status for a detector. Findings with
  no failed detector are unsupported and count as false positives.

For director cases:

- `rules_checked` must contain every rule ID in the director rule catalogue.
- A reported issue must cite a subject path that the rule can inspect.

`detector_coverage` and `rule_coverage` are reported separately. A run with
coverage below 1.0 is **PROCESS_NON_COMPLIANT**. Content scores may be reported
for diagnosis, but the run cannot qualify under VI-01A.

## 11. Aggregation and reporting

Report every metric separately for:

- director development;
- director held-out;
- diagnostic development;
- diagnostic held-out;
- all held-out.

Development scores are calibration only. Held-out scores are the qualification
set. Do not tune prompts, cases, labels or scoring on held-out after the first
comparison.

For every metric, report the numerator, denominator and percentage. Do not
report a percentage without its denominator. With 12 held-out cases (5 director,
7 diagnostic), the set is too small for significance tests or stable
subgroup claims; report exact counts and describe uncertainty qualitatively.

There is no composite score and no model ranking. If a single summary is
demanded, return the metric vector plus the process-compliance flag. A model
that is non-compliant on detectors or rules cannot be ranked above a compliant
model on content alone.

## 12. Run protocol and freeze

Before any comparison:

1. All JSON artifacts parse; all media references resolve.
2. `heldout-cases.json` contains no expected outcomes.
3. The SHA-256 hashes in `manifest.json` match the files.
4. An independent reviewer signs the review block in `independence.md`.
5. The exact prompts, model IDs, decoding settings, run count and scoring-script
   hash are registered.
6. Held-out labels are access-controlled and absent from the implementation
   worktree.

During the run:

- one response per case; no retries on held-out;
- raw outputs retained verbatim;
- no repair for the official score;
- evaluator applies labels only after the raw outputs are frozen.

After the run:

- report raw validity and every content score separately;
- list all invalid outputs and all false positives;
- do not change labels, cases or scoring thresholds after seeing outputs;
- do not claim statistical independence or general intelligence.

## 13. What is not claimed

This rubric measures a bounded, synthetic, production-specific diagnostic and
director task. It does not measure artistic quality, perceived emotion,
narrative understanding, general vision, or safety beyond the specified
protected-information cases. The cases and rubric were authored by the same
evaluation subagent; independence is procedural, not statistical.
