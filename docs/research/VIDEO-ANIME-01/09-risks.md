# 09 — Risks, Limitations, Open Questions

## Risks

1. **Rig quality ceiling.** A persistent rig guarantees consistency, not beauty. Bad weights, stiff faces, and dead eyes will look worse than generative mush. Mitigation: start with proven VRoid topology + Mixamo motion; budget hand-tuning; judge B on consistency/locality, not raw appeal.
2. **Authoring cost.** Character/env/rig setup is front-loaded. If we build assets per video instead of reusing, economics invert. Mitigation: library-first rule — ANIME-02+ assets must be reused in ≥2 shots/scenes or they don't count as assets.
3. **MoCapAnything immaturity.** Research code, churn, unclear VRAM/license, Huawei provenance review. Mitigation: trial-gated; MediaPipe baseline always works without it.
4. **UE temptation.** Full editor + MCP + Fab is seductive and heavy. Mitigation: UE stays optional backend; no UE work until Blender ceiling is measured.
5. **License landmines.** VRoid base not CC0; Hub models per-uploader terms; Mixamo Adobe terms; checkpoints RAIL/non-commercial; Fab assets per-item. Mitigation: provenance + license gate in validation; no scraped assets.
6. **VLM critique loops.** Unbounded "make it better" repaint cycles burn time and drift identity. Mitigation: typed defects, shot-scoped patches, ≤3 iterations, attempt logging.
7. **Second-IR drift.** Well-meaning cinematic fields leak renderer syntax into the canon. Mitigation: sidecar rule + review checklist on every contract change.
8. **Blender API churn.** `bpy` breaks across majors; `bpy.ops` fails headless. Mitigation: pin LTS, prefer data API, keep a headless smoke render in CI.

## Limitations of this dossier

- Inspected READMEs + core `video` modules + local test run; **did not audit every implementation file**, did not execute renders, did not benchmark animation tech, did not review footage.
- `AI-Auto-Video-Generator` not present locally — uncited beyond its absence.
- No reference video/transcript supplied — workflow analysis rests on the proposal's summary + public docs/papers.
- Licensing rows are research signals; confirm with current vendor terms + counsel before commercial series production.
- Blender as first backend + café scene are **our recommendations**, not established requirements.

## Open questions (for ANIME-02/03)

- VRM→Blender rig fidelity: bone mapping, expressions, cloth — which converter + what breaks?
- 2D puppet vs 3D for dialogue: at what shot length does Live2D authoring pay off vs Blender?
- Cheapest reliable lip-sync + voice persistence path (voice_id stability across episodes)?
- Which single pose/depth checkpoint qualifies for Arm C on 12 GB?
- Human–VLM evaluator agreement on anime acting (is VLM critique trustworthy here)?
- Asset search/reuse UX: what makes the library actually get reused instead of re-generated?
