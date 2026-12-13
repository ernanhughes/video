import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path("tools/vs06a").resolve()))
import build_candidates as bc

CAND = bc.CAND
v2 = bc.build_direction("v2-direction", bc.VS06 / "film.mp4", bc.VS06 / "shots",
                        CAND / "v2-direction" / "film.mp4", grade=False)
v4 = bc.build_art(bc.VS06 / "film.mp4", CAND / "v4-art" / "film.mp4")
v5 = bc.build_direction("v5-combined", CAND / "v3-performance" / "film.mp4",
                        CAND / "v3-performance" / "shots",
                        CAND / "v5-combined" / "film.mp4", grade=True)
report = json.loads((bc.PROD / "candidates.json").read_text(encoding="utf-8"))
report.update({"v2_direction": v2, "v4_art": v4, "v5_combined": v5})
(bc.PROD / "candidates.json").write_text(json.dumps(report, indent=2) + "\n",
                                         encoding="utf-8")
print(json.dumps(report, indent=2))
