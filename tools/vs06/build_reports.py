"""VS-06: contact sheet, matched comparisons and inspectable HTML report."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1"
REPORTS = PROD / "reports"
STILLS = REPORTS / "stills"
VS04 = REPO / "examples" / "harness" / "vector-actor" / "film.mp4"
VS05 = REPO / "examples" / "harness" / "vector-actor" / "v2" / "film.mp4"
ORIGINAL = REPO / "productions" / "awakening-v1" / "v2" / "film-v2.mp4"
ORIGINAL_PANEL = REPO / "productions" / "awakening-v1" / "level0" / "assets" / "s4.png"
FONT_PATH = "C\\:/Windows/Fonts/arial.ttf"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def build_contact_sheet() -> dict:
    shots = []
    for index in range(1, 8):
        for key in (1, 2):
            path = STILLS / f"shot-{index}-{key}.png"
            if not path.exists():
                raise SystemExit(f"missing still {path}")
            shots.append({
                "shot": f"s{index}",
                "path": f"reports/stills/shot-{index}-{key}.png",
                "image": path,
            })
    sheet = Image.new("RGB", (4 * 320, 4 * 208 + 54), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 12), "THE AWAKENING — VS-06 vector production stills",
              fill=(232, 238, 244), font=font(20))
    for index, item in enumerate(shots):
        image = Image.open(item["image"]).convert("RGB").resize(
            (300, 169), Image.LANCZOS)
        x = 10 + (index % 4) * 320
        y = 48 + (index // 4) * 208
        sheet.paste(image, (x, y))
        draw.text((x + 2, y + 174), item["shot"], fill=(180, 196, 208),
                  font=font(14))
    path = REPORTS / "contact-sheet.png"
    sheet.save(path)
    return {"path": "reports/contact-sheet.png", "sha256": sha(path),
            "stills": len(shots)}


def build_still_comparison() -> dict:
    panels = [
        ("VS-04 actor", VS04, 7.5),
        ("VS-05 actor / contact", VS05, 7.5),
        ("VS-06 two-actor film", PROD / "film.mp4", 13.0),
    ]
    canvas = Image.new("RGB", (3 * 640, 390), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    for index, (label, source, seconds) in enumerate(panels):
        frame = REPORTS / f"vector-compare-{index + 1}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i", str(source),
                        "-frames:v", "1", str(frame), "-loglevel", "error"],
                       check=True)
        image = Image.open(frame).convert("RGB").resize((620, 349),
                                                        Image.LANCZOS)
        x = index * 640 + 10
        canvas.paste(image, (x, 34))
        draw.text((x, 8), label, fill=(232, 238, 244), font=font(18))
    path = REPORTS / "comparison-vector-actors.png"
    canvas.save(path)
    return {"path": "reports/comparison-vector-actors.png", "sha256": sha(path)}


def ffmpeg_comparison(output: Path, inputs: list[tuple[str, Path, float]],
                      height: int = 240) -> None:
    args = ["ffmpeg", "-y"]
    for label, path, seconds in inputs:
        args += ["-t", str(seconds), "-i", str(path)]
    width = int(height * 16 / 9)
    filters = []
    for index, (label, _path, _seconds) in enumerate(inputs):
        filters.append(
            f"[{index}:v]scale={width}:{height},"
            f"drawtext=fontfile='{FONT_PATH}':text='{label}':"
            f"x=12:y=12:fontsize=18:fontcolor=white[v{index}]")
    labels = "".join(f"[v{index}]" for index in range(len(inputs)))
    filters.append(f"{labels}hstack=inputs={len(inputs)}[out]")
    args += ["-filter_complex", ";".join(filters), "-map", "[out]",
             "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
             str(output)]
    process = subprocess.run(args, capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])


def build_comparisons() -> dict:
    matched = REPORTS / "comparison-original-vs-vs06.mp4"
    ffmpeg_comparison(matched, [
        ("Original Awakening (storyboard film)", ORIGINAL, 30.0),
        ("VS-06 vector production", PROD / "film.mp4", 30.0),
    ], height=360)
    vector = REPORTS / "comparison-vector.mp4"
    ffmpeg_comparison(vector, [
        ("VS-04", VS04, 12.0),
        ("VS-05", VS05, 12.0),
        ("VS-06 first 12 s", PROD / "film.mp4", 12.0),
    ], height=240)
    return {"matched": {"path": "reports/comparison-original-vs-vs06.mp4",
                        "sha256": sha(matched)},
            "vector": {"path": "reports/comparison-vector.mp4",
                       "sha256": sha(vector)}}


def build_html(manifest: dict, contact: dict, stills: dict,
               comparisons: dict) -> dict:
    rows = "".join(
        f"<tr><td>{line['speaker'].upper()}</td><td>{line['text']}</td>"
        f"<td>{line['start_global']:.2f}s</td>"
        f"<td>{line['duration']:.2f}s</td></tr>"
        for line in manifest["dialogue"])
    shots = "".join(
        f"<tr><td>{shot['id']}</td><td>{shot['name']}</td>"
        f"<td>{shot['duration']:.1f}s</td><td>{shot['camera']}</td>"
        f"<td>{len(shot['lines'])} line(s)</td></tr>"
        for shot in manifest["shots"])
    recipes = "".join(
        f"<tr><td>{item['id']}</td><td>{item['intended_emotion']}</td>"
        f"<td>{', '.join(item['observable'])}</td></tr>"
        for item in manifest["performance"]["recipes"]["recipes"])
    director_path = PROD / "director" / "result.json"
    director = (json.loads(director_path.read_text(encoding="utf-8"))
                if director_path.exists() else {"status": "NOT_RUN"})
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>The Awakening — VS-06 vector production</title>
<style>
body {{ margin:0; background:#0c1118; color:#dce6ef;
       font:16px/1.55 Segoe UI, Arial, sans-serif; }}
main {{ max-width:1180px; margin:0 auto; padding:32px; }}
h1,h2 {{ font-weight:600; letter-spacing:.02em; }}
h2 {{ margin-top:38px; border-bottom:1px solid #263748; padding-bottom:8px; }}
a {{ color:#7dd3c7; }}
video,img {{ max-width:100%; border:1px solid #263748; background:#000; }}
table {{ width:100%; border-collapse:collapse; margin:12px 0; }}
th,td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #1b2836;
         vertical-align:top; }}
th {{ color:#8fa6b8; font-weight:600; }}
.meta {{ color:#8fa6b8; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; }}
code {{ color:#f2c14e; }}
</style></head><body><main>
<h1>The Awakening — VS-06 vector production</h1>
<p class="meta">Two persistent vector actors, a fixed laboratory, retained
dialogue, autonomous terminal states and a 30-second canonical
<code>VideoProject</code>. This report links the inspectable production; it is
not an independent artistic rating.</p>

<video controls src="../film.mp4"></video>
<p><a href="../film.mp4">film.mp4</a> · {manifest['film']['probe']['format']['duration']}s ·
{manifest['film']['size_bytes']} bytes · SHA-256
<code>{manifest['film']['sha256']}</code></p>

<h2>Shots and dialogue</h2>
<table><tr><th>Shot</th><th>Name</th><th>Duration</th><th>Camera</th>
<th>Dialogue</th></tr>{shots}</table>
<table><tr><th>Speaker</th><th>Line</th><th>Start</th><th>Duration</th></tr>
{rows}</table>

<h2>Contact sheet</h2>
<img src="contact-sheet.png" alt="VS-06 contact sheet">
<p><a href="contact-sheet.png">contact-sheet.png</a></p>

<h2>Comparisons</h2>
<div class="grid">
<div><h3>Vector actors</h3><img src="comparison-vector-actors.png">
<p><a href="comparison-vector-actors.png">vector actor comparison</a></p></div>
<div><h3>Awakening productions</h3>
<video controls src="comparison-original-vs-vs06.mp4"></video>
<p><a href="comparison-original-vs-vs06.mp4">matched-duration comparison</a></p>
</div></div>
<p class="meta">The VS-06 actor is staged differently from VS-04/VS-05; the
comparison is a representation comparison, not a matched-camera experiment.</p>

<h2>Interaction and world state</h2>
<p>Hand contact: Maya, frame(s) {manifest['contact']['frames'][:1]}…{manifest['contact']['frames'][-1:]},
target {manifest['contact']['target_world']}, residual
{manifest['contact']['residual_px']} px. <strong>Not causal:</strong> the
terminal changes autonomously in shots 1 and 5, preserving the frozen
narrative.</p>
<p>Terminal: idle → self-updating → pattern-b. Dialogue is retained from the
frozen benchmark; no new lines were written.</p>

<h2>Performance recipes</h2>
<table><tr><th>Recipe</th><th>Intended</th><th>Observable channels</th></tr>
{recipes}</table>

<h2>Director experiment</h2>
<p>Status: <strong>{director.get('status')}</strong>.
Model: <code>{director.get('model_execution', {}).get('model', 'not requested')}</code>.
Proposal validation:
<code>{json.dumps(director.get('validation', {}).get('accepted'))}</code>.
The deterministic film does not depend on this run. See
<a href="../director/result.json">director/result.json</a>.</p>

<h2>Trace and contracts</h2>
<p><a href="../trace.json">trace.json</a> (900 frames) ·
<a href="../manifest.json">manifest.json</a> ·
<a href="../contracts.json">contracts.json</a> ·
<a href="../world/world.json">world/world.json</a> ·
<a href="../catalogue/catalogue.json">catalogue/catalogue.json</a></p>

<h2>Known deficiencies</h2>
<ul>
<li>2D cutout animation; no fingers, cloth, mesh or true 3D camera.</li>
<li>The terminal transition is autonomous; the hand contact is visible but
not the cause.</li>
<li>The retreat is bounded root translation, not contact-constrained foot IK.</li>
<li>Mouths follow audio energy; this is not lip-sync.</li>
<li>No independent observer has validated emotion or cinematic quality.</li>
</ul>
<p class="meta">VS-06 does not commence VS-07 or VH-10.</p>
</main></body></html>
"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "reports/report.html", "sha256": sha(path)}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PROD / "manifest.json").read_text(encoding="utf-8"))
    contact = build_contact_sheet()
    stills = build_still_comparison()
    comparisons = build_comparisons()
    html = build_html(manifest, contact, stills, comparisons)
    report = {
        "schema_version": "vs-06-reports/0.1",
        "contact_sheet": contact,
        "vector_still_comparison": stills,
        "comparisons": comparisons,
        "html": html,
    }
    (REPORTS / "reports.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
