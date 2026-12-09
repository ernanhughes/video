# VH-03 — Vision qualification (Qwen2.5-VL-3B, local)

Status: global `adapter_integrated`; `vision.semantic_evaluation`
owner_demonstrated (12 successful blind observations with receipts:
8 eval + 4 arena). Not independently qualified; never production approval
on this dataset.

## Observed behavior (evidence, not claims)

| Dimension | Result |
|---|---|
| Person count, people present | 3/3 correct (1, 1, 2 across nat + arena set) |
| Person count, empty scenes | consistent abstention (None), never 0-by-guess — honest |
| Objects | reasonable ("computer monitors", "dots") + one hallucination (tree/sky on blank) |
| Setting | plausible ("indoor", "laboratory", "space station control room") |
| Attributes | phrasing mismatch with spec vocabulary ("shirt" vs "blue uniform") |
| Repeatability | same image → same structure (arena set stable across calls) |
| Prompt sensitivity | NOT_EVALUATED (single fixed blind prompt by design) |
| Image-change sensitivity | demonstrated (counts track 0/1/2/3+ across cases) |
| Cost | ~22–36 s/observation cold, ~8.8 GB peak total GPU |

## Alignment limits (deterministic substring rule)

Passes only verbatim vocabulary overlap: "terminal" fails against
"computer monitors", "blue uniform" against "shirt". Gross defects
(wrong count, prohibited present, missing major element) are caught;
fine selection is not expressible — advisory rankings tie and the human
decides, on the record. Tuning the rule to the observed vocabulary would
be gaming the metric; the rule stays literal and the limitation stays
documented.

## Held-out set (never observed)

`nat-bench004` (corridor, 0), `nat-sunflower-s1` (0) — for future
evaluator comparisons. Observing them casually voids their value.
