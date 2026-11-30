"""ANIME-05 fast loop: many cheap candidates, rank, refine winners.

Regime: SD1.5 txt2img (~seconds/image) -> rank -> img2img refine.
200 images at 8 steps ~= 10 minutes. Compare: one Wan shot ~= 13 hours.
Throughput enables selection; selection enables quality.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch
from diffusers import (AutoencoderKL, StableDiffusionImg2ImgPipeline,
                       StableDiffusionPipeline, UNet2DConditionModel)
from diffusers.schedulers import PNDMScheduler
from transformers import (CLIPImageProcessor, CLIPTextModel, CLIPTokenizer)

MODEL = "C:/Projects/video/.tools/anime05/models/sd15"


def build(txt2img_only=False):
    tok = CLIPTokenizer.from_pretrained(MODEL, subfolder="tokenizer")
    te = CLIPTextModel.from_pretrained(MODEL, subfolder="text_encoder",
                                       torch_dtype=torch.float16)
    unet = UNet2DConditionModel.from_pretrained(
        MODEL, subfolder="unet", torch_dtype=torch.float16)
    vae = AutoencoderKL.from_pretrained(MODEL, subfolder="vae",
                                        torch_dtype=torch.float16)
    sched = PNDMScheduler.from_pretrained(MODEL, subfolder="scheduler")
    feat = CLIPImageProcessor.from_pretrained(MODEL, subfolder="feature_extractor")
    common = dict(tokenizer=tok, text_encoder=te, unet=unet, vae=vae,
                  scheduler=sched, feature_extractor=feat,
                  safety_checker=None, requires_safety_checker=False)
    t2i = StableDiffusionPipeline(**common)
    t2i.enable_model_cpu_offload()
    i2i = None if txt2img_only else StableDiffusionImg2ImgPipeline(**common)
    if i2i is not None:
        i2i.enable_model_cpu_offload()
    return t2i, i2i


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["sweep", "refine"], required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--negative", default="blurry, low quality, deformed, watermark, text")
    ap.add_argument("--seeds", default="0,1,2,3,4,5,6,7")
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--strength", type=float, default=0.5)
    ap.add_argument("--init", default=None)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--size", default="512,512")
    args = ap.parse_args()

    w, h = (int(x) for x in args.size.split(","))
    seeds = [int(s) for s in args.seeds.split(",")]
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    t2i, i2i = build(txt2img_only=args.mode == "sweep")
    t0 = time.time()
    recs = []
    from PIL import Image
    init = Image.open(args.init).convert("RGB").resize((w, h)) if args.init else None
    for s in seeds:
        g = torch.Generator(device="cpu").manual_seed(s)
        t1 = time.time()
        if args.mode == "sweep":
            img = t2i(args.prompt, negative_prompt=args.negative, height=h,
                      width=w, num_inference_steps=args.steps,
                      guidance_scale=7.0, generator=g).images[0]
        else:
            img = i2i(args.prompt, negative_prompt=args.negative,
                      image=init, strength=args.strength,
                      num_inference_steps=args.steps, guidance_scale=7.0,
                      generator=g).images[0]
        dt = time.time() - t1
        p = outdir / f"{args.mode}_s{s}.png"
        img.save(p)
        recs.append({"seed": s, "seconds": round(dt, 1),
                     "sha256": hashlib.sha256(p.read_bytes()).hexdigest()[:16]})
        print(f"{args.mode} seed={s} {dt:.1f}s", flush=True)
    (outdir / "run.json").write_text(json.dumps(
        {"mode": args.mode, "prompt": args.prompt, "steps": args.steps,
         "strength": args.strength, "total_s": round(time.time() - t0, 1),
         "candidates": recs}, indent=2))
    print(f"FASTLOOP_DONE n={len(recs)} total={time.time()-t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
