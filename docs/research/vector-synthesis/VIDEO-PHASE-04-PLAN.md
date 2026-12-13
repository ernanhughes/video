# VIDEO-PHASE-04 — Cinematic Quality, Specialist Intelligence and Production Studio

Status: **PLANNED — execution not started except VP-02R.**

Programme owner: principal engineering / programme-management agent.

## 1. Mission

Move Video from technically functioning narrative animation to visibly and
audibly more convincing film production, while making each subsequent film
easier to create.

The phase has one overarching production objective: a complete, polished
3–5-minute animated short film adapted from an existing Writer book. The film
must be worth watching as a story, not merely a capability demonstration.

Preserve the existing strategy: persistent structured information, specialist
components, deterministic execution where appropriate, model decisions grounded
in actual capabilities, reusable actors/environments/voices/motion, evidence-
grounded correction and retained production history.

## 2. Baseline

- Executable baseline: `main@1e66adf`, 516 production tests passing.
- Phase 04 programme documents add 8 contract tests; combined suite after the
  documentation merge: 524 passed.
- Accepted productions: Awakening, The Corridor, VM-01 revised Corridor and
  VP-02 *One Good Day*.
- Detailed baseline: `VIDEO-PHASE-04-BASELINE.md`.
- Capability inventory: `VIDEO-PHASE-04-CAPABILITY-INVENTORY.json`.
- VP-02 acceptance: `VP-02-ACCEPTANCE.md`; status
  **ACCEPTED_WITH_QUALIFICATIONS**, artistic quality **NOT_QUALIFIED**.

## 3. Workstreams

Each workstream has its own branch, acceptance report and gate. A workstream may
produce a documented negative result; not every experiment must succeed.

| ID | Objective | Branch | Gate |
|---|---|---|---|
| VP-02R | Close and integrate third production | `vp-02-third-production` → `main` | **CLOSED** — accepted with qualifications at `619e253` |
| VM-02 | Compare rigid, deformable 2D and mesh-assisted actors | `vm-02-advanced-actors` | Matched clips; at least one meaningful improvement or documented negative; contracts preserved |
| VA-01 | Persistent voices, emotional delivery and alignment | `va-01-speech-intelligence` | Actual speech comparison; timing/alignment evaluated separately; human listening or NOT_EVALUATED |
| VH-10A | Usable local Video Studio workbench | `vh-10a-video-studio` | Existing productions inspectable and playable; explicit execution only; no implicit inference |
| VART-01 | Reusable art-directed environments and props | `vart-01-art-direction` | Two distinct environments from reusable components; actual hybrid sequences; style guide |
| VR-01 | Dependency-aware incremental rendering | `vr-01-incremental-rebuild` | Four bounded correction experiments; safe reuse and invalidation proven |
| VI-01B | Independent intelligence qualification | gated evaluation branch | Independence gate closed before any held-out run |
| VI-02 | Visual diagnosis of actual frames | proposal only | Do not start automatically |
| VP-03 | Polished 3–5-minute short film | `vp-03-polished-short` | 30-second pilot reviewed before full production |

### Identifier reconciliation

Writer's extraction programme uses the `VE-01…VE-08` namespace. Video must not
reuse `VE-01` for environments. This plan uses **VART-01**. Before any new
document namespace is created, confirm the identifier against the Writer
roadmap. `VH-10` is owned by Video; `VA-01`, `VM-02`, `VR-01` and `VI-02` are
Video-local identifiers.

## 4. Execution waves

### Wave 0 — Closure and baseline (complete)

- VP-02R acceptance: 22/22 checks.
- Merge VP-02 to `main`.
- Canonical suite: 516 passed.
- Baseline, inventory, ledger, benchmark and resource policy recorded.

### Wave 1 — Inventories and design (next)

Run in parallel, read-only or bounded:

1. **VM-02 inventory and benchmark**: inspect existing rigs, reproduce the
   accepted actor baseline, freeze one actor and eight actions, prepare the
   rigid/deformable/mesh comparison.
2. **VA-01 inventory**: enumerate executable local speech systems, preserve
   exact baseline utterances, define voice profiles and timing contracts.
3. **VH-10A architecture**: inspect existing CLI/API/report surfaces and design
   the smallest workbench over them. No replacement engine.
4. **VART-01 inventory and style brief**: recover reusable environment
   components and propose one coherent style; build no large library yet.
