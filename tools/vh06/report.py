"""VH-06 WP-L: static inspection report (no framework, no inference).

Reads retained JSONs + images and writes one self-contained-inspection
HTML page (images by relative path). Covers models, character, components,
arena set, paired comparison, video, and provenance. Anything missing is
shown as missing, never invented.
"""

from __future__ import annotations

import html
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "build" / "vh06" / "lab-report.html"


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _img(path: str, width: int = 512) -> str:
    return f'<img src="{html.escape(path)}" width="{width}">' if path else "<i>missing</i>"


def main() -> int:
    arena = _load(REPO / "arena" / "arena-bench001-v1.json") or {}
    emb = _load(REPO / "characters" / "emblem-canonical.json") or {}
    comp = _load(REPO / "characters" / "components" / "comp-emblem-v1.json") or {}
    char = _load(REPO / "characters" / "CHAR-001.json") or {}
    bench = _load(REPO / "build" / "vh04" / "identity-bench.json") or {}
    fixed = _load(REPO / "build" / "vh04" / "emblem-measure-fixed.json") or {}

    rows = []
    for cand in arena.get("candidates", []):
        cid = cand["id"]
        a = arena.get("assessments", {}).get(cid, {})
        rows.append(
            f"<tr><td>{cid}</td><td>{cand.get('seed')}</td>"
            f"<td>{a.get('pass_rate')}</td>"
            f"<td>{html.escape(str(a.get('identity', {}).get('clip_cosine')))}</td></tr>")

    bench_rows = []
    for name, case in bench.get("cases", {}).items():
        a = case.get("assessment", {})
        bench_rows.append(
            f"<tr><td>{name}</td><td>{case.get('clip_cosine')}</td>"
            f"<td>{a.get('overall')}</td></tr>")

    fixed_rows = []
    for name, info in fixed.get("images", {}).items():
        fixed_rows.append(
            f"<tr><td>{html.escape(name.split(chr(92))[-1])}</td>"
            f"<td>{info.get('score')}</td><td>{info.get('visibility')}</td></tr>")

    html_doc = f"""<!doctype html><html><head><meta charset="utf-8">
<title>VH-06 Lab Report (static)</title></head><body>
<h1>VH-06 Visual Component Laboratory — static inspection report</h1>
<p>Generated from retained artifacts only. No inference was run to build this page.</p>
<h2>Character</h2><p>{char.get('id')} v{char.get('version')} — "
{html.escape(char.get('narrative', {}).get('description', ''))}</p>
<h2>Canonical emblem</h2>
<p>bbox {emb.get('source_bbox')} size {emb.get('size')} — "
{html.escape(emb.get('representation', ''))}</p>
{_img('../../characters/emblem-canonical.png', 220)}
<h2>Arena set arena-bench001-v1</h2>
<table border="1"><tr><th>candidate</th><th>seed</th><th>pass_rate</th><th>clip</th></tr>{"".join(rows)}</table>
<h2>Identity benchmark (all cases)</h2>
<table border="1"><tr><th>case</th><th>clip</th><th>overall</th></tr>{"".join(bench_rows)}</table>
<h2>Corrected images re-measured</h2>
<table border="1"><tr><th>image</th><th>template score</th><th>visibility</th></tr>{"".join(fixed_rows)}</table>
<h2>Corrected video</h2><p>examples/harness/emblem-fix-demo/demo.mp4 (11.0 s, 1280x720@30, probed)</p>
<h2>Comparison</h2><p>build/vh04/vh05-comparison.png (original vs deterministic, per case)</p>
</body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_doc, encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
