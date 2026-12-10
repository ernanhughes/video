# VH-08R Reliability Closure Plan — STATUS

All 10 bugs fixed + tested. Baseline: commit 66d102d (VH-08), 239 passing,
4 pre-existing numpy-env failures (unrelated), 3 collection errors (numpy).

| ID | Fix | Tests | Status |
|----|-----|-------|--------|
| BUG-01 | leases.py: OS lock, ownership token, atomic acquire/hb/release, corrupt-lease error, concurrency test | test_leases.py | done |
| BUG-02 | qwen_vl.py: typed predicates, uncertain-not-pass/fail, coverage/contradictions/recommendable | test_vision_adapter.py | done |
| BUG-03 | assess.py: fail-closed verdict, required profiles, non-blank spatial-std fix | test_assess.py | done |
| BUG-04 | continuity.py: 6 divided assessments, NOT_EVALUATED baseline | test_continuity.py | done |
| BUG-05 | arena.py: technical eligibility in ranking, admit_to_production | test_arena.py | done |
| BUG-06 | execution.py: transactional publish_outputs + completion marker | test_execution.py | done |
| BUG-07 | candidates.py: resumable generation, digest-verified resume, stale-assessment invalidation | (in test_candidates_cli + arena) | done |
| BUG-08 | resident.py: serialized requests, monotonic timeout, immediate death detection | test_resident_worker.py | done |
| BUG-09 | reproducibility.py: levels + dependency fingerprinting + check | test_reproducibility.py | done |
| BUG-10 | arena.py: atomic save, revision-checked update | test_arena.py | done |

Remaining: full-suite regression run, then finalize report.
