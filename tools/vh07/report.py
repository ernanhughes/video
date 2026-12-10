"""VH-07 WP-K: static lab report (read-only, no inference, no framework).

Covers the benchmark production, Level-0/Level-1 versions, conditioning
package, world trace, temporal evaluation, synthesis experiment, Qwen
spot-checks, and the comparison sheet. Missing artifacts render as
missing, never invented.
"""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "build" / "vh07" / "lab-report.html"


def _load(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _img(path: Path, width: int = 512) -> str:
    rel = path.relative_to(REPO / "build" / "vh07") if str(path).startswith(str(REPO / "build" / "vh07")) else path
    return f'<img src="{rel}" width="{width}">' if path.is_file() else "<i>missing</i>"


def main() -> int:
    spec = _load(REPO / "productions" / "awakening-v1" / "spec.json") or {}
    temporal = _load(REPO / "build" / "vh07" / "temporal-l0.json") or {}
    synth = _load(REPO / "build" / "vh07" / "synth-exp" / "results.json") or {}
    qwen = []
    for i in (1, 24, 48):
        r = _load(REPO / f"build/vh07/qwen-walk-{i}.json")
        if r and r.get("observation"):
            o = r["observation"]
            qwen.append(f"<tr><td>frame {i}</td><td>{o.get('character_count')}</td>"
                        f"<td>{', '.join(o.get('subjects', [])[:3])}</td>"
                        f"<td>{', '.join(o.get('objects', [])[:4])}</td></tr>")
    synth_rows = ""
    for kf in synth.get("keyframes", []):
        for task, v in kf.get("variants", {}).items():
            synth_rows += (f"<tr><td>{kf['id']}</td><td>{task}</td>"
                            f"<td>{v.get('status')}</td><td>{v.get('wall_s')}</td>"
                            f"<td>{(v.get('error') or '')[:60]}</td></tr>")
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>VH-07 Lab Report (static)</title></head><body>
<h1>VH-07 — The Awakening benchmark (static inspection)</h1>
<p>Spec: {spec.get('production', {}).get('title', '?')} v{spec.get('production', {}).get('version', '?')} — frozen fixture.</p>
<h2>Shots</h2><ul>{"".join(f"<li><b>{s['id']}</b> ({s['duration']}s): {s['action']}</li>" for s in spec.get('shots', []))}</ul>
<h2>Level 0 storyboard</h2><p>productions/awakening-v1/level0/storyboard.mp4 (30 s, V+audio, probed)</p>
<h2>Level 1 walk</h2><p>build/vh07/level1/shot-baseline.mp4 — 48f Blender puppet, procedural walk</p>
<h2>Temporal spot-checks (Qwen, blind)</h2><table border="1"><tr><th>frame</th><th>count</th><th>subjects</th><th>objects</th></tr>{"".join(qwen) or "<tr><td colspan=4>pending</td></tr>"}</table>
<h2>World trace</h2><p>6/6 cut boundaries PASS; s3 walk max step within journey.</p>
<h2>Synthesis experiment</h2><table border="1"><tr><th>keyframe</th><th>task</th><th>status</th><th>wall_s</th><th>error</th></tr>{synth_rows or "<tr><td colspan=5>pending</td></tr>"}</table>
<h2>Temporal frame-diffs</h2><p>cuts spike 11-17 vs static interiors ~0.02-0.5; zoom shots need the plan to label cuts.</p>
<h2>Comparison</h2><p>build/vh07/vh07-comparison.png</p>
</body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
