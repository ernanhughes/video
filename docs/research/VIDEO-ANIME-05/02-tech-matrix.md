# 02 — Technology Selection and Licensing Matrix

All generative work is local, $0, no accounts, no API keys. 14B+ checkpoints excluded a priori (VRAM).

| Candidate | Role | License | VRAM (12 GB box) | Resolution | Conditioning | Verdict |
| --------- | ---- | ------- | ---------------- | ---------- | ------------ | ------- |
| **Wan2.1-T2V-1.3B** (Diffusers `WanPipeline`) | Arm A direct T2V | Apache-2.0 | ~10 GB w/ CPU offload @480p (our RAM 131 GB covers offload) | 480p native (832×480 feasibility tier) | text only | **SELECTED for A** |
| **Wan2.1-VACE-1.3B** (Diffusers `WanVACEPipeline`) | Arm C V2V + masked refine | Apache-2.0 (same family) | 1.3B class, 480p expected feasible | 480p | video+mask+prompt | **SELECTED for C1/C2** |
| Wan2.1-I2V-14B | A image-conditioned | Apache-2.0 | 16–20 GB @720p → **excluded** | — | image | REJECTED (VRAM) |
| LTX-Video 13B (dev/distilled/FP8) | Alt T2V/I2V | Own LTX license (revenue-capped free tier — commercial caveat) | 13B class; FP8-distilled claims untested on sm_75 | 512p+ | text/image | REJECTED (license caveat + VRAM risk + Comfy-centric) |
| AnimateDiff (SD1.5 motion) | Alt video | Motion module various; SD1.5 = CreativeML Open RAIL-M (use restrictions, attribution-like terms) | fits easily | 512p | text (+ControlNet) | DEFERRED fallback (dated quality, weak identity) |
| SD1.5 + ControlNet img2img | Framewise C-fallback | RAIL-M | fits | 512p | pose/depth per frame | FALLBACK only if VACE fails (expected flicker; must be labeled framewise, not temporal) |
| Wan-Fun-Control (pose) | C2 pose-conditioned | unknown at freeze | adds 2nd model DL | 480p | pose video | DEFERRED (complexity; revisit if VACE disappoints) |
| Inochi2D (BSD-2) | Arm D real 2D | BSD-2 (code); art must be authored | light | — | mesh rig (GUI-authored) | See D plan: billboard-orthographic lite first; full Inochi rig out of scope |
| Qwen2.5-VL-3B-Instruct | E07 VLM eval | Qwen license (record at DL; eval-use only, no redistribution) | ~8 GB bf16, fits alongside? (sequential use, not concurrent with gen) | frames@1fps | video+image | PROPOSED for eval; BLOCKED until downloaded |

Downloads: one family at a time (Wan2.1-1.3B pair first). Every checkpoint hash + config recorded in candidate manifests; failures retained.
