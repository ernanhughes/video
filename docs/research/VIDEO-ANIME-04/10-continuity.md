# 10 — Continuity Validation Report (E07)

Chain `cafe-morning`: W1 (establish, walk) → W2 (pickup) → W3 (closeup release).

- Deterministic checks run in `make_world_shots.py`: W1.end→W2.start and W2.end→W3.start both pass `check_teleport` (5 cm) plus holder-equality (resting→resting, held→held across the W2→W3 cut).
- Cup positions: start (−0.12,−0.302,0.691) → spot-b (0.15,−0.302,0.691) [W2] → beside books (0.38,−0.41,0.691) [W3]. Book never moves (branch W4 aside).
- Integration: 3-scene VideoProject (`cafe-arrive/pickup/closeup`, 10.0 s) validates with zero issues and renders through the untouched FFmpeg path; each scene carries `cinematic_shot_id` + `env_ref` metadata.
- Deliberate cuts (wide→mid→closeup) vs accidental failures are distinguished by the boundary assertions: any teleport, holder flip, or missing object fails the build before Blender runs.
