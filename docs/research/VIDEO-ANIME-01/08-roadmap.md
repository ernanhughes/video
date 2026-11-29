# 08 — Integration Roadmap (aligned to R2b–R5)

No competing programme. Each ANIME milestone lands as sidecars + validators + one renderer adapter, keeping `VideoProject` canonical.

| Stage | Goal | Lands in `video` terms | Depends on |
| ----- | ---- | ---------------------- | ---------- |
| VIDEO-ANIME-01 (this dossier) | Discovery + qualification | docs only | R2a ✅ |
| VIDEO-ANIME-02 | One character, one motion, one render | `cinematic.py` minimal structs + Blender headless adapter (external script, not in IR) + `renders/shots/` convention; `clip_missing` check | R2b tracing (prompt/version fingerprints for shot plans) |
| VIDEO-ANIME-03 | Motion extraction + retarget | MediaPipe baseline path; MoCapAnything trial report (error/VRAM/time/license); `MotionClip{source, retarget_map}` + provenance | R2c asset orchestration (motion requests as typed plan state, deterministic IDs) |
| VIDEO-ANIME-04 | Envs, props, attachments, cinematography | `Environment/Prop/CameraSpec` + Blender set/scene builder; costume/prop validators | R2c + R2d editor loop (preview/accept/revert per shot) |
| VIDEO-ANIME-05 | A/B/C café comparison | Full `07` spec; metrics harness (deterministic continuity + embedding + human/VLM preference capture) | R3 evaluators (clarity/pacing/composition/motion) + preference corpus |
| VIDEO-ANIME-06 | AI visual inspection + bounded correction | Typed defect list → `CinematicPatch` (retime/swap/recamera/re-render, shot-scoped) + iteration cap + attempt log | R4 improve loop (`inspect→hypothesize→candidate→validate→rank→accept`) |
| VIDEO-ANIME-07 | Asset library + multi-scene | Versioned/searchable library, license gate, world-graph (character owns object, wears X in scene Y, knows Z) | R2d history + R3 corpus + R5 reference pools |
| VIDEO-ANIME-08 | First short anime film | Multi-scene production using only library + bounded generation; cost amortization report | R5 learned taste (author/style profiles) if corpus justifies it |

R2b (adapters, fingerprints, repair) and R2c (asset IDs, provenance, materialization) are the immediate unblockers — ANIME-02/03 should be built to consume them, not to bypass them.
