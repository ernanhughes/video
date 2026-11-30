"""ANIME-05 Arm C: hybrid finishing with Wan2.1-VACE-1.3B (Diffusers).

C1: plain V2V (all-white mask — regenerate guided by source video + prompt).
C2: character-masked (matte frames as mask — background preserved exactly).

Frame counts must satisfy (N-1) % 4 == 0 (Wan latent grid). Resampling to
16 fps native is done OUTSIDE (ffmpeg); this script consumes frame dirs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path

import torch
from diffusers import AutoencoderKLWan, UniPCMultistepScheduler, WanVACEPipeline
from diffusers.utils import export_to_video
from PIL import Image

MODEL_ID = "Wan-AI/Wan2.1-VACE-1.3B-diffusers"
LOCAL_DIR = "C:/Projects/video/.tools/anime05/models/Wan2.1-VACE-1.3B-diffusers"


def resolve_model():
    if Path(LOCAL_DIR, "transformer").exists():
        return LOCAL_DIR
    return MODEL_ID


def load_frames(d: Path, n: int, size: tuple[int, int], gray=False):
    files = (sorted(d.glob("frame_*.png")) + sorted(d.glob("f_*.png")) +
             sorted(d.glob("matte_*.png")))
    assert len(files) >= n, f"only {len(files)} frames in {d}"
    out = []
    for f in files[:n]:
        im = Image.open(f).convert("RGB").resize(size)
        out.append(im)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", required=True)
    ap.add_argument("--mask-dir", default=None)
    ap.add_argument("--frames", type=int, required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--negative", default="static, blurred details, subtitles, deformed, low quality")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--width", type=int, default=832)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    assert (args.frames - 1) % 4 == 0, "num_frames must satisfy (N-1)%4==0"

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    size = (args.width, args.height)
    video = load_frames(Path(args.video_dir), args.frames, size)
    if args.mask_dir:
        masks = [Image.open(f).convert("L").resize(size, Image.NEAREST)
                 for f in sorted(Path(args.mask_dir).glob("matte_*.png"))[:args.frames]]
        assert len(masks) == args.frames
    else:
        masks = [Image.new("L", size, 255)] * args.frames

    t0 = time.time()
    model_id = resolve_model()
    vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae",
                                           torch_dtype=torch.float16)
    pipe = WanVACEPipeline.from_pretrained(model_id, vae=vae,
                                           torch_dtype=torch.float16)
    pipe.text_encoder.to("cpu")
    # T5-XXL in fp16 on CPU is pathologically slow (no vectorized fp16 CPU
    # kernels); fp32 on CPU encodes in ~1 min. VRAM unaffected (stays on CPU).
    pipe.text_encoder.to(torch.float32)
    pipe.transformer.to("cuda")
    pipe.vae.to("cuda")
    pipe.scheduler = UniPCMultistepScheduler.from_config(
        pipe.scheduler.config, flow_shift=3.0)
    load_s = time.time() - t0
    gen_s = time.time()
    frames = pipe(video=video, mask=masks, prompt=args.prompt,
                  negative_prompt=args.negative,
                  height=args.height, width=args.width,
                  num_frames=args.frames,
                  num_inference_steps=args.steps, guidance_scale=5.0,
                  generator=torch.Generator(device="cpu").manual_seed(args.seed)
                  ).frames[0]
    gen_s = time.time() - gen_s
    peak = torch.cuda.max_memory_allocated() / 1e9
    export_to_video(frames, str(out.with_suffix(".mp4")), fps=16)
    rec = {"model": model_id, "prompt": args.prompt, "seed": args.seed,
           "frames": args.frames, "steps": args.steps,
           "size": [args.width, args.height],
           "mask": args.mask_dir or "all-white",
           "load_s": round(load_s, 1), "gen_s": round(gen_s, 1),
           "peak_vram_gb": round(peak, 2),
           "mp4_sha256": hashlib.sha256(out.with_suffix(".mp4").read_bytes()
                                        ).hexdigest()}
    out.with_suffix(".json").write_text(json.dumps(rec, indent=2))
    print("VACE_DONE " + json.dumps(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
