# 11 — Known Limitations (honest, load-bearing)

1. **Rigid segments, not skinned mesh.** Limbs are capsules parented to bones. Joints stay connected (extended segments overlap), but elbows/knees show wedge flattening under flexion rather than skin deformation. Next step is weight-mapped skinning or capsule-joint spheres — not yet built.
2. **Procedural walk, not captured motion.** The gait is sinusoidal keyframes: plausible at a glance, but foot slide and ground contact are approximate (no IK, no contact constraints). This is why ANIME-03 is motion extraction + retargeting — the pipeline now has somewhere to put better motion.
3. **Stylized puppet look.** Charming but simple: primitive-built face/hair, no mouth, no fingers, no cloth sim. "Recognizable anime-style" is met for qualification; broadcast hero quality is not claimed.
4. **Frontal-face design.** Eyes/face authored for −Y cameras. Side/back views read correctly as a puppet but the face is directional. A 360°-ready head (and lip-sync) is future work.
5. **Blender 4.5 API specifics.** `BLENDER_EEVEE_NEXT` enum, `--python-exit-code` ordering, RNA bone-parenting inverse behavior, and Blender-CWD path resolution are all version-sensitive. Pinned version + smoke render in CI would be needed before this path is load-bearing in automation.
6. **No VRM/Mixamo yet.** The deferred paths (Alicia corporate-use exclusion, Mixamo login/redistribution bars) remain open questions for any stage that wants higher-fidelity or captured motion. They were investigated, not solved.
7. **Single character, no interaction.** No multi-character scene, no prop grasping, no dialogue. The continuity validators in ANIME-01 (`05-contracts.md`) remain unbuilt — this stage only proves the sidecar can carry the data they will need.
