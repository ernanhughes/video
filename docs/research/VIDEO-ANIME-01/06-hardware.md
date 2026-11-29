# 06 — Hardware Feasibility (RTX 2060 12 GB, Windows)

Verified host facts (2026-11-27): `nvidia-smi` reports RTX 2060 12 GB, ~7.5 GB free at idle, driver 591.44. Disk ~1.9 TB free. FFmpeg + ffprobe + Node present. Blender absent. `video/venv` has no torch (pydantic only). Python 3.13.15 (compatible with `bpy` 5.3.0 wheel which needs 3.13).

## What fits comfortably

| Workload | Expectation on this box | Notes |
| -------- | ----------------------- | ----- |
| Blender EEVEE 720p/1080p short shots | **Yes.** 2060 handles EEVEE scenes with modest lighting/particles; 5–15 s shots render in minutes. This is the ANIME-02/04 workhorse | Keep samples low, bake physics, prefer EEVEE for iteration, Cycles for hero frames |
| Blender Cycles (CUDA/OptiX) short shots | **Yes with discipline.** `--cycles-device CUDA` or `OPTIX`, low samples + denoise, 720p first. 1080p hero shots possible but slower; measure per-shot | GPU + CPU (`+CPU`) fallback if VRAM pressure. Monitor with `--cycles-print-stats` |
| MediaPipe pose extraction | **Yes, CPU.** Lite bundle ~30–50 ms/frame CPU; full heavier but still CPU-viable. No GPU contention with rendering if sequenced | Run extraction before/after renders, not concurrently |
| Remotion preview + FFmpeg finalize | **Yes.** Already proven in CI/showcase. No change | — |
| `bpy` as Python module | **Yes, after install.** Needs matching Python 3.13 + ~ Blend files local. Test import + headless frame render as install gate | Pin `bpy==<lts>`; Blender portable install also gives `blender -b` CLI path |
| Mixamo FBX playback/retarget in Blender | **Yes.** Data-bound, not compute-bound | — |

## What is tight or deferred

| Workload | Assessment |
| -------- | ---------- |
| Modern video-diffusion (Wan-class, Seedance-class, pose-conditioned video-to-video) at 1080p long | **Tight.** 12 GB = 720p short-clip territory with offload/tiling, or hosted. Gate Arm C trials by explicit VRAM + time + cost budget. Never assume local 1080p long-form |
| MoCapAnything inference | **Unknown — verify.** Research code; short-clip inference likely fits 12 GB but unproven here. ANIME-03 must measure peak VRAM + time + rotation error before any commitment |
| Unreal 5.9 Lumen/Nanite cinematic + MCP loop | **Heavy.** Runs, but editor + GPU load + multi-GB project overhead make it a poor CI/default backend on this box. Keep as optional, not required |
| Live2D Cubism editor authoring | Light at runtime, but authoring is manual GUI work — schedule cost, not GPU cost |

## Resource policy for experiments

1. **First-class metric:** peak GPU VRAM, wall time, and out-of-pocket cost per shot, alongside quality/consistency. A method that looks better but exceeds 12 GB or 3× time budget fails qualification for local production.
2. **Sequence, don't collide:** never run Blender GPU render + diffusion inference concurrently on the 2060. MediaPipe CPU work may overlap renders.
3. **Caps for ANIME-01 comparison:** 720p, ≤10 s per arm, EEVEE for B, single checkpoint for C, ≤3 visual-revision iterations. Report 1080p Cycles as stretch only.
4. **Installs allowed in ANIME-02:** Blender LTS portable + `bpy` pinned wheel + MediaPipe pip package + test assets (<2 GB total). No UE install, no paid mocap, no hosted video-gen spend without separate approval.
