"""VH-03 WP-F: one-shot blind visual observation (experiment tool).

Loads Qwen2.5-VL-3B-Instruct from a local directory, describes ONE image
with a neutral prompt (no target, no rubric, no benchmark context), and
writes a typed JSON observation. Blind by construction: the script never
receives the scene specification.

Usage (video venv python):
  .\\venv\\Scripts\\python.exe tools/vh03/vl_observe.py
      --model C:/Projects/video/.tools/anime05/models/Qwen2.5-VL-3B-Instruct
      --image <path> --out <observation.json>

Prints the observation JSON to stdout; warnings/diagnostics go to stderr.
"""

from __future__ import annotations

import argparse
import json
import sys
import time

OBSERVE_PROMPT = """Describe only what you literally see in this image. Reply with
EXACTLY one JSON object, no other text, with these keys:
{
  "subjects": ["short noun phrases for each distinct person or animal, or empty list"],
  "character_count": <integer number of distinct people, or null when genuinely unsure>,
  "objects": ["short noun phrases for salient non-person objects"],
  "positions": {"<subject or object>": "<where in the frame, e.g. left foreground>"},
  "setting": "<one phrase for the location/scene>",
  "properties": {"<subject or object>": "<visible attribute, e.g. clothing color>"},
  "uncertainties": ["anything you cannot tell from this image"]
}
If you cannot determine a field, use null (for character_count) or an empty
list/object and say so in uncertainties. Never guess identities or names."""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-new-tokens", type=int, default=512)
    args = ap.parse_args()

    import torch
    from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

    t_load_start = time.time()
    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        args.model, torch_dtype=torch.bfloat16, device_map="auto")
    processor = AutoProcessor.from_pretrained(args.model)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    load_s = round(time.time() - t_load_start, 1)

    messages = [{"role": "user", "content": [
        {"type": "image", "image": args.image},
        {"type": "text", "text": OBSERVE_PROMPT}]}]
    text = processor.apply_chat_template(messages, tokenize=False,
                                         add_generation_prompt=True)
    try:
        from qwen_vl_utils import process_vision_info
        image_inputs, _ = process_vision_info(messages)
        inputs = processor(text=[text], images=image_inputs, padding=True,
                           return_tensors="pt")
    except ImportError:
        from PIL import Image
        pil = Image.open(args.image).convert("RGB")
        inputs = processor(text=[text], images=[[pil]], padding=True,
                           return_tensors="pt")
    inputs = {k: (v.to(model.device) if hasattr(v, "to") else v)
              for k, v in inputs.items()}
    t_infer_start = time.time()
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=args.max_new_tokens,
                             temperature=0.0, do_sample=False)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    infer_s = round(time.time() - t_infer_start, 1)
    raw = processor.batch_decode(
        out[:, inputs["input_ids"].shape[1:][0]
              if isinstance(inputs["input_ids"], list) else inputs["input_ids"].shape[1]:],
        skip_special_tokens=True)[0]
    observation = _parse(raw)
    observation["_meta"] = {"model": args.model, "image": args.image,
                            "load_s": load_s, "inference_s": infer_s}
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(observation, handle, indent=2)
    print(json.dumps(observation, indent=2))
    return 0


def _parse(raw: str) -> dict:
    text = raw.strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return {"subjects": [], "character_count": None, "objects": [],
                "positions": {}, "setting": None, "properties": {},
                "uncertainties": ["no JSON object in model output"],
                "raw": raw}
    try:
        parsed = json.loads(text[start:end + 1])
    except ValueError:
        return {"subjects": [], "character_count": None, "objects": [],
                "positions": {}, "setting": None, "properties": {},
                "uncertainties": ["model output was not valid JSON"],
                "raw": raw}
    observation = {
        "subjects": list(parsed.get("subjects") or []),
        "character_count": parsed.get("character_count"),
        "objects": list(parsed.get("objects") or []),
        "positions": dict(parsed.get("positions") or {}),
        "setting": parsed.get("setting"),
        "properties": dict(parsed.get("properties") or {}),
        "uncertainties": list(parsed.get("uncertainties") or []),
        "raw": raw,
    }
    if (not isinstance(observation["character_count"], int)
            and observation["character_count"] is not None):
        observation["character_count"] = None
        observation["uncertainties"].append("character_count was not an integer")
    return observation


if __name__ == "__main__":
    raise SystemExit(main())
