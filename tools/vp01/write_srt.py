"""Write an SRT from the VP-01 timeline."""

from __future__ import annotations

import json
from pathlib import Path

PROD = Path(__file__).resolve().parents[2] / "productions" / "vp-01"


def ts(value: float) -> str:
    hours = int(value // 3600)
    minutes = int((value % 3600) // 60)
    seconds = int(value % 60)
    millis = int(round((value - int(value)) * 1000))
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def main() -> int:
    timeline = json.loads((PROD / "timeline.json").read_text(encoding="utf-8"))
    blocks = []
    for index, line in enumerate(timeline["dialogue"], 1):
        blocks.extend([
            str(index),
            f"{ts(line['start_s'])} --> {ts(line['end_s'])}",
            f"{line['speaker'].upper()}: {line['text']}",
            "",
        ])
    path = PROD / "reports" / "dialogue.srt"
    path.write_text("\n".join(blocks), encoding="utf-8")
    print(f"wrote {path} ({len(timeline['dialogue'])} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
