# VH-03 — Multi-model execution (the demonstrated pattern)

Sequential, lease-guarded, evidence-complete. No co-residency (hardware
cannot host two large models); handoff is through persistent artifacts.

```text
lease acquire (Jeveration)
  generate N candidates (one-shot subprocess each, receipts + digests)
  technical assess (deterministic: decodable, dims, digest, non-blank)
lease release -> verified (total-GPU rule)
lease acquire (Qwen-VL)
  blind-observe each candidate (receipts, fixed neutral prompt)
lease release -> verified
align deterministically (no model call)
advisory rank (pass_rate desc, unassessed last; ties by id, honestly arbitrary)
human accept (explicit by + rationale; WARNING if unassessed)
```

Run as one command (`video candidates run-loop`) with resume: existing sets
are reused, missing steps execute, acceptance is always separate. Every
step writes receipts or arena JSON; the full trace (requests, fingerprints,
digests, observations, verdicts, decision) is inspectable offline.

Measured loop cost (4 candidates): ~5 min generation + ~2 min observation
+ free ranking. Proved: eviction between residents works, provenance is
complete, refusal paths (gate closed, cooldown, missing model) never touch
the GPU. Limitation: advisory signal is coarse (see VISION-QUALIFICATION);
the loop's intelligence today is gross-defect filtering + human selection,
not automatic improvement — R2d/R3 territory stays future work.
