"""ANIME-05 Arm A video: AnimateDiff (SD1.5 + motion adapter), local, fast."""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch
from diffusers import AnimateDiffPipeline, MotionAdapter
from diffusers.utils import export_to_video

SD = "C:/Projects/video/.tools/anime05/models/sd15"
MOTION = ("C:/Projects/video/.tools/anime05/models/"
          "animatediff-motion-adapter-v1-5")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--negative", default="blurry, low quality, deformed, watermark, text")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--frames", type=int, default=16)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--width", type=int, default=512)
    ap.add_argument("--height", type=int, default=512)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    adapter = MotionAdapter.from_pretrained(MOTION, torch_dtype=torch.float16)
    pipe = AnimateDiffPipeline.from_pretrained(SD, motion_adapter=adapter,
                                               torch_dtype=torch.float16)
    pipe.enable_model_cpu_offload()
    load_s = time.time() - t0
    gen_s = time.time()
    frames = pipe(prompt=args.prompt, negative_prompt=args.negative,
                  width=args.width, height=args.height,
                  num_frames=args.frames,
                  num_inference_steps=args.steps, guidance_scale=7.0,
                  generator=torch.Generator(device="cpu").manual_seed(args.seed)
                  ).frames[0]
    gen_s = time.time() - gen_s
    peak = torch.cuda.max_memory_allocated() / 1e9
    export_to_video(frames, str(out.with_suffix(".mp4")), fps=8)
    rec = {"adapter": "animatediff-motion-adapter-v1-5", "prompt": args.prompt,
           "seed": args.seed, "frames": args.frames, "steps": args.steps,
           "size": [args.width, args.height],
           "load_s": round(load_s, 1), "gen_s": round(gen_s, 1),
           "peak_vram_gb": round(peak, 2),
           "mp4_sha256": hashlib.sha256(out.with_suffix(".mp4").read_bytes()
                                        ).hexdigest()}
    out.with_suffix(".json").write_text(json.dumps(rec, indent=2))
    print("ANIM_DONE " + json.dumps(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
