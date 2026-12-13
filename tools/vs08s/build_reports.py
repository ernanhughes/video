"""VS-08S synthesis report and blind package."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-synthesis-v1"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
S0 = REPO / "productions" / "awakening-hybrid-v2" / "film-corrected.mp4"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blind() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    items = [("S0 corrected deterministic", S0),
             ("S2 generated environment shot",
              PROD / "candidates" / "s2-generated-s1" / "film.mp4")]
    random.Random(9091).shuffle(items)
    cards = []
    mapping = {}
    for index, (label, path) in enumerate(items):
        code = f"Candidate {chr(65 + index)}"
        dest = REVIEW / f"candidate-{chr(65 + index)}.mp4"
        shutil.copy2(path, dest)
        mapping[code] = {"source": label, "sha256": sha(dest)}
        cards.append(f"<section><h2>{code}</h2>"
                     f"<video controls src=\"{dest.name}\"></video></section>")
    (REVIEW / "blind-map.json").write_text(json.dumps(
        {"mapping": mapping, "note": "do not read before scoring"},
        indent=2) + "\n", encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VS-08S synthesis blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.5 Segoe UI,Arial;margin:0}}
main{{max-width:1100px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:16px}}
</style></head><body><main>
<h1>Hybrid vs generated-environment shot</h1>
<p>Candidate identities are randomised. Durations differ (30 s vs 3 s); this
is a synthesis probe, not a matched complete-film comparison.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>Does the environment preserve the doorway, terminal and ground relationships?</li>
<li>Does the actor feel integrated with the environment?</li>
<li>Which candidate is more usable as a persistent production asset?</li>
</ol>
<p>Human assessment: NOT_EVALUATED.</p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED"}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    synthesis = json.loads((PROD / "synthesis.json").read_text(encoding="utf-8"))
    grounded = json.loads((PROD / "grounded-diagnosis" /
                           "result-parsed.json").read_text(encoding="utf-8"))
    maintenance = json.loads((PROD / "diagnostics" /
                              "maintenance.json").read_text(encoding="utf-8"))
    blind_pkg = blind()
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VS-08S artistic synthesis and grounded diagnosis</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
</style></head><body><main>
<h1>The Awakening — VS-08S selective synthesis</h1>
<p class="meta">Two actual Jeveration generations were evaluated. Both were
rejected for production. The deterministic corrected film remains selected.</p>
<h2>Selected production (S0 fallback)</h2>
<video controls src="../../awakening-hybrid-v2/film-corrected.mp4"></video>
<p><a href="../../awakening-hybrid-v2/film-corrected.mp4">film-corrected.mp4</a>
· SHA-256 <code>{synthesis['s0']['sha256'][:24]}…</code></p>
<h2>S2 — depth-conditioned environment</h2>
<img src="s2-integration-comparison.png" alt="S2 integration">
<p>512×512 depth-conditioned generation. <strong>REJECTED</strong>:
doorway closed, terminal geometry/text lost, low resolution, no geometry-backed
depth correspondence.</p>
<p><a href="../assets/generated/s2-depth-lab.png">raw output</a> ·
<a href="../candidates/s2-generated-s1/film.mp4">3 s integration probe</a></p>
<h2>S4 — complete-frame anime probe</h2>
<img src="s4-keyframe-comparison.png" alt="S4 comparison">
<p><strong>REJECTED</strong>: Maya identity changed, Theo cropped, terminal text
destroyed, composition not preserved. Keyframe only; no temporal claim.</p>
<p><a href="../assets/generated/s4-anime-keyframe.png">raw output</a></p>
<h2>Grounded diagnosis comparison</h2>
<p>Original general prompt: strict primary <strong>1/3</strong>. Grounded
capability prompt: strict primary <strong>{grounded['strict_accuracy']}</strong>
after documented delimiter repair; raw JSON was invalid. Unsupported
mechanisms proposed: <strong>{grounded['unsupported_mechanism_count']}</strong>.
Coordinates/shot references fixed.</p>
<p><a href="../grounded-diagnosis/result-parsed.json">parsed result</a> ·
<a href="../grounded-diagnosis/result.json">raw result</a></p>
<h2>Maintenance</h2>
<p>Finding/correction lifecycles separated; shadow coordinate discrepancy and
s4/s6 shot reference investigated; multi-finding H-09 evaluated.</p>
<p><a href="../diagnostics/maintenance.json">maintenance.json</a></p>
<h2>Blind package</h2>
<p>Status <strong>{blind_pkg['status']}</strong>:
<a href="../{blind_pkg['path']}">review</a>.</p>
<h2>Known limits</h2>
<ul>
<li>Only two Jeveration attempts; S1/S3 were not executed after S2 failed
geometry and S4 damaged protected information.</li>
<li>No visual observation model was run.</li>
<li>Grounded diagnosis raw JSON was malformed; delimiter repair is disclosed.</li>
<li>No synthesized asset qualified for the complete film.</li>
<li>Human preference and artistic quality are NOT_EVALUATED.</li>
</ul>
<p class="meta">VS-09, VS-10 and VH-10 were not started.</p>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    report = {"schema_version": "vs-08s-reports/0.1",
              "blind": blind_pkg,
              "html": {"path": "reports/report.html", "sha256": sha(path)},
              "synthesis": synthesis,
              "grounded_diagnosis": grounded,
              "maintenance": maintenance}
    (REPORTS / "reports.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps({"html": report["html"], "blind": blind_pkg}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
