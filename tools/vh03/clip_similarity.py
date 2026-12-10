"""VH-04 WP-E: CLIP ViT-L/14 cosine similarity (experiment tool).

Runs in the Jeveration venv (open_clip + torch present there). Embeds
reference + candidate images and reports cosine similarity — a raw
appearance-similarity number, NEVER an identity probability.

Usage:
  C:\\tools\\Jeveration\\.venv\\Scripts\\python.exe tools/vh03/clip_similarity.py
      --model C:/huggingface_models/hub/models--timm--vit_large_patch14_clip_336.openai/snapshots/<rev>/open_clip_model.safetensors
      --reference <ref.png> --candidates <a.png> [<b.png> ...] --out <sim.json>

Prints JSON to stdout. Pretrained name must match the weights:
ViT-L-14-336 with openai params.
"""

from __future__ import annotations

import argparse
import json
import sys
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--reference", required=True)
    ap.add_argument("--candidates", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--install-root", default="C:/tools/Jeveration")
    args = ap.parse_args()

    sys.path.insert(0, args.install_root)
    real_stdout, sys.stdout = sys.stdout, sys.stderr
    import torch
    import open_clip
    from PIL import Image
    sys.stdout = real_stdout

    t_load = time.time()
    model, _, preprocess = open_clip.create_model_and_transforms(
        "ViT-L-14-336", pretrained=args.model, device="cuda")
    model.eval()
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    load_s = round(time.time() - t_load, 1)

    def embed(path: str):
        image = preprocess(Image.open(path).convert("RGB")).unsqueeze(0).cuda()
        with torch.no_grad(), torch.cuda.amp.autocast():
            features = model.encode_image(image)
            features = features / features.norm(dim=-1, keepdim=True)
        return features.cpu()

    with torch.no_grad():
        ref = embed(args.reference)
    results = {"model": args.model, "reference": args.reference,
               "load_s": load_s, "similarities": []}
    for candidate in args.candidates:
        t0 = time.time()
        cand = embed(candidate)
        sim = float((ref @ cand.T).item())
        results["similarities"].append({
            "candidate": candidate, "cosine": round(sim, 4),
            "inference_s": round(time.time() - t0, 2)})
    Path = __import__("pathlib").Path
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
