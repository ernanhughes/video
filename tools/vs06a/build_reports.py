"""VS-06A reports, comparisons, blind review package and HTML."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1a"
CAND = PROD / "candidates"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
FONT_PATH = "C\\:/Windows/Fonts/arial.ttf"
TIMES = [13.0, 17.4, 23.5, 29.0]
CANDIDATES = ["v1-accepted", "v2-direction", "v3-performance",
              "v4-art", "v5-combined", "v6-model-directed"]
LABELS = {"v1-accepted": "V1 accepted VS-06",
          "v2-direction": "V2 direction",
          "v3-performance": "V3 performance",
          "v4-art": "V4 art / compositing",
          "v5-combined": "V5 combined",
          "v6-model-directed": "V6 model-directed"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def stills() -> dict:
    out = REPORTS / "stills"
    out.mkdir(parents=True, exist_ok=True)
    items = {}
    for name in CANDIDATES:
        film = CAND / name / "film.mp4" if name != "v1-accepted" else CAND / "v1-accepted.mp4"
        for t in TIMES:
            path = out / f"{name}-{t}.png"
            subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", str(film),
                            "-frames:v", "1", str(path), "-loglevel", "error"],
                           check=True)
            items[(name, t)] = path
    sheet = Image.new("RGB", (4 * 320, 6 * 208 + 50), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 12), "VS-06A candidates — same moments",
              fill=(232, 238, 244), font=font(20))
    for row, name in enumerate(CANDIDATES):
        for col, t in enumerate(TIMES):
            image = Image.open(items[(name, t)]).convert("RGB").resize(
                (304, 171), Image.LANCZOS)
            x = col * 320 + 8
            y = 48 + row * 208
            sheet.paste(image, (x, y))
            draw.text((x + 2, y + 174),
                      f"{LABELS[name]} @ {t:.1f}s",
                      fill=(188, 202, 214), font=font(12))
    path = REPORTS / "candidate-contact-sheet.png"
    sheet.save(path)
    return {"path": "reports/candidate-contact-sheet.png",
            "sha256": sha(path), "stills": len(items)}


def comparison(name: str, film: Path) -> dict:
    out = REPORTS / f"comparison-{name}.mp4"
    filters = (
        f"[0:v]scale=640:360,drawtext=fontfile='{FONT_PATH}':"
        f"text='{LABELS['v1-accepted']}':x=12:y=12:fontsize=18:fontcolor=white[a];"
        f"[1:v]scale=640:360,drawtext=fontfile='{FONT_PATH}':"
        f"text='{LABELS[name]}':x=12:y=12:fontsize=18:fontcolor=white[b];"
        "[a][b]hstack=shortest=1[out]")
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(CAND / "v1-accepted.mp4"), "-i", str(film),
         "-filter_complex", filters, "-map", "[out]", "-an", "-c:v",
         "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(out)],
        capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    return {"path": f"reports/comparison-{name}.mp4", "sha256": sha(out)}


def blind_package() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    mapping = list(CANDIDATES)
    random.Random(6061).shuffle(mapping)
    blind = {}
    for index, name in enumerate(mapping):
        code = f"Candidate {chr(65 + index)}"
        dest = REVIEW / f"candidate-{chr(65 + index)}.mp4"
        shutil.copy2(CAND / name / "film.mp4" if name != "v1-accepted"
                     else CAND / "v1-accepted.mp4", dest)
        blind[code] = {"path": f"candidate-{chr(65 + index)}.mp4",
                       "sha256": sha(dest)}
    (REVIEW / "blind-map.json").write_text(json.dumps({
        "note": "mapping retained separately from the review page",
        "mapping": {code: {"candidate": mapping[i]}
                    for i, code in enumerate(blind)},
    }, indent=2) + "\n", encoding="utf-8")
    cards = "\n".join(
        f"<section><h2>{code}</h2><video controls src=\"{item['path']}\"></video>"
        f"<p>Approx. 30 s · 1280×720 · 30 fps</p></section>"
        for code, item in blind.items())
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Awakening blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.5 Segoe UI,Arial;margin:0}}
main{{max-width:1180px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:28px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
h1,h2{{font-weight:600}}ol{{line-height:1.8}}.meta{{color:#8fa6b8}}
</style></head><body><main>
<h1>The Awakening — blind candidate review</h1>
<p class="meta">Candidate identities are randomised. Do not read the
<code>blind-map.json</code> file before scoring. This page contains no intended
emotion or component labels.</p>
{cards}
<h2>Questions</h2>
<ol>
<li>Could you follow what happened? What happened?</li>
<li>Were the two characters distinguishable? Which was which?</li>
<li>Was dialogue clear and correctly attributed?</li>
<li>Did the performances differ? How?</li>
<li>Did the terminal interaction make sense?</li>
<li>Which candidate looked most visually attractive?</li>
<li>Which candidate had the best pacing?</li>
<li>Which candidate would you choose overall?</li>
<li>What distracted you most?</li>
</ol>
<p class="meta">No observer responses are recorded in this repository yet.
Human assessment status: NOT_EVALUATED.</p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "candidates": len(blind), "status": "NOT_EVALUATED"}


def build_html(candidates: dict, contact: dict, comparisons: dict,
               closure: dict, blind: dict) -> dict:
    rows = ""
    for name in CANDIDATES:
        info = (candidates["v1"] if name == "v1-accepted"
                else candidates[{"v2-direction": "v2_direction",
                                 "v3-performance": "v3_performance",
                                 "v4-art": "v4_art",
                                 "v5-combined": "v5_combined",
                                 "v6-model-directed": "v6_model"}[name]])
        path = ("../candidates/v1-accepted.mp4" if name == "v1-accepted"
                else f"../candidates/{name}/film.mp4")
        rows += (f"<tr><td>{LABELS[name]}</td><td><a href=\"{path}\">{path}</a></td>"
                 f"<td>{info.get('bytes', '')}</td><td><code>{info['sha256'][:16]}…</code></td></tr>")
    videos = "\n".join(
        f"<section><h2>{LABELS[name]}</h2>"
        f"<video controls src=\"{'../candidates/v1-accepted.mp4' if name == 'v1-accepted' else f'../candidates/{name}/film.mp4'}\"></video></section>"
        for name in CANDIDATES)
    comparisons_html = "\n".join(
        f"<p><a href=\"{item['path'].replace('reports/', '')}\">"
        f"{item['path'].replace('reports/', '')}</a></p>"
        for item in comparisons.values())
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>The Awakening — VS-06A candidates</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2{{font-weight:600}}
video{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}section{{margin:28px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
</style></head><body><main>
<h1>The Awakening — VS-06A production-quality candidates</h1>
<p class="meta">Same frozen narrative, actors, environment, dialogue and
terminal causality. Candidate differences are isolated and documented. No
global quality score is claimed.</p>
<table><tr><th>Candidate</th><th>Film</th><th>Bytes</th><th>SHA-256</th></tr>
{rows}</table>
<p><a href="candidate-contact-sheet.png">contact sheet</a> ·
<a href="../defects.json">defect ledger</a> ·
<a href="../director/closure.json">director closure</a> ·
<a href="../candidates.json">candidate manifest</a> ·
<a href="../review/review.html">blind review package</a></p>
<h2>Playable candidates</h2>{videos}
<h2>Matched comparison videos</h2>{comparisons_html}
<p class="meta">Direction/performance/art comparisons reuse the accepted audio
and 30 s timeline. The model cut shifts internal pauses and is compared with
that caveat.</p>
<h2>Director closure</h2>
<p>Retained model: <code>{closure['model']}</code>. Status:
<strong>{closure['status']}</strong>. Typed action coverage:
<strong>{closure['typed_action_coverage']['resolved']}/{closure['typed_action_coverage']['actions']}</strong>.
Motion-without-action warnings: <strong>{len(closure['warnings'])}</strong>.
V6 is a complete model-directed film; typed actions, cameras, recipes and
pauses are executed, with authored substitutions recorded.</p>
<h2>Blind review</h2>
<p>Status: <strong>{blind['status']}</strong>. Package:
<a href="../{blind['path']}">{blind['path']}</a>. No human responses have been
fabricated.</p>
<h2>Known limits</h2>
<ul><li>V2/V4/V5 use 2D crops from the accepted compositions; close-ups are
soft compared with a native high-resolution render.</li>
<li>V5 combines direction and art on the performance footage; it does not
include the model cut.</li>
<li>Art candidate is a grade/compositing pass, not new drawn character
artwork.</li>
<li>No candidate claims physical contact, natural gait or lip-sync.</li>
<li>Human preference, emotional perception and cinematic quality are
NOT_EVALUATED.</li></ul>
<p class="meta">VS-07 and VH-10 were not started.</p>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "reports/report.html", "sha256": sha(path)}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    candidates = json.loads((PROD / "candidates.json").read_text(
        encoding="utf-8"))
    closure = json.loads((PROD / "director" / "closure.json").read_text(
        encoding="utf-8"))
    contact = stills()
    comparisons = {}
    for name in CANDIDATES[1:]:
        comparisons[name] = comparison(
            name, CAND / name / "film.mp4")
    blind = blind_package()
    html = build_html(candidates, contact, comparisons, closure, blind)
    report = {"schema_version": "vs-06a-reports/0.1",
              "contact_sheet": contact, "comparisons": comparisons,
              "blind": blind, "html": html}
    (REPORTS / "reports.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
