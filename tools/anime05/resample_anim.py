"""ANIME-05 R3: temporal resampling of an aria_anim asset (slow-motion).

Pure Python (rig_math slerp), CPU-only, deterministic. Produces a new
versioned asset; the source anim is never modified.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "anime03"))

import rig_math as M  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", required=True)
    ap.add_argument("--factor", type=float, required=True)  # >1 = slower
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    src = json.loads(Path(args.anim).read_text())
    old = src["frames"]
    n_new = round((len(old) - 1) * args.factor) + 1
    new_frames = []
    for i in range(n_new):
        pos = i / args.factor
        a = min(int(pos), len(old) - 2)
        t = pos - a
        fa, fb = old[a], old[min(a + 1, len(old) - 1)]
        root = [fa["root"][k] + (fb["root"][k] - fa["root"][k]) * t
                for k in range(3)]
        bones = {b: M.slerp(fa["bones"][b], fb["bones"].get(b, fa["bones"][b]), t)
                 for b in fa["bones"]}
        new_frames.append({"root": root, "bones": bones})
    out = dict(src)
    out["id"] = src["id"] + f"-{args.factor}x"
    out["frames"] = new_frames
    out["provenance"] = {"source": f"temporal resample x{args.factor} of {src['id']}",
                         "license": "derived measurement"}
    p = Path(args.out)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out))
    print(f"RESAMPLE_DONE {len(old)} -> {len(new_frames)} sha="
          f"{hashlib.sha256(p.read_bytes()).hexdigest()[:12]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
