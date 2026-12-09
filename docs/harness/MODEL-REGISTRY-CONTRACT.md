# VIDEO-HARNESS — Model registry contract (VH-01, hardened in VH-02)

Implementation: `src/video_harness/{capabilities,registry,discovery}.py`,
CLI: `video models …`, `video capabilities list`. Tests:
`tests/test_model_registry.py`, `tests/test_registry_hardening.py`.

## Registry entry

File: `config/models.json`, schema `"0.2"` (0.1 registries load and migrate
in memory; unknown schemas are refused). Stable serialization: entries
sorted by id, indent 2, trailing newline. Fields:

| Field | Meaning |
|---|---|
| `id` / `name` / `family` | Stable identifier, display name, model family |
| `adapter` | Adapter identifier, or `null` = declared capabilities only. A non-null adapter here is a claim an executable adapter exists — enforced below; must be a valid module name (`video_models.<adapter>`) |
| `adapter_version` | Adapter version the qualification (if any) was bound to |
| `checkpoint` | `{repo, revision, files[]}` plus `digests{}` + `verified_at`, recorded by explicit `models verify` (cached, never hashed during routine listing) |
| `dependency_versions` | e.g. `{torch: …}` — recorded where known, part of the identity |
| `capability_notes` | Scope constraints per capability (keys ⊆ declared capabilities), e.g. indoor-scene scope on dense vision |
| `capability_qualification` | Per-capability `{status, identity_fingerprint, evidence_refs}` — the honest layer beneath the global status |
| `checkpoint` | `{repo, revision, files[]}` — checkpoint identity; any field may be `null`/empty (= unknown) |
| `installation` | Local path, or `null` (= unknown) |
| `execution` | `{mode, device, exclusive_gpu, python}` — all nullable |
| `capabilities` | Non-empty list from the vocabulary (§ Capability vocabulary) |
| `inputs` / `outputs` | Declared I/O (free-form strings) |
| `supported_dimensions` | e.g. `[[512, 512]]`, or `null` (= unknown) |
| `resources` | `{vram_gb, ram_gb, measured, notes}` — numbers only when measured; otherwise `null` + `measured: false` + a note. Fabricated estimates are a contract violation |
| `license` | `{name, url, notes}` — nullable; verify before redistribution |
| `availability` | `unknown \| missing \| installed \| available` |
| `qualification` | `unqualified \| owner_demonstrated \| adapter_integrated \| independently_qualified \| production_approved` |
| `evidence_refs` | Filesystem facts, command outputs, report paths |
| `notes` | Free text |

## Status semantics (read carefully — availability ≠ qualification)

- `installed`: the bits exist at `installation`. Says nothing about readiness.
- `available`: a filesystem readiness check passed on this machine.
- `owner_demonstrated`: a human ran it successfully outside the harness
  (does NOT substitute for harness qualification).
- `adapter_integrated` and above **require a non-null `adapter`**.
  Registration must never imply an executable adapter exists.
- Any qualification above `unqualified` **requires ≥ 1 evidence ref**.
- Unknown information is explicit `null`/`unknown`, never guessed.

## Identity binding (VH-02 hardening)

Qualification refers to an identity snapshot (checkpoint repo/revision/
digests, adapter + version, execution env, dependency versions). Refreshes
that move identity under a qualification mark the entry stale with reasons
instead of inheriting the verdict; `qualified_identity` + fingerprint make
this checkable. `upsert` never downgrades qualification and now also
preserves adapter/version/dependencies/digests across discovery refreshes.

## Capability vocabulary

24 dotted strings across `image.*` (7), `vision.*` (5), `video.*` (4),
`audio.*` (4), `reasoning.*` (4). Full list with descriptions:
`video capabilities list`. Unknown strings are rejected at the registry
boundary with the known vocabulary in the error.

## CLI contract

- `video models list [--registry PATH] [--json]` — table or JSON.
- `video models discover [--jeveration-root …] [--hub-root …] [--json] [--apply]`
  — read-only scan of explicit roots; persists only with `--apply`. `--apply`
  adds missing ids and refreshes availability/installation/checkpoint/evidence
  of existing ids but **never downgrades qualification**.
- `video models inspect ID [--registry] [--json]`.
- `video models check ID [--registry] [--hub-root] [--json]` — readiness **by
  dimension** (installation / checkpoint / adapter / inference / authorization
  / qualification / production). Exit 0 only when inference-ready; anything
  less exits 2 with blocking dimensions named. Authorization state is
  reported, never used to pass. A model with `adapter=none` is never
  inference-ready.
- `video models verify ID [--hub-root] [--digest-cache] [--refresh] [--json]` —
  explicit checkpoint-identity operation: hashes declared files (chunked),
  caches by (size, mtime) with `--refresh` override, persists digests +
  `verified_at`, marks stale identities. Never hashes during routine listing.
- `video models qualify ID --status S --evidence REF... [--capability C...] [--note ...]` —
  binds the current identity snapshot at record time; evidence required above
  unqualified (path-like refs must exist); per-capability or whole-model.
- `video models benchmark ID [--case C|--all] [--seed N] [--authorize] ...` —
  runs the visual benchmark corpus through a registered model; outputs to
  `benchmarks/visual/v0.1/outputs/<model>/`, receipts to runs/.
- `video capabilities list [--json]`.

No command performs downloads, paid inference, or model loading. Discovery
never scans beyond its explicit roots.

## Relation to generation contracts

Execution reuses `video_runtime.providers`: when adapters arrive (VH-02),
they submit `GenerationRequest` and return `GenerationResult` through the
existing `GuardedProvider` gate (`VIDEO_ALLOW_GENERATIVE=1`
required). No change to `providers.py` was needed for VH-01; if an adapter
needs request/result fields that do not exist, the extension must be
documented and backward-compatible.
