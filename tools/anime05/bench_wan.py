"""ANIME-05 throughput diagnosis: compare placement/dtype configs (17f/2 steps)."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import torch
from diffusers import AutoencoderKLWan, WanPipeline

MODEL = "C:/Projects/video/.tools/anime05/models/Wan2.1-T2V-1.3B-Diffusers"
PROMPT = ("Aria: a small stylized anime girl with brown bob hair, sky-blue top. "
          "Warm low-poly 3D animation, cozy cafe interior, daylight.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["a", "b"], required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    t0 = time.time()
    if args.mode == "a":
        vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder="vae",
                                               torch_dtype=torch.float32)
        pipe = WanPipeline.from_pretrained(MODEL, vae=vae,
                                           torch_dtype=torch.bfloat16)
        pipe.enable_model_cpu_offload()
    else:
        pipe = WanPipeline.from_pretrained(MODEL, torch_dtype=torch.float16)
        pipe.text_encoder.to("cpu")
        pipe.transformer.to("cuda")
        try:
            pipe.vae.to("cuda")
        except RuntimeError:
            pipe.vae.to("cpu")
    load_s = time.time() - t0
    print(f"load {load_s:.1f}s, vram={torch.cuda.memory_allocated()/1e9:.2f}GB",
          flush=True)

    torch.cuda.reset_peak_memory_stats()
    t1 = time.time()
    frames = pipe(prompt=PROMPT, height=480, width=832, num_frames=17,
                  num_inference_steps=2, guidance_scale=6.0,
                  generator=torch.Generator(device="cpu").manual_seed(7)
                  ).frames[0]
    gen_s = time.time() - t1
    peak = torch.cuda.max_memory_allocated() / 1e9
    print(f"MODE {args.mode}: gen {gen_s:.1f}s peak {peak:.2f}GB", flush=True)
    from diffusers.utils import export_to_video
    export_to_video(frames, args.out, fps=16)
    print("wrote", args.out, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
