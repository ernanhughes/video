# VH-05 — Proposal (superseded plan, kept for the record)

> Superseded: VH-05 was executed as deterministic emblem preservation
> (see `VH-05-RESULTS.md`) per the owner brief, not as programmed
> geometry. The geometry content below now belongs to VH-06; see
> `VH-06-PROPOSAL.md`. Original text preserved unchanged below.

# VH-05 — Proposal: programmed geometry (VH-06 candidate) (next)

VH-04 showed independent generation preserves coarse identity but drifts
fine detail, and no current signal measures the drift well. The next step
is control: construct scenes programmatically (Blender/SVG geometry, depth,
edges, masks) and use generative models as renderers of fixed structure
rather than inventors of it — the R1c hybrid thesis extended to identity.

## Scope (narrow, evidence-first)

1. Take ONE existing programmed-geometry path (`tools/svg01` soldier
   pipeline or a minimal Blender plane + the verified `tools/anime02`
   sidecar) and render CHAR-001's distinguishing emblem deterministically
   as geometry/texture, composited onto a generated portrait.
2. Compare emblem stability: pure generation (VH-04 baseline: drifts)
   vs geometry-composited (hypothesis: stable by construction).
3. Only if the comparison favors compositing, generalize the mechanism
   (asset placement contract for `characters/` references).

## Explicit non-goals

No new character models, no full Blender film pipeline, no VACE
integration (deferred to VH-07 with measurements), no Laboratory UI
(VH-04L proposal stands separate). One emblem, one comparison, one
retainable mechanism or a documented negative result.
