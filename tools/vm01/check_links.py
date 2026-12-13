"""Check local links in the VM-01 report and blind review."""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"


def main() -> int:
    for relative in ("reports/report.html", "review/review.html"):
        path = VM / relative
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
