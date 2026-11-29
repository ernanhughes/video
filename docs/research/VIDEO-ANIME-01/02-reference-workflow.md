# 02 — Reference Workflow Analysis

**Limitation upfront:** no video file, URL, or transcript was supplied with the proposal. This analysis reconstructs the claimed UE5.9 workflow from the 5-mechanism summary + independent docs/papers. Each row marks **demonstrated (in UE docs/papers)** vs **claimed (creator-specific)** vs **hypothesis (needs our test)**.

## The five mechanisms

| # | Mechanism (creator terms) | What it means technically | Status | Transfers to anime? |
| - | ------------------------- | ------------------------- | ------ | ------------------- |
| 1 | Persistent characters (samurai + boss skeletons) | Rigged mesh + skeleton reused across shots; appearance fixed once | **Demonstrated** — standard skeletal animation, UE Control Rig / Blender armatures | Yes — recurring anime cast. Solves identity drift structurally, not probabilistically |
| 2 | Reusable environments (Megascans arenas) | Versioned sets/props with lighting | **Demonstrated** — Fab/Quixel libraries, UE levels, Blender .blend libraries | Yes — café, street, bedroom, school as versioned assets |
| 3 | Reusable VFX (fire, smoke, explosions) | Particle / volume libraries (Niagara, Blender geo-nodes) | **Demonstrated** — libraries exist | Yes — rain, snow, magic, atmosphere as parameterized effects |
| 4 | Motion extraction (video → skeletal animation) | Monocular video → joint rotations → retarget | **Partially demonstrated.** MediaPipe (33 landmarks, CPU real-time) is mature. MoCapAnything V1/V2 (CVPR'26, Huawei) shows arbitrary-skeleton mocap + cross-species retarget in papers/demos, code on project page — **research-grade, not product**. Creator's "DINO pipeline" is **unverified**: DINO/DINOv2 is a self-supervised vision backbone, not a mocap+retarget system by itself; likely DINO features inside a larger pipeline. Rokoko is commercial mocap hardware/software, not generative extraction | Yes, with qualification: MediaPipe = today baseline; MoCapAnything = experiment; "DINO does mocap" needs correction |
| 5 | Visual feedback loop (Claude inspects Unreal screenshots) | Render → VLM inspect → bounded revise → re-render | **Demonstrated pattern** — UE 5.9 Unreal MCP + scene capture + `execute_python` make this scriptable; screenshot-report tools exist. Creator's specific loop is **claimed** (not re-observed here) | Yes — this is R4 `inspect → hypothesize → candidate → validate → rank → accept` applied to shots. Our Remotion preview + FFmpeg frames give the same hook without UE |

## What the creator got right (architectural insight)

**Do not ask the generator to solve appearance × motion × scene jointly.** Factor them:

- *What does the character look like?* → persistent asset (VRoid/VRM, Live2D layers, Blender rig).
- *How does it move?* → reusable motion (Mixamo, mocap, hand-authored, extracted video as motion source only).
- *What does the scene look like?* → environment + cinematography + effects + compositing.

Generative video is then demoted from "the film" to **one of four shot-production methods**: (a) atmospheric/dream/VFX shots where control matters less, (b) motion-reference source, (c) generative finish over a structured render (pose/depth-guided video-to-video). This is the correct use of its strengths.

## What to correct / qualify

1. **"DINO animation pipeline"** — do not budget or architect around a product called DINO-mocap. DINOv2 = feature backbone. If the creator used it, it was for correspondence/segmentation inside custom code. Our motion-extraction bets are MediaPipe (now) → MoCapAnything V2 (trial) → Rokoko (only if budget allows).
2. **Seedance as motion source** — Seedance-class models generate *pixels*, not joint angles. They are useful as reference-video generators for extraction, not as rig drivers. Keep the pixel↔joint boundary explicit.
3. **Unreal ≠ required.** UE 5.9 MCP (local HTTP `127.0.0.1:8000/mcp`, toolsets, `execute_python`, scene capture, Fab access) is real and well-documented, but it buys a heavyweight editor + GPU + Windows process. Nothing in mechanisms 1–5 requires UE; Blender headless (`-b --python --python-exit-code`, EEVEE/Cycles, `bpy` PyPI for 3.13) covers the same factoring at far lower operational cost. UE stays an **optional cinematic backend**, not the core.
4. **Screenshot critique ≠ solved.** VLM shot review works for gross errors (missing prop, wrong staging, broken limb) and fails silently on subtle timing/acting. It must be bounded (shot-scoped patch ops) and scored against held-out revisions, or it becomes an infinite repaint loop.

## Transfer decision per mechanism

- Adopt 1, 2, 3, 5 into the `video` extension (assets + deterministic render + bounded visual revision).
- Adopt 4 in two tiers: Tier-1 MediaPipe pose baseline (local, CPU, proven); Tier-2 MoCapAnything trial (research, needs VRAM + license + reproducibility check before any roadmap commitment).
