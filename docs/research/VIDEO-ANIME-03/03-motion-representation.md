# 03 — Motion Representation Specification

Two assets, two jobs. The track knows nothing about Aria; the anim knows nothing about video.

## `pose_track/0.1` (model-independent measurement)

```json
{"id": "walk-sands-v1", "schema": "pose_track/0.1",
 "source": {"video": "...", "video_sha256": "...", "url": "...",
            "license": "CC BY 3.0", "artist": "sgu18ify",
            "t_start": 2.0, "t_end": 10.0, "fps": 24, "n_frames": 193, "n_present": 193},
 "model": {"name": "mediapipe-pose-landmarker-full", "bundle_sha256": "4eaa5eb7...",
           "framework": "mediapipe-1.2.3", "mode": "VIDEO"},
 "joints": ["nose", ..., "right_foot_index"],
 "frames": [{"t": 2.0, "present": true,
             "joints": {"nose": [x, y, z, vis], ...},
             "image": {"nose": [x, y, vis], ...}}, ...]}
```

- `joints`: MediaPipe world landmarks (meters, hips-relative, +y DOWN verified empirically), each with visibility.
- `image`: normalized image coords per joint (root-motion source) + visibility.
- Code: `PoseTrack`/`PoseTrackFrame` in `cinematic.py`; present frames must carry exactly the declared joint set; `load_track` raises `CinematicError` otherwise.

## `aria_anim/0.1` (character-specific performance)

```json
{"id": "walk-sands-v1-aria-72f", "schema": "aria_anim/0.1",
 "track": {"file": "pose_track.json", "window": [0, 72]}, "fps": 24,
 "frames": [{"root": [x, 0, 0],
             "bones": {"thigh.L": [w, x, y, z], ... 10 bones}}, ...]}
```

- Quaternions are Blender-order `[w,x,y,z]`, unit-norm enforced by validator.
- Provenance chains back to the track window and the subject license.
- Code: `AriaAnim`/`AriaAnimFrame` + `load_anim`.

## Independence demonstrated (E02)

- Extractor never imports character data; retarget takes `--track/--rest/--window` for any track.
- Two windows of one track produced two different anims (hashes differ).
- `puppet.py --anim-json` plays any `aria_anim/0.1`, including (trivially) hand-authored ones.
