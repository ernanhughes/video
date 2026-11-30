# 16 — Limitations and Unresolved Problems

1. **Sample size**: one scene family, one character, one motion source. All
   "always/never" claims are bounded to this rig until ANIME-07 diversifies it.
2. **A-arm scope**: AnimateDiff SD1.5 only; Wan direct remains throughput-BLOCKED
   (not capability-tested). A stronger video model could change A's verdict —
   recorded as an open question, not a hedge: on THIS box, A as tested fails.
3. **C2 masking needs Blender mattes** (render pass per shot, ~35 s). Cheap,
   but a second render path to maintain.
4. **No dialogue, no sitting, no multi-character** — unchanged from ANIME-04.
5. **VLM judge unfit** (see `12-agreement.md`); human preference entirely pending.
6. **R7 required new code** (flat_color override) — trivial, but revisions that
   need code are not "manifest-only". The harness should count implementation
   edits separately from parameter edits (done here in prose; formalize in ANIME-06).
7. **C revision cost**: full VACE re-runs (~15–40 min) make C revisions
   expensive — the reason C's control score caps at 2.
8. **Identity proxy confounded by palette** — replaced by judgment + VLM for
   this stage; a proper perceptual identity metric is ANIME-06 scope.
9. **aitest harness flake** persists (documented, bypassed, monitored).
10. **Kenney mirror provenance** unchanged from ANIME-04 (strengthen before any
    redistribution).
