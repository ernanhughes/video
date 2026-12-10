"""VH-03 WP-L: candidate comparison sheet builder (deterministic software).

Composes candidate images + assessment captions into one contact sheet.
No model involvement: pure PIL compositing of retained artifacts.

Usage:
  python tools/vh03/make_sheet.py --set arena-bench001-v1 --arena arena --out <sheet.png>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw

CELL = 512
CAPTION_H = 90


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--arena", default="arena")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    candidate_set = json.loads(Path(args.arena, f"{args.set}.json").read_text(encoding="utf-8"))
    candidates = candidate_set["candidates"]
    assessments = candidate_set.get("assessments", {})
    ranking = {entry["candidate_id"]: (position, entry)
               for position, entry in enumerate(candidate_set.get("ranking", []), start=1)}
    cols = len(candidates)
    sheet = Image.new("RGB", (cols * CELL, CELL + CAPTION_H), (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    for index, candidate in enumerate(candidates):
        image = Image.open(candidate["artifact_path"]).convert("RGB").resize((CELL, CELL))
        sheet.paste(image, (index * CELL, 0))
        assessment = assessments.get(candidate["id"], {})
        rank = ranking.get(candidate["id"], (None, {}))[0]
        caption = (f"{candidate['id']} seed={candidate.get('seed')} "
                   f"pass={assessment.get('pass_rate')} rank={rank}")
        draw.text((index * CELL + 8, CELL + 8), caption[:72], fill=(255, 255, 255))
        verdicts = assessment.get("verdicts", [])
        fails = sum(1 for v in verdicts if v.get("verdict") == "FAIL")
        draw.text((index * CELL + 8, CELL + 44),
                  f"fails={fails}/{len(verdicts)} {candidate.get('technical_notes', '')[:60]}",
                  fill=(255, 200, 200) if fails else (200, 255, 200))
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)
    print(f"wrote {args.out} ({cols} candidates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
