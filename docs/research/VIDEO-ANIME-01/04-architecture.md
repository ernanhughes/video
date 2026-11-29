# 04 — Proposed Architecture (extension, not rewrite)

## Invariant

`VideoProject` stays the **single canonical project IR**. No second canonical representation. No renderer syntax in the IR. Remotion (composition/preview) + FFmpeg (media/finalize) keep their R1c responsibilities.

Cinematic production is a **sidecar layer** whose artifacts are independently versioned and validated, then *referenced* from `VideoProject`.

```text
intent / screenplay
   │
   ▼
AI Director (planner + caster + shot planner + continuity checker)
   │  emits VideoPlan + CinematicPlan (sidecars)
   ▼
┌──────────────┐     ┌────────────────────────────┐
│ VideoProject │◄────│ CinematicPackage (sidecars)│
│ (canonical)  │ ref │ characters / motions /     │
│ scenes,      │     │ envs / shots / casting     │
│ layers,      │     └────────────────────────────┘
│ timing,      │                │ validated independently
│ narration    │                ▼
└──────────────┘     ┌────────────────────────────┐
   │                 │ Asset Library (versioned,   │
   │                 │ searchable, licensed)      │
   ▼                 └────────────────────────────┘
 validate (deterministic: structure + continuity)
   │
   ├─► 2D puppet render (dialogue) ──────┐
   ├─► 3D skeletal render (Blender;     │  each produces plain
   │      Unreal optional later) ───────┤  image/video clips
   ├─► Generative media (atmosphere /   │
   │      VFX / motion reference) ──────┘
   ▼
 Remotion composition + FFmpeg finalize
   ▼
 rendered video → frame extraction → VLM inspection
   │  bounded RevisionPatch (scene/shot-scoped) + CinematicPatch
   └──► re-render (locality: only affected shot re-renders)
```

## Why sidecars, not IR growth

- The IR describes *editable composition* (scenes, layers, timing). Skeletons, blendshapes, IK, camera optics, and motion curves are a different edit domain with different validators. Merging them now would bloat every planner prompt and break the small-generation-surface principle (R2a).
- References are cheap and reversible: a `Layer` with `kind: video` + `source: renders/shots/s03e02_take03.mp4` plus `metadata.cinematic_shot_id` already works today with zero IR change. New `LayerKind`s (`character`, `shot`) are deferred until ANIME-02 proves the string-reference path insufficient.
- Deterministic continuity checks (prop ownership, costume-per-scene, enter/exit tracking) run on sidecars + IR *before* any render — the same philosophy as current validation, extended to narrative state.

## Four production methods (AI chooses per shot)

| Method | When | Produces |
| ------ | ---- | -------- |
| 2D puppet | Dialogue, static staging, lip-sync close-ups | PNG sequences / video clips from layered rig |
| 3D skeletal | Action, camera moves, interaction, parallax | Blender EEVEE/Cycles clips + depth/pose passes |
| Generative | Weather, magic, dreams, crowd texture, hard VFX | Image/video assets treated as replaceable clips |
| Hybrid finish | Structured render looks flat | Video-to-video (pose/depth-guided) refinement of a 3D base; original base retained for re-edit |

The Director's shot plan records *why* a method was chosen (control need vs beauty need vs cost), so later analysis can learn the policy — the same way `youtube-videos` records stage provenance.

## Visual evaluation loop (bounded)

1. Render shot(s) headless → extract frames (FFmpeg, 1–2 fps + key poses).
2. VLM inspector returns a **typed defect list** (`shot_id, frame_t, category, severity, suggested_fix`), never free-form renderer code.
3. Fix compiler maps defects to allowed ops: existing `RevisionPatch` ops for composition + new `CinematicPatch` ops (retime motion, swap costume/prop, adjust camera, re-render shot). Shot-scoped, like current scene scope.
4. Re-validate → re-render only affected shots → re-inspect. Cap iterations (e.g. 3) and log all attempts as preference data (R3/R5 feed).

## What we are NOT building

- No game engine fork, no custom mocap solver, no custom renderer. Reuse Blender, MediaPipe, Mixamo, FFmpeg/Remotion.
- No UE dependency in the critical path. UE is an optional future renderer adapter behind the same sidecar contracts.
- No second timeline system. Blender/Sequencer timelines are execution detail; the canonical timeline stays in `VideoProject`.
