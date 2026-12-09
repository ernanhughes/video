# VH-03 — Shot Arena specification v0.1 (`video_harness/arena.py`)

A candidate set freezes one scene specification and records everything
around it. States, in order: generated → technically valid → semantically
assessed → recommended → human accepted → production admitted. Skips are
visible (unassessed candidates rank last with basis "unassessed"; acceptance
without assessment carries an explicit WARNING).

## Schema

- `CandidateSet{id, spec{prompt, required[], prohibited[], expected_count,
  corpus, case}, candidates[], assessments{}, ranking[], human_decision{},
  created_at}` — one JSON file per set under `arena/`.
- `CandidateRecord{id, generator, request_fingerprint, seed, prompt,
  artifact_path, artifact_digest, technical_valid, technical_notes,
  created_run}`.
- `AssessmentRecord{candidate_id, evaluator, observation, verdicts[],
  pass_rate, evaluation_run}`.
- `RankingEntry{candidate_id, score|null, basis}` — basis strings describe
  the score, never authority.
- `HumanDecision{accepted_id, rationale, decided_by, decided_at}`.

## Commands (`video candidates ...`)

propose (generate + technical assess) · observe (blind + align) · compare
(advisory rank, never auto-accept) · accept (explicit human) · list ·
inspect · run-loop (fixed pipeline with resume) · estimate (cost from
measured receipts).

## Relation to Writer's sentence_arena

Concept borrowed (candidate sets + decision lineage), implementation
independent: no Writer imports, no shared schema. Convergence, if ever,
happens through documented contract alignment, not code coupling.
Production admission (asset → VideoProject) remains a separate explicit
step; the arena never writes renderer inputs by itself.
