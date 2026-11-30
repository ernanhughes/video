"""ANIME-05 Arm A: direct T2V with Wan2.1-T2V-1.3B (Diffusers), feasibility-tier 480p.

No B renders/skeletons/depth are used as input (protocol purity). Everything
retained: prompt, seed, params, failures.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video

MODEL_ID = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
LOCAL_DIR = "C:/Projects/video/.tools/anime05/models/Wan2.1-T2V-1.3B-Diffusers"


def resolve_model():
    p = Path(LOCAL_DIR)
    if (p / "transformer").exists():
        return str(p)
    return MODEL_ID


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--negative", default="static, blurred details, subtitles, deformed, disfigured, ugly, low quality")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--frames", type=int, default=49)
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--width", type=int, default=832)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    model_id = resolve_model()
    vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae",
                                           torch_dtype=torch.float16)
    pipe = WanPipeline.from_pretrained(model_id, vae=vae,
                                       torch_dtype=torch.float16)
    # Throughput recipe (ANIME-05): fp16 throughout for sm_75 tensor cores;
    # T5 back to fp32 on CPU (fp16 CPU GEMM is unvectorized and ~10x slower);
    # transformer + VAE resident on GPU (no per-step offload churn).
    pipe.text_encoder.to("cpu")
    pipe.text_encoder.to(torch.float32)
    pipe.transformer.to("cuda")
    pipe.vae.to("cuda")
    load_s = time.time() - t0
    vram = torch.cuda.memory_allocated() / 1e9

    gen_s = time.time()
    frames = pipe(prompt=args.prompt, negative_prompt=args.negative,
                  height=args.height, width=args.width,
                  num_frames=args.frames,
                  num_inference_steps=args.steps,
                  guidance_scale=6.0,
                  generator=torch.Generator(device="cpu").manual_seed(args.seed)
                  ).frames[0]
    gen_s = time.time() - gen_s
    peak = torch.cuda.max_memory_allocated() / 1e9
    export_to_video(frames, str(out.with_suffix(".mp4")), fps=16)
    rec = {"model": model_id, "prompt": args.prompt, "seed": args.seed,
           "frames": args.frames, "steps": args.steps,
           "size": [args.width, args.height],
           "load_s": round(load_s, 1), "gen_s": round(gen_s, 1),
           "vram_after_load_gb": round(vram, 2),
           "peak_vram_gb": round(peak, 2),
           "mp4_sha256": hashlib.sha256(out.with_suffix(".mp4").read_bytes()
                                        ).hexdigest()}
    out.with_suffix(".json").write_text(json.dumps(rec, indent=2))
    print("WAN_DONE " + json.dumps(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
