# VH-07 — Animation contract (reused, not reinvented)

Existing capabilities, classified by inspection (WP-A):

**Exercised end-to-end in VH-07:**
- Procedural puppet (`tools/anime02/puppet.py`): rigged anime character,
  procedural walk, EEVEE render headless. 48 frames in ~10 s wall.
- Shot orchestration (`tools/anime02/run_shot.py`): manifest validation,
  GPU sampling, ffmpeg assembly, contact sheet, run report with digests.
- Pose math (`tools/anime03/rig_math.py`): pure-stdlib FK, shared by
  retargeting and (via puppet) rendering.
- World state (`cinematic.WorldState`): pickup/release/teleport checks,
  reused for the benchmark trace with explicit cut semantics.

**Inspected, deferred with reason:**
- Retargeting (`retarget.py`, `extract_pose.py`): needs source motion
  (Mixamo blocked: Adobe auth + no redistribution). No local mocap.
- IK/contact (`stance.py`, `ik_correct.py`): staged for VH-08+ interaction.
- VLM/benchmark loops (anime05-07), film assembly (anime08): parallel
  tracks, not re-implemented here.

**NOT present (honest gaps):** second rigged character (Theo is a
placeholder stick figure in L0 / unrepresented in L1), facial rig,
finger-level articulation, cloth sim. The walk shot uses the available
puppet; identity is explicitly placeholder, not claimed.
