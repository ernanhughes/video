# 07 — Reproducibility Report (E06)

Three stages re-executed from recorded inputs; all bit-identical:

| Stage | Check | Result |
| ----- | ----- | ------ |
| Extraction | re-ran `extract_pose.py` same args → `pose_track.json` frames bytes | **identical** (sha `a7231f84…`, 844400 bytes both runs) |
| Retarget | re-ran `retarget.py` same track/rest/window → anim bytes | **identical** |
| Render | re-rendered shot-xsands-a from replay anim → MP4 bytes | **identical** (sha `4cf718f2…`, 182425 bytes) |

MediaPipe CPU inference proved deterministic on this box (same bundle, same frames). Blender EEVEE render of the anim path is deterministic (matches ANIME-02's procedural-path finding). No interactive steps exist anywhere in the chain.
