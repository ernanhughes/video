# VIDEO-ANIME-01 — Structured Character Animation Discovery

**Status:** discovery dossier (no implementation, no heavy installs, no paid calls, no commit).
**Date:** 2026-11-27. **Host:** Windows + WSL2, RTX 2060 12 GB, driver 591.44.
**Question:** can persistent rigged characters + reusable environments/motion + deterministic rendering + selective generative video improve consistency, controllability and long-run cost inside the existing `video` studio — without replacing it?

**Recommendation: CONDITIONAL GO** — proceed to VIDEO-ANIME-02 (one character, one motion, one headless render). Defer Unreal as execution backend. Treat MoCapAnything as research candidate, MediaPipe as baseline. See `10-decision.md`.

## What was actually verified

- `C:\Projects\video`: 26/26 pytest pass (2026-11-27). R2a complete: canonical `VideoProject` IR, Remotion + FFmpeg renderers, template/command planner, scene-bounded `RevisionPatch`, deterministic validation. FFmpeg 7.x + ffprobe + Node present. Blender absent. Torch not installed in `video/venv`.
- `C:\Projects\youtube-videos`: present. Plugin-first lesson pipeline (YT01 review gate, YT02 code engine, YT03 evidence engine). Not a video renderer; value is editorial workflow + provenance pattern.
- `C:\Projects\AI-Auto-Video-Generator`: **not present locally** — could not verify. Treat any claims about it as unverified.
- Reference video/transcript for the UE5.9 workflow was **not supplied** — analysis below is based on the 5-mechanism summary in the proposal plus independent web checks (UE 5.9 MCP docs, MoCapAnything paper, MediaPipe docs, VRoid guidelines). Demonstrated vs claimed is marked explicitly.
- No Blender render, no model inference, no paid API was run in this stage.

## Dossier map

| File | Contents |
| ---- | -------- |
| `01-repo-inventory.md` | Capability inventory, contracts, integration boundaries |
| `02-reference-workflow.md` | Transferable mechanisms, what transfers to anime |
| `03-technology-matrix.md` | Candidate technologies, licensing, automation, HW |
| `04-architecture.md` | Renderer-neutral extension that preserves `VideoProject` |
| `05-contracts.md` | Asset / shot contract sketches (proposals, not implemented) |
| `06-hardware.md` | RTX 2060 12 GB feasibility assessment |
| `07-experiment-spec.md` | Controlled café comparison A/B/C + smallest falsifying test |
| `08-roadmap.md` | Integration aligned to R2b–R5 |
| `09-risks.md` | Risks, limits, open questions |
| `10-decision.md` | Evidence-backed GO / CONDITIONAL / NO-GO |

## Core thesis (preserved)

> The video is not the artifact. The editable program that produces the video is the artifact.

ANIME-01 extends this from *programmable composition* to *programmable cinematography*: the AI directs persistent assets (characters, sets, motion, camera) whose production is versioned, validated and revisable. Generative video becomes one tool among four (2D puppet, 3D skeletal, generative, hybrid finish), chosen per shot.
