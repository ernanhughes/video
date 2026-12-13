"""VS-07 reports, matched comparisons, layers and blind package."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v1"
CAND = PROD / "candidates"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
VS06A = REPO / "productions" / "awakening-vector-v1a"
FONT_PATH = "C\\:/Windows/Fonts/arial.ttf"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def edge_variance(path: Path) -> float:
    image = Image.open(path).convert("L").filter(ImageFilter.FIND_EDGES)
    return round(float(ImageStat.Stat(image).var[0]), 2)


def write_layers_and_camera() -> dict:
    layers = {
        "schema_version": "vs-07-layers/0.1",
        "coordinate_system": "1280x720 stage; native pipeline internally 2560x1440",
        "ordering": ["blender_background", "contact_shadows", "terminal",
                     "actors", "foreground_door_mask", "captions"],
        "note": "ordering is authored 2D layering, not geometry-derived depth",
        "layers": [
            {"id": "background", "source": "assets/blender/lab-rgb-2560.png",
             "kind": "blender-rgb", "camera": "orthographic",
             "provenance": "Blender 4.5.16 EEVEE, VS-07 scene"},
            {"id": "depth", "source": "assets/blender/lab-depth-2560.png",
             "kind": "depth-pass", "note": "Z pass mapped to 0–1"},
            {"id": "foreground-door",
             "source": "assets/blender/lab-foreground-mask-2560.png",
             "kind": "object-mask", "note": "door frame only; authored mask"},
            {"id": "terminal", "source": "assets/terminal/terminal-*.svg",
             "kind": "vector-prop", "state": "idle/self-updating/pattern-b"},
            {"id": "actors", "source": "assets/characters/*-rig.svg",
             "kind": "vector-cutout"},
            {"id": "shadows", "source": "procedural", "kind": "authored-shadow"},
        ],
    }
    camera = {
        "schema_version": "vs-07-camera/0.1",
        "native_stage": [2560, 1440],
        "output": [1280, 720],
        "mapping": "orthographic 100 px/m at 1280x720; 200 px/m native",
        "shots": {
            "s1": {"zoom": 1.0, "center": [640, 360]},
            "s2": {"zoom": 1.0, "center": [640, 360]},
            "s3": {"zoom": 1.0, "center": [640, 360]},
            "s4": {"plan": [[0.0, 0.9, 1.10, [740, 350]],
                            [0.9, 2.8, 2.20, [980, 330]],
                            [2.8, 3.6, 2.00, [580, 330]],
                            [3.6, 6.3, 2.10, [580, 330]],
                            [6.3, 7.1, 2.20, [980, 330]],
                            [7.1, 8.0, 1.35, [740, 350]]]},
            "s5": {"insert": True},
            "s6": {"plan": [[0.0, 0.7, 1.18, [760, 350]],
                            [0.7, 2.5, 2.00, [580, 330]],
                            [2.5, 3.2, 2.20, [980, 330]],
                            [3.2, 4.0, 1.18, [760, 350]]]},
            "s7": {"push_in": [1.0, 1.2], "center": [760, 350]},
        },
    }
    (PROD / "layers.json").write_text(json.dumps(layers, indent=2) + "\n",
                                      encoding="utf-8")
    (PROD / "camera.json").write_text(json.dumps(camera, indent=2) + "\n",
                                      encoding="utf-8")
    return {"layers": "layers.json", "camera": "camera.json"}


def contact_sheet() -> dict:
    out = REPORTS / "stills"
    out.mkdir(parents=True, exist_ok=True)
    items = [
        ("V5 accepted", VS06A / "candidates" / "v5-combined" / "film.mp4", 13.0),
        ("H2 raster shot", CAND / "h2-raster-shot" / "film.mp4", 1.0),
        ("H3 Blender shot", CAND / "h3-blender-shot" / "film.mp4", 1.0),
        ("H4 hybrid", PROD / "film.mp4", 13.0),
        ("H4 hybrid", PROD / "film.mp4", 20.0),
        ("H4 hybrid", PROD / "film.mp4", 29.0),
    ]
    sheet = Image.new("RGB", (3 * 420, 2 * 260 + 45), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 12), "VS-07 hybrid production stills",
              fill=(232, 238, 244), font=font(20))
    for index, (label, film, t) in enumerate(items):
        path = out / f"{index}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", str(film),
                        "-frames:v", "1", str(path), "-loglevel", "error"],
                       check=True)
        image = Image.open(path).convert("RGB").resize((400, 225), Image.LANCZOS)
        x = (index % 3) * 420 + 10
        y = 45 + (index // 3) * 260
        sheet.paste(image, (x, y))
        draw.text((x, y + 230), f"{label} @ {t}s",
                  fill=(190, 204, 216), font=font(13))
    path = REPORTS / "contact-sheet.png"
    sheet.save(path)
    return {"path": "reports/contact-sheet.png", "sha256": sha(path)}


def comparison(name: str, left: Path, right: Path, duration: float) -> dict:
    out = REPORTS / name
    filters = (
        f"[0:v]scale=640:360,drawtext=fontfile='{FONT_PATH}':"
        f"text='V5 accepted':x=12:y=12:fontsize=18:fontcolor=white[a];"
        f"[1:v]scale=640:360,drawtext=fontfile='{FONT_PATH}':"
        f"text='VS-07 H4':x=12:y=12:fontsize=18:fontcolor=white[b];"
        "[a][b]hstack=shortest=1[out]")
    process = subprocess.run(
        ["ffmpeg", "-y", "-t", str(duration), "-i", str(left),
         "-t", str(duration), "-i", str(right), "-filter_complex", filters,
         "-map", "[out]", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-crf", "20", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    return {"path": f"reports/{name}", "sha256": sha(out)}


def blind_package() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    candidates = [
        ("V5 accepted", VS06A / "candidates" / "v5-combined" / "film.mp4"),
        ("H3 Blender shot", CAND / "h3-blender-shot" / "film.mp4"),
        ("H4 hybrid", PROD / "film.mp4"),
        ("V6 model-directed", VS06A / "candidates" / "v6-model-directed" / "film.mp4"),
    ]
    order = list(range(len(candidates)))
    random.Random(7071).shuffle(order)
    mapping = {}
    cards = []
    for index, original in enumerate(order):
        label, path = candidates[original]
        code = f"Candidate {chr(65 + index)}"
        dest = REVIEW / f"candidate-{chr(65 + index)}.mp4"
        shutil.copy2(path, dest)
        mapping[code] = {"source": label, "sha256": sha(dest)}
        cards.append(f"<section><h2>{code}</h2>"
                     f"<video controls src=\"{dest.name}\"></video>"
                     f"<p>{'~30' if 'film' in dest.name else 'short'} clip</p>"
                     f"</section>")
    (REVIEW / "blind-map.json").write_text(json.dumps({
        "note": "mapping retained separately", "mapping": mapping},
        indent=2) + "\n", encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Awakening hybrid blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.5 Segoe UI,Arial;margin:0}}
main{{max-width:1180px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
h1,h2{{font-weight:600}}.meta{{color:#8fa6b8}}ol{{line-height:1.8}}
</style></head><body><main>
<h1>The Awakening — hybrid blind review</h1>
<p class="meta">Candidate identities are randomised. Do not read
<code>blind-map.json</code> before scoring. The set mixes complete films and
short hybrid shots; note the duration difference.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>Could you follow what happened?</li>
<li>Were the characters distinguishable?</li>
<li>Was dialogue clear and attributed?</li>
<li>Did the environment feel integrated with the actors?</li>
<li>Did the camera framing and pacing work?</li>
<li>Which candidate looked most visually convincing?</li>
<li>Which candidate distracted you most, and why?</li>
<li>Which would you choose overall?</li>
</ol>
<p class="meta">Human assessment: NOT_EVALUATED. No responses are fabricated.</p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED"}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PROD / "manifest.json").read_text(encoding="utf-8"))
    hierarchy = write_layers_and_camera()
    contact = contact_sheet()
    matched = comparison("comparison-v5-vs-h4.mp4", VS06A / "candidates" /
                         "v5-combined" / "film.mp4", PROD / "film.mp4", 30.0)
    blind = blind_package()
    native_metrics = {
        "native_edge_variance": edge_variance(REPORTS / "native-s4.png"),
        "raster_edge_variance": edge_variance(REPORTS / "raster-s4.png"),
        "note": "Laplacian/FIND_EDGES variance; describes detail, not quality",
    }
    metrics = {
        "schema_version": "vs-07-metrics/0.1",
        "native_camera": native_metrics,
        "h2": manifest["h2_raster"],
        "h3": manifest["h3_blender"],
        "h4": manifest["h4_complete"],
        "layers": hierarchy["layers"], "camera": hierarchy["camera"],
        "blind": blind,
        "director_generalisation": "director/generalisation.json",
        "synthesis": manifest["h5_synthesis"],
    }
    (PROD / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n",
                                        encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>The Awakening — VS-07 hybrid production</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}section{{margin:26px 0}}
code{{color:#f2c14e}}
</style></head><body><main>
<h1>The Awakening — VS-07 hybrid production</h1>
<p class="meta">Vector actors over a Blender laboratory, native-resolution
close-ups, authored shadows and foreground doorway occlusion. The full frozen
narrative and exact dialogue are retained.</p>
<h2>Complete hybrid film H4</h2>
<video controls src="../film.mp4"></video>
<p><a href="../film.mp4">film.mp4</a> · {manifest['h4_complete']['bytes']} bytes ·
SHA-256 <code>{manifest['h4_complete']['sha256'][:24]}…</code></p>
<h2>Matched native vs raster close-up</h2>
<img src="native-vs-crop.png" alt="native vs raster">
<p>Edge variance: native <strong>{native_metrics['native_edge_variance']}</strong>
vs raster <strong>{native_metrics['raster_edge_variance']}</strong>. This is a
detail measure, not a quality score.</p>
<h2>Hybrid experiments</h2>
<p><strong>H2 vector + retained raster environment (3 s):</strong>
<a href="../candidates/h2-raster-shot/film.mp4">film</a></p>
<p><strong>H3 vector + Blender laboratory (4 s):</strong>
<a href="../candidates/h3-blender-shot/film.mp4">film</a></p>
<p><strong>V5 accepted reference:</strong>
<a href="../../awakening-vector-v1a/candidates/v5-combined/film.mp4">film</a></p>
<h2>Comparison</h2>
<video controls src="comparison-v5-vs-h4.mp4"></video>
<p><a href="comparison-v5-vs-h4.mp4">V5 vs H4</a></p>
<h2>Contact sheet and Blender passes</h2>
<img src="contact-sheet.png" alt="contact sheet">
<p><a href="../layers.json">layer manifest</a> ·
<a href="../camera.json">camera manifest</a> ·
<a href="../assets/blender/lab-rgb-2560.png">Blender RGB</a> ·
<a href="../assets/blender/lab-depth-2560.png">Blender depth</a> ·
<a href="../assets/blender/lab-foreground-mask-2560.png">foreground mask</a> ·
<a href="../assets/blender/awakening-lab.blend">Blender scene</a></p>
<h2>Director generalisation</h2>
<p><a href="../director/generalisation.json">generalisation.json</a> —
held-out support/rejection results; see VS-07-DIRECTOR-GENERALISATION.</p>
<h2>Blind package</h2>
<p>Status <strong>{blind['status']}</strong>:
<a href="../{blind['path']}">{blind['path']}</a>. No human responses are
fabricated.</p>
<h2>Known limits</h2>
<ul>
<li>Vector actors remain 2D cutouts; no true 3D orientation or fingers.</li>
<li>Blender depth/mask passes are generated, but no normals or shadow pass is
claimed.</li>
<li>Foreground occlusion is the authored door-frame mask, not full collision.</li>
<li>Ground shadows are authored ellipses, not physically accurate lighting.</li>
<li>H5 Jeveration synthesis was not run; no new inference was authorised.</li>
<li>Human preference and artistic quality are NOT_EVALUATED.</li>
</ul>
<p class="meta">VS-08 and VH-10 were not started.</p>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    report = {"schema_version": "vs-07-reports/0.1",
              "contact_sheet": contact, "comparison": matched,
              "blind": blind, "native_metrics": native_metrics,
              "html": {"path": "reports/report.html", "sha256": sha(path)}}
    (REPORTS / "reports.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