5. **VR-01 measurement baseline**: measure full rebuild of existing productions
   and define the dependency contract.
6. **VI-01B gate review**: list missing independence controls. Do not run
   held-out comparison.

Wave 1 outputs are inventories, prototypes and design decisions, not full
migrations.

### Wave 2 — Qualified prototypes

- VM-02: three matched 5–10-second clips; select a pathway.
- VA-01: one 20–30-second dialogue exchange with alternative voices and
  improved alignment.
- VH-10A: executable workbench over VP-02 and VM-01 with explicit dispatch.
- VART-01: two environments and one hybrid actor sequence.
- VR-01: four correction experiments with measured savings.
- VI-01B: execute only if independence gate is genuinely satisfied; otherwise
  retain the blocker.

### Wave 3 — VP-03 pilot

- Select and freeze the source passage.
- Produce a 30-second quality pilot with the strongest qualified visual and
  speech pathways.
- Review the pilot. Do not start full production automatically.

### Wave 4 — VP-03 full production

- Produce the 3–5-minute film.
- Diagnose and correct a bounded number of defects.
- Retain initial, pilot and corrected candidates.
- Run protected-information, regression and clean-rebuild checks.
- Human assessment or explicit NOT_EVALUATED.

## 5. Specialist contracts that must be shared

VM-02 and VA-01 must agree on one timing and facial-performance contract before
either is integrated. Define:

- utterance start/end;
- word and phoneme timing where actually available;
- viseme or mouth-shape channel;
- eye/eyebrow/gaze channels;
- confidence and provenance;
- fallback to amplitude-driven mouth motion.

Do not create two incompatible speech-to-face representations.

## 6. Experiment policy

- Use retained assets, installed tools and existing models first.
- No new checkpoint downloads without explicit approval.
- No paid inference without explicit authorisation.
- No Ollama.
- No Jeveration complete-frame retry under unchanged conditions.
- Worker runs only on explicit dispatch; do not restart it because a page or
  test opens.
- Record the actual model identity, route, decoding settings where exposed, cost
  and wall time.
- Preserve exclusive GPU leasing; do not co-load models that exceed 12 GB VRAM.
- Attractive standalone images are not qualified production assets.

Full policy: `VIDEO-PHASE-04-RESOURCE-POLICY.md`.

## 7. Quality evaluation

Separate narrative fidelity, character appearance, identity, motion, facial
performance, voice, dialogue clarity, direction, environment, spatial
continuity, interaction, compositing, temporal stability, audience
understanding, artistic preference and economics.

Do not collapse them into a global score. Use matched comparisons and retain
before/after media. Do not infer perceived improvement from pixels or tests.

Human review protocol: `VIDEO-PHASE-04-QUALITY-BENCHMARK.md`.

## 8. Integration discipline

For every workstream:

1. Start from current `main`.
2. Use an isolated branch or worktree.
3. Preserve unrelated work and retained artifacts.
4. Implement the smallest scoped change.
5. Run focused tests.
6. Run the canonical suite.
7. Retain failed candidates.
8. Record limitations and unresolved conflicts.
9. Do not auto-merge an experimental implementation.
10. Update the integration ledger.

The programme manager owns contract reconciliation and the integration ledger,
not the specialist implementation details.

## 9. Deliverables

Programme:

- `VIDEO-PHASE-04-PLAN.md`
- `VIDEO-PHASE-04-BASELINE.md`
- `VIDEO-PHASE-04-CAPABILITY-INVENTORY.json`
- `VIDEO-PHASE-04-INTEGRATION-LEDGER.md`
- `VIDEO-PHASE-04-QUALITY-BENCHMARK.md`
- `VIDEO-PHASE-04-RESOURCE-POLICY.md`

Workstreams: the acceptance reports named in their briefs, retained media,
measurements, rejected candidates and reproducibility evidence.

Production: `VP-03-PRODUCTION-PROPOSAL.md`, then the VP-03 pilot, film and
acceptance report.

## 10. Stop conditions

Do not:

- commence feature-length production;
- build another general-purpose animation framework;
- begin model training;
- start unrestricted autonomous correction;
- create new repositories for capabilities that belong inside Video;
- claim cinematic quality without actual evidence;
- execute VI-01B held-out comparison without independence controls;
- start VP-03 full production before the 30-second pilot is reviewed.

The phase succeeds when the films are visibly and audibly more convincing **and**
subsequent productions are easier to create, measured rather than asserted.
