"""Inspect an Unlimited-SVG output without executing model code.

Validates the raw SVG with the accepted VS-01 safe profile, records metrics,
and renders a preview only if validation passes. Raw output is preserved.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from video_harness.vector import render_svg, validate_svg_file


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--svg", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--preview", default=None)
    parser.add_argument("--size", type=int, default=512)
    args = parser.parse_args()
    svg = Path(args.svg).resolve()
    report = {
        "svg": str(svg),
        "bytes": svg.stat().st_size if svg.is_file() else 0,
        "validation": validate_svg_file(svg).model_dump(),
    }
    if report["validation"]["ok"] and args.preview:
        try:
            preview = render_svg(svg, Path(args.preview).resolve(),
                                 size=args.size)
            report["preview"] = str(preview)
        except Exception as exc:
            report["preview_error"] = f"{type(exc).__name__}: {exc}"
    Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n",
                                   encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["validation"]["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
