"""Run evaluator suite over ANIME-05 footage (labelled cases), ANIME-06."""
import sys
from pathlib import Path

sys.path.insert(0, "src")
from video_runtime.evaluators import evaluate

CASES = [
    # label, source, mattes, framing_mode
    ("good: B1-S1 establish (full body)",
     ".tools/anime05/b1mw1/shot_b1m_w1.mp4",
     ".tools/anime05/b1mw1/frames", "full_body"),
    ("good: R2 push-in (full body)",
     ".tools/anime05/b-r2w1/shot-b1r2-w1.mp4",
     ".tools/anime05/b-r2w1/frames", "full_body"),
    ("good: R1 winter (full body)",
     ".tools/anime05/b-r1w1/shot-b1r1-w1.mp4",
     ".tools/anime05/b-r1w1/frames", "full_body"),
    ("good: R7 blue rug (full body)",
     ".tools/anime05/b-r7rug/shot-b1r7-bluerug.mp4",
     ".tools/anime05/b-r7rug/frames", "full_body"),
    ("defect: B1-S2 head cropped on a full-body-intent shot",
     ".tools/anime05/b1mw2/shot_b1m_w2.mp4",
     ".tools/anime05/b1mw2/frames", "full_body"),
    ("neutral: B1-S3 closeup (declared partial)",
     ".tools/anime05/b1mw3/shot_b1m_w3.mp4",
     ".tools/anime05/b1mw3/frames", "partial"),
    ("defect: A-S1 direct-gen (no cafe, no Aria)",
     ".tools/anime05/a-s1/shot-a-s1.mp4", None, "full_body"),
    ("defect: C1-S2 interaction lost (cup static)",
     ".tools/anime05/c-s2/shot-c-s2.mp4",
     ".tools/anime05/c_in/s2m", "full_body"),
]

TOT = {}
for label, src, matte, mode in CASES:
    print("==", label)
    results = evaluate(Path(src), matte_dir=Path(matte) if matte else None,
                       framing_mode=mode)
    for r in results:
        print(f"   {r.check:24s} {r.status.value:12s} "
              f"val={r.value} | {r.detail[:56]}")
        TOT.setdefault(r.check, {}).setdefault(r.status.value, 0)
        TOT[r.check][r.status.value] += 1

print("\n== summary (per check: pass/fail/not_eval)")
for k, v in sorted(TOT.items()):
    print("  ", k, v)
