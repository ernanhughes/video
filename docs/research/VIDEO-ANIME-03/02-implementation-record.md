# 02 — Implementation Record

## Pipeline (all local, all scripted)

```text
walking_sands.webm (Wikimedia, CC BY 3.0)
  │ tools/anime03/extract_pose.py (MediaPipe VIDEO, 24 fps, t=2..10 s)
  ▼
pose_track.json — walk-sands-v1 (193 frames, 33 joints, world+image+visibility)
  │ tools/anime03/retarget.py (rig_math, window [0,72), rest=aria_rest.json)
  ▼
anim_aria_72f.json — aria_anim/0.1 (72 frames: root + 10 bone quats) + metrics
  │ tools/anime02/puppet.py --anim-json (new path; procedural walk untouched)
  │ tools/anime02/run_shot.py --anim-json → Blender headless → FFmpeg
  ▼
4 shots (x-a camA, x-b side push-in, x-w winter, x-s dusk street) + reports
```

## Files

- `tools/anime03/extract_pose.py` — extraction + annotated evidence frames.
- `tools/anime03/rig_math.py` — pure-stdlib vec/quat/EMA (unit-tested, no bpy/numpy).
- `tools/anime03/retarget.py` — track → anim + metrics JSON.
- `tools/anime03/manifests/shot_xsands-{a,b,w,s}.json` — generated + validated via `cinematic`.
- `tools/anime03/aria_rest.json` — pinned rest pose (dumped by puppet, copied once).
- `src/video_runtime/cinematic.py` — added `PoseTrack`, `AriaAnim`, `load_track`, `load_anim`.
- `tools/anime02/puppet.py` — added `apply_animation_asset` + `--anim-json` + rest dump (ANIME-02 path untouched).
- `tools/anime02/run_shot.py` — added `--anim-json` passthrough + sha in report.

## Debug history (kept)

1. **PoseBone iteration bug** — `for name in pose.bones` yields bones, not names; fixed by iterating objects.
2. **Phantom head pitch (~30°)** — nose-based head model mapped facial depth to pitch. Evidence: head tilt 29–38° while spine stayed 2–8°. Rejected; head inherits spine. Re-render verified upright.
3. **`fps` nesting** — track stores fps under `source`; `load_track` lifts it (validator caught, test added).
