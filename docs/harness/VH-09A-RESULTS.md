# VH-09A — Results and acceptance verdicts

Recorded 2026-12-10. VH-08R accepted baseline: `8817316`.
VH-09 compiler freeze: `26df7ea`. VH-09A revised compiler freeze:
`dab282440c29b261fe41eea396e72f799beb217f`. Compiler version
`vh09a-0.2`. Canonical environment: `venv/` (Python 3.13.15). Full suite:
**349 passed, 0 failed, 0 skipped** in 80.3 s.

## 1. What changed since VH-09

- Versioned `NarrativeExport` v0.2 (v0.1 still accepted): typed action
  directives and scene props.
- Cinematic timing policies: compact, natural, dramatic, fixed target;
  multiple dialogue turns per shot; no dialogue clipping.
- Object ownership via the canonical `cinematic.WorldState`
  (`pickup`/`release`/`check_teleport`), with per-action state records.
- Visible 2D staging via existing Video IR animations: character
  translation, small reach offsets, prop attachment/hand-over.
- Explicit capability diagnostics for approximated/unsupported actions.
- A validated director-proposal seam (no model executed).
- Candidate resume identity now binds adapter version + checkpoint identity
  + conditioning + request fingerprint + artifact digest.

## 2. Separate verdicts

| Area | Verdict | Basis |
|---|---|---|
| Reusable storyboard compilation | **PASS** | v1: 7 panels, captions, measured voice; deterministic |
| Physical action compilation | **PARTIAL** | visible 2D walk/reach/attachment; no articulated 3D rig |
| Object-state continuity | **PASS symbolic; visible 2D PASS; geometry NOT_EVALUATED** | WorldState transitions + visible prop tracking |
| Visible character animation | **PARTIAL** | sprite translation/reach; no articulated gait/facial performance |
| Cinematic timing | **PASS deterministic; director timing NOT_EVALUATED** | four policies; Awakening C reaches 30.0 s without clipping |
| Independent generalisation | **PARTIAL** | compiler frozen before narratives, but same agent authored them |
| Model-assisted direction | **NOT_EVALUATED** | no reasoning model registered; no inference run |
| Reproducibility | **PASS** | byte-identical recompiles; retained productions replay |

These are deliberately separate. A valid MP4 is not evidence of physical
performance, and deterministic shot grouping is not evidence of direction.

## 3. Production evidence

| Production | Planned | Rendered | Media | SHA256 |
|---|---|---|---|---|
| Unseen Ledger v1 (storyboard) | 19.707 s | 19.700 s | 1280×720@30 + audio | `1eec6a3d…` |
| Unseen Ledger v2 (staged) | 21.107 s | 21.100 s | 1280×720@30 + audio | `295bee04…` |
| Held-out Ferry (staged) | 20.836 s | 20.867 s | 1280×720@30 + audio | `67877d59…` |
| Awakening C (30 s target) | 30.000 s | 30.000 s | 1280×720@30 + audio | `70a27700…` |

Visible-action evidence (`vh09a-evidence/`):

- v2 prop centroid moves 901→863→803→749 px (release) →807→863 px
  (pickup); prop detected in every shot.
- v2 character centroids move (Mira 602→746 mid-shot, Soren 945→890);
  held-out Lena 567→706.
- Held-out ticket: 709→941 px on transfer, 941→837 px on release.
- Audit: v1 has 0 character/prop layers and 0 x-animations; v2 has 14
  character layers, 7 prop layers, 5 x-animations. v1 is an animated
  storyboard; v2/held-out are programmed 2D staging.

The visible hand-over is a 2D sprite attachment, not rigged contact.
Geometry, IK, collision and natural performance remain NOT_EVALUATED.

## 4. Timing evidence

Awakening, same compiler, benchmark untouched:

| Case | Policy | Shots | Duration | Diagnostics |
|---|---|---|---|---|
| A baseline | natural, 1 turn/shot | 8 | 25.343 s | none |
| B multi-turn | natural, 3 turns/shot | 6 | 24.243 s | none |
| C fixed target | fixed, 3 turns/shot | 6 | 30.000 s | target met via non-speech hold |

All four dialogue lines are preserved in all cases. An impossible target
raises with the measured minimum; it never clips speech.

## 5. Generalisation integrity

Both held-out narratives were authored **after** their respective compiler
freezes (`26df7ea`, then `dab2824`), and `git diff dab2824 -- compiler.py
compile.py` is empty. However, the same implementing agent authored the
narratives with full knowledge of the compiler and capabilities. This is
**process-held-out**, not an independently withheld evaluation.

## 6. Reliability preservation (VH-08R)

- Canonical venv, zero skips, 349 green.
- Candidate resume now requires full execution identity, not merely a
  digest; tests cover model, fingerprint, seed/conditioning, adapter
  version and checkpoint digest mismatches.
- Publication integrity, lease recovery, Arena concurrency and
  reproducibility guarantees from VH-08R are unchanged and remain tested.
- VH-09A compiled productions retain project + manifest + assets; films are
  reproduced deterministically from retained assets.

## 7. Writer extraction reconciliation

Only VE-00 audit documents exist in this repository (`docs/extract/`).
No VE-01…VE-08 implementation closure reports were found. Known overlap
risk before VH-10:

- Writer `BeatToShotCompiler`/`SceneShotPlanningService` vs the new
  deterministic shot planner;
- Writer world-state builders vs canonical Video `WorldState/WorldBlock`
  (Video must remain the single world representation);
- Writer speech/timeline services vs this compiler's measured SAPI path.

Recommendation: reconcile VE-01/VE-03/VE-04 ownership before VH-10
implementation. No Writer runtime code was imported here.

## 8. Limits / non-claims

- No 3D character rig, second rigged character, IK/contact, facial rig,
  cloth/object physics or wind.
- No lip-sync; captions and voice are separate.
- No camera rig beyond generic panel zoom; typed camera choices are not
  executed.
- No model-assisted direction; no human artistic assessment was invented.
- No generative inference or paid calls.
- VH-10 has **not** been started.

## 9. Deliverables

- `docs/harness/VH-09A-COMPILER-QUALIFICATION.md`
- `docs/harness/VH-09A-ACTION-COVERAGE.md`
- `docs/harness/VH-09A-TIMING-POLICY.md`
- `docs/harness/VH-09A-DIRECTOR-EXPERIMENT.md`
- `docs/harness/VH-09A-RESULTS.md` (this file)
- `docs/harness/vh09a-evidence/` (machine-readable coverage, audits,
  manifests, probes, prop/character tracks, generalization and director
  records)
- `productions/unseen-ledger-v1/compiled-v2/` and
  `productions/heldout-vh09a/compiled/` (retained compiled productions)
- `tools/vh09a/track_prop.py`, `tools/vh09a/audit_project.py`

## 10. Acceptance recommendation

VH-09A is **conditionally accepted as a capability-qualified compiler**:
storyboard compilation, deterministic timing and symbolic object continuity
are demonstrated; visible action is limited to 2D staging; physical 3D
performance and model-assisted direction are explicitly not evaluated.
VH-10 should begin only after the reviewer accepts these separate verdicts
and the VE ownership reconciliation plan.
