"""ANIME-05 E07: VLM scoring with local Qwen2.5-VL-3B-Instruct (evaluee-blind).

Run ONLY when no generative job holds the GPU (model ~7 GB bf16).
temperature=0, fixed seed. Output: per-candidate 0-5 rubric scores + notes.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from transformers import (AutoProcessor,
                            Qwen2_5_VLForConditionalGeneration)

MODEL = "C:/Projects/video/.tools/anime05/models/Qwen2.5-VL-3B-Instruct"

DIMENSIONS = ["artistic_quality", "character_identity", "motion_quality",
              "instruction_adherence", "object_continuity",
              "revision_controllability", "production_economics",
              "reproducibility"]

PROMPT = """You are an animation quality evaluator. Score this contact sheet \
(a grid of 8 frames sampled from one video shot) on each dimension 0-5.

DIMENSIONS AND ANCHORS:
- artistic_quality: 0 broken/unwatchable, 1 crude but coherent, 2 prototype (simple low-poly 3D), 3 polished stylized, 4 cinematic stills, 5 exceptional.
- character_identity: 0 unrecognizable, 1 same palette only, 2 recognizable but drifting, 3 stable face/costume across frames, 4 exact reuse, 5 pixel-stable.
- motion_quality: 0 static, 1 movement but broken physics, 2 plausible stroll, 3 natural gait, 4 nuanced acting, 5 reference-quality. (Contact sheets show poses across time; judge pose progression.)
- instruction_adherence: count required beats visible (woman, cafe table, cup, pick up / carry / release as applicable): 0 none .. 5 all.
- object_continuity: 0 props vanish/duplicated, 2 minor pop, 3 stable with rigid staging, 5 exact persistent state.
- revision_controllability: judge ONLY visible editability cues (clean separable character/prop/background layers suggest control): 0 single baked pixels .. 5 obvious asset separation. When unsure score 2 and say so.
- production_economics: score 3 (unknown cost) unless told otherwise.
- reproducibility: score 3 (unknown provenance) unless told otherwise.

Revise the weights below ONLY from what you OBSERVE in the frames. Do not
assume any beat happened just because the context mentions it — verify each
one visually. If a required element is missing, small, or unrecognizable,
score accordingly low.

Candidate context: {context}

Reply with EXACTLY 8 lines, each `dimension: NAME score: N` (integer 0-5),
then a line `notes: <one sentence>`."""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", nargs="+", required=True)
    ap.add_argument("--contexts", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    assert len(args.images) == len(args.contexts)

    model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
        MODEL, torch_dtype=torch.bfloat16, device_map="auto")
    processor = AutoProcessor.from_pretrained(MODEL)

    results = {}
    for img_path, context in zip(args.images, args.contexts):
        import re
        messages = [{"role": "user", "content": [
            {"type": "image", "image": f"file://{Path(img_path).resolve()}"},
            {"type": "text", "text": PROMPT.format(context=context)}]}]
        text = processor.apply_chat_template(messages, tokenize=False,
                                             add_generation_prompt=True)
        # file:// image loading for Qwen2.5-VL normally needs qwen_vl_utils;
        # fall back to direct PIL embedding when it is unavailable.
        try:
            from qwen_vl_utils import process_vision_info  # type: ignore
            image_inputs, _ = process_vision_info(messages)
            inputs = processor(text=[text], images=image_inputs, padding=True,
                               return_tensors="pt")
        except ImportError:
            from PIL import Image
            pil = Image.open(img_path).convert("RGB")
            inputs = processor(text=[text], images=[[pil]], padding=True,
                               return_tensors="pt")
        inputs = {k: (v.to(model.device) if hasattr(v, "to") else v)
                  for k, v in inputs.items()}
        with torch.no_grad():
            out = model.generate(**inputs, max_new_tokens=256,
                                 temperature=0.0, do_sample=False)
        text_out = processor.batch_decode(
            out[:, inputs["input_ids"].shape[1]:],
            skip_special_tokens=True)[0]
        scores = {}
        notes = ""
        for line in text_out.strip().splitlines():
            m = re.match(r"\s*dimension\s*:\s*(\w+)\s+score\s*:\s*(\d+)",
                         line)
            if m and m.group(1) in DIMENSIONS:
                try:
                    scores[m.group(1)] = max(0, min(5, int(m.group(2))))
                except ValueError:
                    pass
                continue
            m2 = re.match(r"\s*(\w+)\s*:\s*(\d+)\s*$", line)
            if m2 and m2.group(1) in DIMENSIONS:
                try:
                    scores[m2.group(1)] = max(0, min(5, int(m2.group(2))))
                except ValueError:
                    pass
            mn = re.match(r"\s*notes\s*:\s*(.*)", line)
            if mn:
                notes = mn.group(1).strip()
        results[Path(img_path).name] = {"scores": scores, "notes": notes,
                                       "raw": text_out}
        print(Path(img_path).name, scores)
    Path(args.out).write_text(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
