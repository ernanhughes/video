"""VS-08 report: original vs corrected film, findings, benchmark and model diagnosis."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v2"
ORIG = REPO / "productions" / "awakening-hybrid-v1" / "film.mp4"
CORR = PROD / "film-corrected.mp4"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
FONT = "C\\:/Windows/Fonts/arial.ttf"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def frame(film: Path, t: float, dest: Path):
    subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", str(film),
                    "-frames:v", "1", str(dest), "-loglevel", "error"],
                   check=True)
    return Image.open(dest).convert("RGB")


def contact() -> dict:
    stills = REPORTS / "stills"
    stills.mkdir(parents=True, exist_ok=True)
    pairs = [(13.0, "close-up"), (22.5, "shadow/retreat")]
    sheet = Image.new("RGB", (2 * 640, 2 * 390), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    draw.text((12, 8), "Original H4 (left) vs corrected (right)",
              fill=(232, 238, 244), font=font(18))
    for row, (t, label) in enumerate(pairs):
        a = frame(ORIG, t, stills / f"orig-{t}.png")
        b = frame(CORR, t, stills / f"corr-{t}.png")
        for col, image in enumerate((a, b)):
            image = image.resize((620, 349), Image.LANCZOS)
            x = col * 640 + 10
            y = 36 + row * 390
            sheet.paste(image, (x, y))
        draw.text((10, 36 + row * 390 - 20), label,
                  fill=(190, 204, 216), font=font(14))
    path = REPORTS / "before-after.png"
    sheet.save(path)
    return {"path": "reports/before-after.png", "sha256": sha(path)}


def comparison() -> dict:
    out = REPORTS / "comparison-h4-vs-corrected.mp4"
    filters = (
        f"[0:v]scale=640:360,drawtext=fontfile='{FONT}':"
        "text='H4 original':x=12:y=12:fontsize=18:fontcolor=white[a];"
        f"[1:v]scale=640:360,drawtext=fontfile='{FONT}':"
        "text='VS-08 corrected':x=12:y=12:fontsize=18:fontcolor=white[b];"
        "[a][b]hstack=shortest=1[out]")
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(ORIG), "-i", str(CORR),
         "-filter_complex", filters, "-map", "[out]", "-an", "-c:v",
         "libx264", "-pix_fmt", "yuv420p", "-crf", "20", str(out)],
        capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    return {"path": "reports/comparison-h4-vs-corrected.mp4", "sha256": sha(out)}


def blind() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    mapping = {"Candidate A": ORIG, "Candidate B": CORR}
    order = list(mapping.items())
    random.Random(8081).shuffle(order)
    cards = []
    map_out = {}
    for index, (label, source) in enumerate(order):
        code = f"Candidate {chr(65 + index)}"
        dest = REVIEW / f"candidate-{chr(65 + index)}.mp4"
        shutil.copy2(source, dest)
        map_out[code] = {"source": label, "sha256": sha(dest)}
        cards.append(f"<section><h2>{code}</h2>"
                     f"<video controls src=\"{dest.name}\"></video></section>")
    (REVIEW / "blind-map.json").write_text(json.dumps(
        {"mapping": map_out, "note": "do not read before scoring"},
        indent=2) + "\n", encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VS-08 blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.5 Segoe UI,Arial;margin:0}}
main{{max-width:1100px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:16px}}
</style></head><body><main>
<h1>The Awakening — original vs corrected</h1>
<p>Candidate identities are randomised. Do not read blind-map.json before
scoring. Both are complete 30 s films.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>Which film is more visually integrated?</li>
<li>Did the corrected film preserve character identity and dialogue?</li>
<li>Did the shadow/occlusion changes distract or help?</li>
<li>Which would you choose overall?</li>
</ol>
<p>Human assessment: NOT_EVALUATED.</p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED"}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    findings = json.loads((PROD / "diagnostics" / "findings.json").read_text(
        encoding="utf-8"))
    results = json.loads((PROD / "diagnostics" / "results.json").read_text(
        encoding="utf-8"))
    model = json.loads((PROD / "model-diagnosis" / "result.json").read_text(
        encoding="utf-8"))
    corrections = json.loads((PROD / "corrections.json").read_text(
        encoding="utf-8"))
    protected = json.loads((PROD / "protected-checks.json").read_text(
        encoding="utf-8"))
    before = contact()
    comp = comparison()
    blind_pkg = blind()
    rows = "".join(
        f"<tr><td>{item['id']}</td><td>{item['shot']}</td>"
        f"<td>{item['symptom']}</td><td>{item['component']}</td>"
        f"<td>{item['lifecycle']}</td></tr>"
        for item in findings["findings"])
    correction_rows = "".join(
        f"<tr><td>{key}</td><td>{value.get('finding','')}</td>"
        f"<td>{value['status']}</td>"
        f"<td>{value.get('operation', value.get('reason',''))}</td></tr>"
        for key, value in corrections["corrections"].items())
    diag_rows = "".join(
        f"<tr><td>{item['id']}</td><td>{item.get('likely_component')}</td>"
        f"<td>{item.get('expected_component')}</td>"
        f"<td>{item.get('correct')}</td>"
        f"<td>{item.get('uncertainty')}</td></tr>"
        for item in model.get("diagnoses", []))
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VS-08 diagnosis and correction</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
</style></head><body><main>
<h1>The Awakening — VS-08 diagnosis and bounded correction</h1>
<p class="meta">Original H4 retained; corrected candidate selected from
corrections B/C. Correction A and a shoulder-cap attempt were rejected. No
human preference is fabricated.</p>
<h2>Original vs corrected</h2>
<video controls src="comparison-h4-vs-corrected.mp4"></video>
<p><a href="../film-corrected.mp4">corrected film</a> ·
<a href="../../awakening-hybrid-v1/film.mp4">original H4</a></p>
<img src="before-after.png" alt="before after">
<h2>Findings</h2>
<table><tr><th>ID</th><th>Shot</th><th>Symptom</th><th>Component</th>
<th>Lifecycle</th></tr>{rows}</table>
<h2>Corrections</h2>
<table><tr><th>ID</th><th>Finding</th><th>Status</th><th>Operation</th></tr>
{correction_rows}</table>
<p><a href="../corrections.json">corrections.json</a> ·
<a href="../protected-checks.json">protected checks</a></p>
<h2>Diagnostic benchmark</h2>
<p>Held-out synthetic: precision <strong>{results['heldout']['precision']}</strong>,
recall <strong>{results['heldout']['recall']}</strong>,
confusion <code>{results['heldout']['confusion']}</code>.
Clean controls included; small authored sample.</p>
<p><a href="../diagnostics/results.json">results</a> ·
<a href="../diagnostics/benchmark.json">benchmark</a> ·
negative correction:
<code>{results['negative_correction']['verdict']}</code></p>
<h2>Model-assisted diagnosis</h2>
<p>Model: <code>{model.get('model_execution', {}).get('model', 'unknown')}</code>.
Status: <strong>{model['status']}</strong>; primary component accuracy
<strong>{model.get('component_accuracy')}</strong>.
Strict primary attribution is reported; alternatives are not counted as
success.</p>
<table><tr><th>ID</th><th>Model component</th><th>Expected</th>
<th>Correct</th><th>Uncertainty</th></tr>{diag_rows}</table>
<p><a href="../model-diagnosis/result.json">model result</a> ·
<a href="../model-diagnosis/worker-stdout.txt">raw response</a></p>
<h2>Blind package</h2>
<p>Status: <strong>{blind_pkg['status']}</strong>.
<a href="../{blind_pkg['path']}">review</a></p>
<h2>Known limits</h2>
<ul>
<li>Findings are authored from actual inspection; the benchmark is synthetic
and small.</li>
<li>Correction A remains a precise limitation: no reverse contact stepping.</li>
<li>Shoulder-cap correction was rejected as a new artifact.</li>
<li>Model diagnosis was partial (1/3 strict primary; S1/S2 named plausible
alternatives but wrong primary).</li>
<li>No human observer.</li>
<li>Clean rebuild starts from retained Blender plates, not a Blender rerender.</li>
</ul>
<p class="meta">VS-09, VS-10 and VH-10 were not started.</p>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    report = {"schema_version": "vs-08-reports/0.1",
              "before_after": before, "comparison": comp,
              "blind": blind_pkg,
              "html": {"path": "reports/report.html", "sha256": sha(path)}}
    (REPORTS / "reports.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
