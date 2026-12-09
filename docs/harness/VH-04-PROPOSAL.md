# VH-04 — Proposal: scene intelligence (persistent characters)

VH-03 proved two models can cooperate sequentially with complete evidence.
The next gap is memory: every generation starts from a text prompt, so
nothing accumulates. VH-04 should make characters persist across scenes.

## Scope (narrow, reuse-first)

1. Promote `library.py` catalogue use into planning: `plan_with_library`
   evidence already shows the mechanism; wire one recipe path into a CLI
   flow (`video plan --recipe ...` or equivalent) with receipts.
2. Persistent character reference: register BENCH-001/c00 as the first
   versioned character asset (image + provenance + identity fingerprint),
   reusable as `reference_images` in generation requests.
3. Consistency check: generate the same character in a new scene, observe
   with Qwen (count/identity attributes), compare against the reference
   observation — first machine-measured identity-continuity signal.
4. Accept the likely outcome that 512px single-image references drift;
   record the drift honestly rather than claiming persistence prematurely.

## Acceptance sketch

One character generated once, referenced twice, all three artifacts
retained with observations; measured similarity reported with method and
limits; no claim of identity preservation beyond what the evaluator
demonstrates. Registry gains a character asset kind only when the
mechanism earns it.
