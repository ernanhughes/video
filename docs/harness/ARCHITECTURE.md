# VIDEO-HARNESS — Architecture

Supersedes nothing: `ARCHITECTURE.md` (repo root) still governs the
production core. This document records the harness boundaries agreed in
VH-00 and implemented (in part) in VH-01.

## Standing decisions

1. **Promotion before invention.** Functioning experimental capabilities are
   qualified and integrated, not reimplemented. See `CAPABILITY-INVENTORY.md`.
2. **The canonical `VideoProject` stays renderer-neutral (schema v0.3).**
   No migration is proposed: the VH-00 audit found no incompatibility that
   requires one. A future `FilmProduction` sidecar may *reference*
   `VideoProject`, `ShotManifest` and versioned assets; it must not embed
   provider-specific implementation detail in the existing IR.
3. **No provider SDKs in `video_runtime`.** The new adapter package invokes
   isolated inference processes; the runtime keeps consuming
   provider-neutral contracts (`GenerationRequest` / `GenerationResult`,
   `GuardedProvider`).
4. **The runtime never imports experimental tools.** The dependency arrow
   points tools → runtime, never the reverse.
5. **No empty packages.** Only modules required by the current upgrade are
   created; the directory sketch below is a direction, not a checklist.

## Boundaries

| Package | Responsibility | Status after VH-01 |
|---|---|---|
| `video_runtime` | Canonical IR, planning, revision, validation, rendering, generation contracts, evaluators, cinematic sidecar, library | Existing; untouched except CLI wiring for the new groups |
| `video_harness` | Capability vocabulary, model registry, read-only discovery | **New.** `capabilities.py`, `registry.py`, `discovery.py` only |
| `video_models` | Isolated external model adapters | Implemented in VH-02 (`execution.py`, `receipts.py`, `jeveration.py` v0.1); VH-03 additions pending |
| `video_production` | Film, scene and shot production; `FilmProduction` bundle | Not started (VH-08–VH-11) |
| `video_intelligence` | Assessment, diagnosis, candidates, selection, correction, preferences | Promoted concepts only; runtime code not started (VH-12–VH-13) |
| `video_learning` | Corpus, distillation, benchmarks, consolidation | Research track only (VH-14–VH-15) |
| `video_cli` | CLI boundary (existing + `models` / `capabilities` groups) | Extended in VH-01 |

## Data-flow objective (target, not yet built)

```text
narrative → screenplay → persistent world/character knowledge
  → specialist production components → structured scene representation
  → visual synthesis → canonical VideoProject → render
  → evaluation → diagnosis → improvement
```

Jeveration is a candidate visual-synthesis component. Theta / weight-space
methods are future *experimental* improvement components, never current
production dependencies.

## Registry data flow (built in VH-01)

```text
explicit roots (jeveration install, HF hub cache, .tools, tools/anime05 refs)
  → video_harness.discovery (read-only; no inference, no downloads)
  → video models discover [--apply] → config/models.json (schema 0.1)
  → video models list|inspect|check (check = filesystem readiness only)
```

Qualification ladder and vocabulary: see `MODEL-REGISTRY-CONTRACT.md`.
