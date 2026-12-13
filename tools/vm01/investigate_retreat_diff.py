"""Investigate the retreat rebuild difference: source frames vs encoding."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
OUT = VM / "reports" / "retreat-source"
sys.path.insert(0, str(REPO / "tools" / "vm01"))
import build_retreat as br  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    maya, theo, terminals, _large, dialogue, bg, mask = br.bh.load_all()
    times = (0.2, 0.5, 0.9, 2.0)
    rows = []
    for run in ("a", "b"):
        for t in times:
            path = OUT / f"{run}-{t:.1f}.png"
            br.render_frame(t, maya, theo, terminals, bg, mask,
                            dialogue).save(path)
    for t in times:
        a = OUT / f"a-{t:.1f}.png"
        b = OUT / f"b-{t:.1f}.png"
        rows.append({"t": t, "a_sha256": sha(a), "b_sha256": sha(b),
                     "identical": sha(a) == sha(b)})
    record = {
        "schema_version": "vm-01-retreat-diff/0.1",
        "source_frames": rows,
        "all_source_frames_identical": all(row["identical"] for row in rows),
        "conclusion": ("encoder/container difference" if all(
            row["identical"] for row in rows) else
            "source-frame nondeterminism; investigate pose/render state"),
        "clip_comparison": {
            "pass1": "candidates/retreat-pass1/revised.mp4",
            "current": "clips/awakening-retreat-revised.mp4",
            "ssim_all": 0.998401,
            "audio_pcm_identical": True,
            "byte_identical": False,
        },
    }
    (VM / "retreat-diff.json").write_text(json.dumps(record, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps({"all_source_frames_identical":
                      record["all_source_frames_identical"],
                      "conclusion": record["conclusion"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
