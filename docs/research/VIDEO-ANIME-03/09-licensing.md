# 09 — Licensing Assessment

| Input | License | Commercial-use posture | Handling |
| ----- | ------- | ---------------------- | -------- |
| `walking_sands.webm` (Wikimedia Commons, uploader via YouTube user sgu18ify) | **CC BY 3.0** (verified via Commons API `LicenseShortName`) | Allowed with attribution | Attributed in track provenance + here; raw video gitignored, never redistributed |
| MediaPipe framework (`mediapipe==1.2.3`, pip) | Apache-2.0 | Allowed | Standard dependency |
| `pose_landmarker_full.task` (Google storage bucket) | Apache-2.0 per BlazePose GHUM model card + Google staff statements (see ANIME-01 dossier caveat: model-card level, not legal advice) | Allowed on current evidence | Downloaded at build time, hashed (`4eaa5eb7…`), never vendored in repo |
| OpenCV / NumPy (pip) | Apache-2.0 / BSD-3 | Allowed | Standard dependencies |
| Aria puppet + procedural assets (ANIME-02) | Owned outright | Unrestricted | Unchanged |
| Track/anim derivatives | Measurement artifacts of a CC BY 3.0 source | Attribution carried in provenance | License field travels with the asset (`cinematic.py` makes it mandatory) |

Deferred paths and why: RTMPose/MMPose checkpoints (commercial terms ambiguous, open upstream issues), Mixamo (login + no-redistribution + no-AI-training terms), Alicia/VRM (corporate-commercial exclusion). None used. No GPL contamination of the runtime (Blender remains an external process).
