"""Check local links in the VP-01 HTML report and blind review."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"


def main() -> int:
    for relative in ("reports/report.html", "review/review.html"):
        path = PROD / relative
        text = path.read_text(encoding="utf-8")
        missing = []
        for match in re.finditer(r'(?:src|href)="([^"]+)"', text):
            target = match.group(1)
            if target.startswith(("http://", "https://", "#")):
                continue
            if not (path.parent / target).resolve().exists():
                missing.append(target)
        print(relative, "missing:", missing)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
