# VE-00 — Qualification (companion to extraction-inventory.json)

Machine-readable inventory: see `extraction-inventory.json` in this directory.
Human-readable verdicts: see `VE-00-QUALIFICATION.md`.

JSON schema (per component):
- `id` (stable, e.g. `writer.blender.runner`), `owner` (Writer domain/package today),
- `paths` (source files), `responsibilities` (verbs), `deps` (internal/config/model/exe),
- `reverse_deps` (callers), `evidence` (catalog lines, code lines actually read),
- `qualification` (`S0..S3` + `limitations`), `proposed_owner`, `decision`
  (retain/migrate/adapt/share/retire/concept), `target_module` (Video module or null),
- `blockers`, `regression_tests` (focused short suites; never long/model/integration by default),
- `acceptance_criteria` (equivalence test + artifact + backup where persistence is involved).
