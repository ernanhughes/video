# 04 — Object and Interaction Contracts

New `cinematic.py` models (all validated, all negative-tested):

- `Anchor {id, kind: surface|grasp|sit|hinge|placement, position (prop-local), yaw, extent}`.
- `PropAsset {id, version, source_file XOR fixture, anchors[], provenance}` — exactly one source; duplicate anchor ids rejected.
- `EnvInstance {instance_id, prop_ref (id@version), position, yaw, scale}` — NaN/inf transforms rejected; duplicate ids rejected; unknown/version-mismatched refs rejected.
- `Environment {…, instances[], floor_z, bounds, lighting, provenance}`.
- `Attachment {prop_instance, bone, attach_frame, release_frame?, release_position?, grasp_offset?}` — release must follow attach and carry a position.
- `ReachEvent {arm, target, start<=hold<=return, root_override?, label}` — **label must contain STAGED** (contract-level honesty: procedural reach can never validate as extracted motion).
- `WorldState {objects: {id: {holder|None, surface|None, position|None, env_ref}}}` with transitions:
  - `pickup(obj, by)`: unknown → error; already held → error.
  - `release(obj, surface, pos)`: unheld → error (covers release-without-attach).
  - `check_teleport(other, 5 cm)`: resting→resting jumps flagged; held objects exempt (they move with the holder); missing objects flagged.
- `WorldBlock {environment, props[], state, attachments[], reach?}` — cross-checks instances↔props↔state; double-hold unrepresentable by construction (single holder slot).
- `ShotManifest.world: WorldBlock | None` (optional; all ANIME-02/03 manifests re-validate with `world=None`).

`load_track` additionally lifts `fps` from `source.fps` (validator caught the nesting gap).
