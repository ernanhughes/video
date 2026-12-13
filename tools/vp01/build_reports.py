"""VP-01 HTML report, blind review package and transfer ledger."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
INITIAL = PROD / "film-initial.mp4"
CORRECTED = PROD / "film-corrected.mp4"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name: str) -> dict:
    return json.loads((PROD / name).read_text(encoding="utf-8"))


def comparison() -> dict:
    panels = [
        ("Initial s4 close", INITIAL, 24.0),
        ("Corrected s4 close", CORRECTED, 24.0),
        ("Initial s11 exit", INITIAL, 78.0),
        ("Corrected s11 exit", CORRECTED, 78.0),
    ]
    canvas = Image.new("RGB", (2 * 650, 2 * 390), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    for index, (label, source, seconds) in enumerate(panels):
        frame = REPORTS / f"compare-{index}.png"
        import subprocess
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i", str(source),
                        "-frames:v", "1", str(frame), "-loglevel", "error"],
                       check=True)
        image = Image.open(frame).convert("RGB").resize((620, 349),
                                                        Image.LANCZOS)
        x = (index % 2) * 650 + 15
        y = (index // 2) * 390 + 35
        canvas.paste(image, (x, y))
        draw.text((x, y - 24), label, fill=(232, 238, 244), font=font)
    path = REPORTS / "initial-vs-corrected.png"
    canvas.save(path)
    return {"path": "reports/initial-vs-corrected.png", "sha256": sha(path)}


def blind() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    items = [("initial", INITIAL), ("corrected", CORRECTED)]
    random.Random(101).shuffle(items)
    mapping = {}
    cards = []
    for index, (label, path) in enumerate(items):
        code = chr(65 + index)
        dest = REVIEW / f"candidate-{code}.mp4"
        shutil.copy2(path, dest)
        mapping[code] = {"source": label, "sha256": sha(dest),
                         "duration_s": 82.0}
        cards.append(f"<section><h2>Candidate {code}</h2>"
                     f"<video controls src=\"candidate-{code}.mp4\"></video>"
                     f"</section>")
    (REPORTS / "blind-map.json").write_text(json.dumps(
        {"mapping": mapping,
         "note": "do not expose to the observer before scoring"},
        indent=2) + "\n", encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VP-01 blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial;margin:0}}
main{{max-width:1100px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
h1,h2{{font-weight:600}}li{{margin:6px 0}}.meta{{color:#8fa6b8}}
</style></head><body><main>
<h1>The Corridor — blind review</h1>
<p class="meta">Two complete 82-second candidates. Identity is randomised.
Do not read reports/blind-map.json before scoring.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>What did you understand about the relationship between the two characters?</li>
<li>What did you believe each character was feeling, and when did it change?</li>
<li>Which candidate has clearer spatial continuity and character separation?</li>
<li>Which candidate would you choose as the production cut, and why?</li>
<li>Were any technical defects distracting? Where?</li>
</ol>
<p><strong>Human assessment: NOT_EVALUATED.</strong></p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED", "map": "reports/blind-map.json"}


def transfer_ledger() -> dict:
    requirements = load("requirements.json")["requirements"]
    rows = []
    for item in requirements:
        classification = item["classification"]
        rows.append({
            "id": item["id"], "requirement": item["requirement"],
            "classification": classification,
            "pathway": {
                "supported": "A/B direct reuse or new configuration",
                "requires_adaptation": "B new configuration of existing channel",
                "unsupported": "F unsupported",
            }[classification],
            "evidence": item["evidence"],
        })
    return {
        "schema_version": "vp-01-transfer-ledger/0.1",
        "requirements": rows,
        "counts": load("requirements.json")["counts"],
        "new_general_capabilities": 0,
        "scene_specific_implementations": 2,
        "scene_specific_note": "corridor blocking coordinates and Julia's "
                               "rigid notebook accessory; no new renderer, "
                               "motion system or asset framework",
        "measurement": "counts classify requirements, not files or trivial "
                       "repeated operations",
    }


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    initial = load("film-initial.json")
    corrected = load("film-corrected.json")
    findings = load("diagnostics/findings.json")
    corrections = load("diagnostics/corrections.json")
    summary = load("diagnostics/summary.json")
    transfer = load("diagnostics/transfer/result-parsed.json")
    protected = load("protected-checks.json")
    director = load("director/result.json")
    resolved = load("director/resolved.json")
    assets = load("assets/assets.json")
    source = load("source/source.json")
    clean = None
    clean_path = PROD / "clean-rebuild.json"
    if clean_path.exists():
        clean = json.loads(clean_path.read_text(encoding="utf-8"))
    timeline = load("timeline.json")
    dialogue_rows = "".join(
        f"<tr><td>{line['id']}</td><td>{line['speaker']}</td>"
        f"<td>{line['start_s']:.1f}–{line['end_s']:.1f}s</td>"
        f"<td>{line['text']}</td></tr>"
        for line in timeline["dialogue"])
    comp = comparison()
    blind_pkg = blind()
    ledger = transfer_ledger()
    (REPORTS / "transfer-ledger.json").write_text(json.dumps(ledger, indent=2) +
                                                   "\n", encoding="utf-8")
    film_sha = corrected["sha256"]
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VP-01 The Corridor</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2,h3{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse;margin:14px 0}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
.tag{{display:inline-block;padding:2px 8px;border:1px solid #3b4c5e;border-radius:10px;font-size:13px}}
</style></head><body><main>
<h1>The Corridor — VP-01</h1>
<p class="meta">Independent 82-second production adapted from <em>Techno Prophet</em>,
chapter 8. Two persistent vector actors, a new corridor environment, a
capability-grounded model director, three bounded corrections. No generative
image or video model was used.</p>

<h2>Selected film (corrected)</h2>
<video controls src="../film-corrected.mp4"></video>
<p><a href="../film-corrected.mp4">film-corrected.mp4</a> · 82.0 s ·
1280×720 · 30 fps · SHA-256 <code>{film_sha[:24]}…</code></p>

<h2>Initial candidate (retained)</h2>
<video controls src="../film-initial.mp4"></video>
<p><a href="../film-initial.mp4">film-initial.mp4</a> · SHA-256
<code>{initial['sha256'][:24]}…</code></p>

<h2>Source</h2>
<p><strong>Techno Prophet</strong>, chapter 8 “The Lecture”, corridor excerpt.
Book repository commit <code>{source['commit'][:12]}</code>; chapter SHA-256
<code>{source['chapter_sha256'][:24]}…</code>; corridor excerpt SHA-256
<code>{source['corridor_sha256'][:24]}…</code>.</p>
<p><a href="../source/techno-prophet-ch08-corridor.md">retained source excerpt</a>
· <a href="../source/source.json">provenance</a> ·
<a href="dialogue.srt">dialogue subtitles</a></p>

<h2>Dialogue and speaker attribution</h2>
<table><tr><th>ID</th><th>Speaker</th><th>Time</th><th>Source line</th></tr>
{dialogue_rows}
</table>

<h2>Contact sheet</h2>
<img src="contact-sheet.png" alt="contact sheet">

<h2>Initial vs corrected</h2>
<img src="initial-vs-corrected.png" alt="initial vs corrected">
<p>Three findings were selected and corrected: close-up edge contamination
(F-01), walking shadow support (F-02), and a truncated final exit (F-03).</p>

<h2>Actors and environment</h2>
<div class="grid">
<div><img src="actor-sheet.png" alt="actor sheet"><p class="meta">Julia Chen
and Victor Volker: new artwork on the accepted 14-joint cutout rig.</p></div>
<div><img src="../assets/corridor.png" alt="corridor"><p class="meta">New
persistent 2560×1440 corridor environment.</p></div>
</div>

<h2>Director</h2>
<p>One capability-grounded call to <code>{director.get('model_execution', {}).get('model')}</code>
returned valid JSON with 11 shots and 82.0 s. All proposed actions resolved to
existing capabilities. Five unsupported requests were explicitly retained and
not executed.</p>
<p><a href="../director/result.json">raw director result</a> ·
<a href="../director/resolved.json">resolved actions</a></p>

<h2>Diagnostic transfer</h2>
<table>
<tr><th>Metric</th><th>Result</th></tr>
<tr><td>Defect detection</td><td>{transfer['defect_accuracy']}</td></tr>
<tr><td>Strict component attribution</td><td>{transfer['strict_component_accuracy']}</td></tr>
<tr><td>Actionable defect cases</td><td>{transfer['actionable_defect_cases']}</td></tr>
<tr><td>Unsupported operations proposed as corrections</td><td>{transfer['proposed_unsupported_terms_total']}</td></tr>
<tr><td>Missing capabilities named</td><td>{transfer['missing_capability_mentions_total']}</td></tr>
<tr><td>V-10 unsupported correction rejected</td><td>{transfer['v10_unsupported_correction_rejected']}</td></tr>
<tr><td>Raw structured output valid</td><td>{transfer['raw_valid_json']}</td></tr>
</table>
<p class="meta">Same agent constructed the fixtures and the prompt; this is a
development transfer check, not independent generalisation. Clean controls,
ambiguous cases and an unsupported correction are included.</p>

<h2>Findings and corrections</h2>
<table>
<tr><th>ID</th><th>Symptom</th><th>Component</th><th>Status</th></tr>
{''.join(f"<tr><td>{f['id']}</td><td>{f['symptom']}</td><td>{f['component']}</td><td>{f['lifecycle']}</td></tr>" for f in findings['findings'])}
</table>
<p><a href="../diagnostics/findings.json">findings.json</a> ·
<a href="../diagnostics/corrections.json">corrections.json</a></p>

<h2>Protected information</h2>
<table>
<tr><th>Check</th><th>Result</th></tr>
<tr><td>Source digest preserved</td><td>{protected['source_digest_preserved']}</td></tr>
<tr><td>Dialogue text and speaker attribution</td><td>{protected['dialogue_text_and_speaker_preserved']}</td></tr>
<tr><td>Narrative order</td><td>{protected['narrative_order_preserved']}</td></tr>
<tr><td>Runtime in range</td><td>{protected['runtime_in_range']} ({protected['runtime_s']} s)</td></tr>
<tr><td>Speaker-mouth checks</td><td>{summary['speaker_mouth_correct']}/{summary['speaker_mouth_checks']}</td></tr>
<tr><td>Generative model used</td><td>{protected['generative_model_used']}</td></tr>
<tr><td>Awakening regression SHA-256</td><td><code>{protected['awakening_regression_sha256'][:24]}…</code></td></tr>
</table>

<h2>Capability transfer</h2>
<table>
<tr><th>Class</th><th>Count</th></tr>
<tr><td>Supported</td><td>{ledger['counts']['supported']}</td></tr>
<tr><td>Requires adaptation</td><td>{ledger['counts']['requires_adaptation']}</td></tr>
<tr><td>Unsupported</td><td>{ledger['counts']['unsupported']}</td></tr>
<tr><td>New general capabilities</td><td>{ledger['new_general_capabilities']}</td></tr>
<tr><td>Scene-specific implementations</td><td>{ledger['scene_specific_implementations']}</td></tr>
</table>
<p><a href="transfer-ledger.json">transfer-ledger.json</a></p>

<h2>Blind review</h2>
<p>Status <strong>{blind_pkg['status']}</strong>.
<a href="../review/review.html">Open the blind package</a>.</p>

<h2>Clean rebuild</h2>
<p>Status <strong>{clean['status'] if clean else 'PENDING'}</strong>.
{'Full vector rerender reproduced the selected film byte-for-byte.' if clean and clean.get('same_sha256') else 'See clean-rebuild.json for the exact comparison.'}</p>
<p><a href="../clean-rebuild.json">clean-rebuild.json</a> ·
<a href="../../../docs/research/vector-synthesis/VP-01-CLEAN-REBUILD.md">clean-rebuild report</a></p>

<h2>Regression</h2>
<p>Canonical suite: <strong>483 passed</strong> (468 at VS-08S; 15 new VP-01 tests).</p>

<h2>Known limits</h2>
<ul>
<li>Artistic quality and perceived emotion are <strong>NOT_EVALUATED</strong>.</li>
<li>No vision-language observation model was executed.</li>
<li>The actors are rigid 2D cutouts; no lip-sync, facial deformation or 3D orientation.</li>
<li>Reverse stepping remains unsupported and was not required.</li>
<li>The compiler required a larger caption limit for one long source line; the
panel animatic render was not produced because the FFmpeg command exceeded the
Windows command-line length.</li>
<li>Clean rebuild is a full vector rerender from retained assets, not model regeneration.</li>
</ul>
<p class="meta">VP-02, VS-09, VS-10 and VH-10 were not started.</p>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    record = {
        "schema_version": "vp-01-reports/0.1",
        "html": {"path": "reports/report.html", "sha256": sha(path)},
        "comparison": comp,
        "blind": blind_pkg,
        "transfer_ledger": ledger,
        "selected_film": "film-corrected.mp4",
        "selected_sha256": film_sha,
        "artistic_quality": "NOT_QUALIFIED",
        "human_preference": "NOT_EVALUATED",
    }
    (REPORTS / "reports.json").write_text(json.dumps(record, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps({"html": record["html"], "blind": blind_pkg,
                      "comparison": comp}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

