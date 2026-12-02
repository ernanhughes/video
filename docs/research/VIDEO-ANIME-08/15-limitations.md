# 15 — Known Limitations

1. **Artistic quality is prototype-grade.** Low-poly character/environment;
   no cel shading, no facial animation, no natural grasp. The film is coherent,
   not beautiful.
2. **Acting is minimal.** Walk + staged reach only; no sitting, gaze, gesture,
   or multi-character interaction.
3. **No dialogue/lip-sync.** Narration is off-screen; SAPI quality is robotic.
4. **Book destination reads by framing,** not by a clearly visible window
   placement (windowsill prop/anchor not implemented).
5. **Automation is partial.** Assets/recipes/manifests are scripted; screenplay
   and framing intent were authored by hand. No claim of full automation.
6. **Continuity is state-level,** not pixel-level; costume/lighting drift across
   shots is not automatically verified.
7. **Two of seven shots needed revision;** revision detection for composition
   (f06) was human/agent visual, not automatic.
8. **Film media is local/git-ignored;** editable sources are in-repo. Rebuild
   requires Blender + the local GLB/audio assets.
9. **No Remotion titles** (node_modules absent); drawtext used.
10. **Single scene family** — café only; reuse claims remain bounded.
