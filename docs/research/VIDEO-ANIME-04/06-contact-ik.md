# 06 — Contact Correction Investigation (E03)

## Method (Blender's solver, not ours)

`tools/anime04/ik_correct.py`: pose FK walk → IK constraints on both shins (chain 2, pole targets in front of knees, pole_angle 0) → per-frame foot targets (plant during stance, FK track during swing — no influence keyframing needed) → `nla.bake(visual_keying, clear_constraints)` → export corrected `aria_anim` (source asset untouched).

Stance detection (`stance.py`, pure Python FK from pinned rest matrices incl. true twist): lowest height quartile + gap-merge + min-length. Plants: L [0,9],[52,60], R [0,5],[13,24].

## FK correctness detour (recorded)

The first FK build used minimal-rotation rest orientations (twist-free) and misplaced the root, yielding ankles at z=−0.85 in neutral. Fixed by dumping true `matrix_local` rest orientations from Blender and correcting root composition; neutral FK now matches rest to 4e-7. Lesson retained: direction vectors aim bones fine (retarget), but only true rest matrices compose positions.

## Results

| Foot | Pre slide | Post slide | Knee ROM pre | Knee ROM post |
| ---- | --------- | ---------- | ------------ | ------------- |
| L | 0.355 m | **0.007 m** | 2.9–30.0° | 0.3–30.0° |
| R | 0.177 m | **0.018 m** | 3.6–37.9° | 0.4–37.8° |

No hyperextension (min ≥ 0.3°), max flexion unchanged, side-by-side renders stable (no pops, no knee inversion at pole_angle 0).

## Verdict

Bounded success: the mechanism works on this walk with one pole setting and zero tuning iterations beyond the default. NOT a general foot-lock solution (running, stairs, multi-contact untested; pole tuning manual; stance detector crude). FK remains the accepted baseline; the IK asset is derived and versioned separately (`walk-sands-ik.json`). Failure to generalize must remain an explicit production limitation.
