# VIDEO-PHASE-04 — Integration ledger

Updated 2026-12-13. Production baseline: `main@1e66adf`, 516 tests passing.
The Phase 04 programme branch adds 8 document-contract tests for a combined
suite of 524; these do not change production capability.

## 1. Status

| ID | Workstream | Status | Branch / worktree | Gate | Owner role |
|---|---|---|---|---|---|
| VP-02R | Third production closure | **CLOSED** — accepted with qualifications | `vp-02-third-production` merged at `619e253` | 22/22 checks; 516 tests | Programme manager |
| P04-PLAN | Phase 04 programme documents | **CLOSED** — merged at `d08fcba` | `phase-04-programme` → `main` | Documents and 8 contract tests; 524 passed | Programme manager |
| VM-02 | Advanced actor representation | **NOT STARTED** — ready to dispatch | `vm-02-advanced-actors` (planned) | Matched actor comparison | Actor specialist |
| VA-01 | Voice and speech intelligence | **NOT STARTED** — inventory ready to dispatch | `va-01-speech-intelligence` (planned) | Speech benchmark and alignment | Audio specialist |
| VH-10A | Video Studio workbench | **NOT STARTED** — architecture ready to dispatch | `vh-10a-video-studio` (planned) | Usable local workbench | Application engineer |
| VART-01 | Art-directed environment kit | **NOT STARTED** — inventory/style brief ready | `vart-01-art-direction` (planned) | Two environments and hybrid sequences | Production specialist |
| VR-01 | Incremental rendering | **NOT STARTED** — baseline measurement ready | `vr-01-incremental-rebuild` (planned) | Four correction experiments | Production specialist |
| VI-01B | Independent intelligence qualification | **BLOCKED** | Gated evaluation branch only | Independence gate closed | Independent reviewer |
| VI-02 | Visual diagnosis proposal | **NOT STARTED** — proposal only | None | Proposal accepted before execution | Independent reviewer |
| VP-03 | Polished 3–5-minute film | **NOT STARTED** — proposal only | `vp-03-polished-short` (planned) | 30 s pilot reviewed before full production | Production specialist |

## 2. Dependencies

```text
VP-02R (closed)
  └─ Phase 04 baseline and policy
       ├─ VM-02 actor representation ─┐
       ├─ VA-01 speech intelligence ──┼─ shared timing/face contract
       ├─ VART-01 environments ───────┤
       ├─ VR-01 incremental rendering ┤
       ├─ VH-10A workbench ───────────┤
       └─ VI-01B/VI-02 evaluation ────┘
                                      └─ VP-03 pilot → review → full film
```

VM-02 and VA-01 must agree on the facial-performance and speech-timing contract
before either integrates. VART-01 must expose stable placement/interaction
anchors before VP-03 builds environments. VR-01 must not change the
reproducibility contract without programme approval.

## 3. Shared-contract issues to reconcile

| Issue | Current state | Required decision |
|---|---|---|
| Speech-to-face timing | VP-02 uses utterance duration plus amplitude mouth; no phoneme timing | One contract for utterance/word/phoneme timing and viseme/mouth channels |
| Facial channel ownership | VM-01 actor channels exist; VA-01 would add timing | VM-02 and VA-01 co-own the mapping; no duplicate representation |
| View substitution | Six discrete 2D views | Do not describe as continuous 3D rotation |
| Interaction | Stylised insert plus world state | Full-body hand IK remains unsupported until a representation supports it |
| Incremental rendering | Manual shot reuse | VR-01 owns dependency/invalidation contract; preserve byte/content distinction |
| Workbench execution | CLI and HTML reports | VH-10A calls existing services; no second renderer or implicit inference |
| Environment identifiers | Writer owns `VE-01…VE-08` | Use `VART-01`; do not create a conflicting `VE-01` |
| Evaluation independence | VI-01A closed with limitation | No held-out execution without custodian, isolation, separate scoring and reviewer |

## 4. Integration rules

1. Branch from current `main`; record the exact base commit.
2. Do not merge a workstream until its focused tests, canonical suite and
   acceptance report pass.
3. Preserve unrelated work and permanent baselines.
4. Retain failed candidates and negative results.
5. Reconcile shared contracts before integration, not after.
6. Do not expose an unsupported operation as executable.
7. Do not silently substitute a paid model or new download.
8. Do not claim artistic improvement from technical evidence.
9. Update this ledger when a workstream changes status.
10. An experimental implementation is not a production baseline until accepted.

## 5. Current blockers

- **VI-01B**: no independent label custodian, access isolation, separate
  execution/scoring owner or reviewer sign-off.
- **VP-03**: no frozen source passage and no reviewed 30-second pilot.
- **VM-02/VA-01**: no shared speech-to-face contract yet.
- **VH-10A**: no existing workbench; architecture must be designed over the
  current surfaces.
- **VR-01**: no dependency graph or invalidation implementation yet.
- **VART-01**: no agreed Phase 04 style guide or reusable asset inventory yet.
- **Human review**: no independent observer has assessed any film.

## 6. Next dispatch

Recommended order:

1. VM-02 inventory and frozen benchmark.
2. VA-01 inventory and speech baseline.
3. VH-10A architecture and read-only production library.
4. VR-01 full-rebuild measurement and dependency contract.
5. VART-01 inventory and style brief.
6. VI-01B independence review — do not execute held-out comparison.
7. VP-03 source selection and 30-second pilot planning, in parallel with
   specialist inventories, but no full production.

Each dispatch must be explicit. This ledger does not start a workstream by
itself.
