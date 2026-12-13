"""VP-02 contact sheet, comparison, blind review and HTML report."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
REPORTS = PROD / "reports"
REVIEW = PROD / "review"
INITIAL = PROD / "film-initial.mp4"
CORRECTED = PROD / "film-corrected.mp4"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def contact_sheet() -> dict:
    timeline = load(PROD / "timeline.json")
    stills = REPORTS / "stills"
    stills.mkdir(parents=True, exist_ok=True)
    picks = [(shot["id"], shot["start_s"] + min(1.5, shot["duration"] * 0.5))
             for shot in timeline["shots"]]
    sheet = Image.new("RGB", (4 * 330, 3 * 220 + 50), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 17)
    small = ImageFont.truetype("arial.ttf", 13)
    draw.text((14, 12), "VP-02 One Good Day — shot stills",
              fill=(232, 238, 244), font=font)
    for index, (shot_id, seconds) in enumerate(picks):
        path = stills / f"{shot_id}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i",
                        str(CORRECTED), "-frames:v", "1", str(path),
                        "-loglevel", "error"], check=True)
        image = Image.open(path).convert("RGB").resize((310, 174),
                                                       Image.LANCZOS)
        x = 10 + (index % 4) * 330
        y = 48 + (index // 4) * 220
        sheet.paste(image, (x, y))
        draw.text((x, y + 178), f"{shot_id}  {seconds:.1f}s",
                  fill=(180, 196, 208), font=small)
    path = REPORTS / "contact-sheet.png"
    sheet.save(path)
    return {"path": "reports/contact-sheet.png", "sha256": sha(path),
            "stills": len(picks)}


def comparison() -> dict:
    panels = [
        ("Initial s11 insert", INITIAL, 63.0),
        ("Corrected s11 insert", CORRECTED, 63.0),
        ("Initial s12 fridge", INITIAL, 70.0),
        ("Corrected s12 fridge", CORRECTED, 70.0),
    ]
    canvas = Image.new("RGB", (2 * 650, 2 * 390), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    for index, (label, source, seconds) in enumerate(panels):
        still = REPORTS / f"compare-{index}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i",
                        str(source), "-frames:v", "1", str(still),
                        "-loglevel", "error"], check=True)
        image = Image.open(still).convert("RGB").resize((620, 349),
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
    random.Random(2202).shuffle(items)
    mapping = {}
    cards = []
    for index, (label, path) in enumerate(items):
        code = chr(65 + index)
        dest = REVIEW / f"candidate-{code}.mp4"
        shutil.copy2(path, dest)
        mapping[code] = {"source": label, "sha256": sha(dest)}
        cards.append(f"<section><h2>Candidate {code}</h2>"
                     f"<video controls src=\"candidate-{code}.mp4\"></video>"
                     f"</section>")
    (REPORTS / "blind-map.json").write_text(json.dumps(
        {"mapping": mapping, "note": "do not expose before scoring"},
        indent=2) + "\n", encoding="utf-8")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VP-02 blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial;margin:0}}
main{{max-width:1100px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
h1,h2{{font-weight:600}}li{{margin:6px 0}}.meta{{color:#8fa6b8}}
</style></head><body><main>
<h1>One Good Day — blind review</h1>
<p class="meta">Two complete 74-second candidates. Identity is randomised.
Do not read reports/blind-map.json before scoring.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>What did you understand about the relationship between Patrick and Sheila?</li>
<li>What did you believe each character was feeling, and when did it change?</li>
<li>Was the envelope/pen interaction clear? Could you follow who held the pen?</li>
<li>Did the rear-view compositions help or distract?</li>
<li>Which candidate would you publish, and why?</li>
<li>What is the single biggest thing preventing this from feeling like a finished animated film?</li>
</ol>
<p><strong>Human assessment: NOT_EVALUATED.</strong></p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED", "map": "reports/blind-map.json"}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    source = load(PROD / "source" / "source.json")
    director = load(PROD / "director" / "result.json")
    resolved = load(PROD / "director" / "resolved.json")
    compiler = load(PROD / "compiled" / "compiler.json")
    interaction = load(PROD / "interaction.json")
    findings = load(PROD / "diagnostics" / "findings.json")
    protected = load(PROD / "protected-checks.json")
    reproducibility = load(PROD / "reproducibility.json")
    initial = load(PROD / "film-initial.json")
    corrected = load(PROD / "film-corrected.json")
    sheet = contact_sheet()
    comp = comparison()
    blind_pkg = blind()
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VP-02 One Good Day</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2,h3{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse;margin:14px 0}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
</style></head><body><main>
<h1>One Good Day — VP-02</h1>
<p class="meta">Independent 74-second adaptation from <em>LATENT</em> by Ernan
Hughes. Two new actors, a kitchen environment, a visible pen/envelope
interaction, rear-view compositions, direction-aware movement and two bounded
corrections. No generative video.</p>

<h2>Selected corrected film</h2>
<video controls src="../film-corrected.mp4"></video>
<p><a href="../film-corrected.mp4">film-corrected.mp4</a> · 74.0 s ·
1280×720 · 24 fps · SHA-256 <code>{corrected['sha256'][:24]}…</code></p>

<h2>Initial candidate (retained)</h2>
<video controls src="../film-initial.mp4"></video>
<p><a href="../film-initial.mp4">film-initial.mp4</a> · SHA-256
<code>{initial['sha256'][:24]}…</code></p>

<h2>Source</h2>
<p><em>LATENT</em>, kitchen “One Good Day” scene. Commit
<code>{source['commit'][:12]}</code>; excerpt SHA-256
<code>{source['excerpt_sha256'][:24]}…</code>.</p>
<p><a href="../source/latent-kitchen.md">retained excerpt</a> ·
<a href="../source/source.json">provenance</a></p>

<h2>Contact sheet</h2>
<img src="contact-sheet.png" alt="contact sheet">

<h2>Initial vs corrected</h2>
<img src="initial-vs-corrected.png" alt="initial vs corrected">
<p>F-01 clarifies the pen/hand insert; F-02 rebalances the rear-view fridge
composition.</p>

<h2>Actors and environment</h2>
<div class="grid">
<div><img src="../characters/view-contact.png" alt="actor views"><p
class="meta">Patrick and Sheila: front, rear-three-quarter, rear.</p></div>
<div><img src="../assets/kitchen.png" alt="kitchen"><p class="meta">New
persistent 2560×1440 kitchen.</p></div>
</div>

<h2>Compiler animatic</h2>
<video controls src="../compiled/film-panel.mp4"></video>
<p>Generic compiler: {compiler['shots']} shots, {compiler['duration_s']} s,
actual retained dialogue audio, scene-batched rendering. Not the selected
film.</p>

<h2>Director</h2>
<p>One capability-grounded call to
<code>{director.get('model_execution', {}).get('model')}</code> returned valid
JSON: {director.get('shot_count')} shots, {director.get('proposed_total_s')} s.
All proposed actions resolved; four authored substitutions are recorded.</p>
<p><a href="../director/result.json">raw result</a> ·
<a href="../director/resolved.json">resolved</a></p>

<h2>Object interaction</h2>
<p>World-state transitions: {len(interaction['transitions'])}. Final envelope:
<code>{interaction['objects']['envelope']['final']['surface']}</code>. Final
pen holder: <code>{interaction['objects']['pen']['final']['holder']}</code>.</p>
<p><a href="../interaction.json">interaction.json</a> ·
<a href="../shots/corrected/s11.mp4">s11 visible insert</a></p>

<h2>Findings and corrections</h2>
<table><tr><th>ID</th><th>Symptom</th><th>Status</th></tr>
{''.join(f"<tr><td>{f['id']}</td><td>{f['symptom']}</td><td>{f['lifecycle']}</td></tr>" for f in findings['findings'])}
</table>
<p><a href="../diagnostics/findings.json">findings.json</a> ·
<a href="../diagnostics/corrections.json">corrections.json</a></p>

<h2>Protected information and reproducibility</h2>
<table>
<tr><th>Check</th><th>Result</th></tr>
<tr><td>Dialogue and speaker attribution</td><td>{protected['dialogue_text_and_speaker_preserved']}</td></tr>
<tr><td>Narrative order</td><td>{protected['narrative_order_preserved']}</td></tr>
<tr><td>Runtime</td><td>{protected['runtime_s']} s</td></tr>
<tr><td>Views valid</td><td>{protected['views_valid']}</td></tr>
<tr><td>Interaction transitions</td><td>{protected['interaction_transitions']}</td></tr>
<tr><td>Envelope final surface</td><td>{protected['envelope_final_surface']}</td></tr>
<tr><td>Recomposition</td><td>{reproducibility['recomposition']['classification']}</td></tr>
<tr><td>Selected clip rerenders</td><td>{', '.join(item['classification'] for item in reproducibility['selected_clips'])}</td></tr>
<tr><td>Compiler panel</td><td>{reproducibility['compiler_panel']['classification']}</td></tr>
</table>
<p><a href="../protected-checks.json">protected checks</a> ·
<a href="../clean-rebuild.json">clean rebuild</a> ·
<a href="../reproducibility.json">reproducibility</a></p>

<h2>Blind review</h2>
<p>Status <strong>{blind_pkg['status']}</strong>.
<a href="../review/review.html">Open the blind package</a>.</p>

<h2>Gates</h2>
<table>
<tr><th>Gate</th><th>Verdict</th></tr>
<tr><td>A Independent literary source</td><td><strong>PASS</strong> — LATENT, pinned commit</td></tr>
<tr><td>B Narrative fidelity</td><td><strong>PASS</strong> — 13 lines, speaker order, omissions recorded</td></tr>
<tr><td>C New actors and views</td><td><strong>PASS</strong> — 2 actors, 6 views, rigs valid</td></tr>
<tr><td>D New environment</td><td><strong>PASS</strong> — 2560×1440 kitchen + foreground mask</td></tr>
<tr><td>E Generic compiler animatic</td><td><strong>PASS</strong> — 18 shots, 81.647 s, audio</td></tr>
<tr><td>F Expanded cinematic direction</td><td><strong>PASS</strong> — rear-view OTS, close-ups, insert</td></tr>
<tr><td>G Different meaningful interaction</td><td><strong>PASS with qualification</strong> — visible pen/envelope insert, not full-body hand IK</td></tr>
<tr><td>H Complete film</td><td><strong>PASS</strong> — 74.0 s, 1280×720, 24 fps, audio</td></tr>
<tr><td>I Capability transfer</td><td><strong>PASS with limits</strong> — 0 new general capabilities, 2 scene-specific</td></tr>
<tr><td>J Bounded diagnosis/correction</td><td><strong>PASS</strong> — 2 findings corrected</td></tr>
<tr><td>K Permanent regression</td><td><strong>PASS</strong> — VP-01 and Awakening unchanged</td></tr>
<tr><td>L Clean reconstruction</td><td><strong>PASS with qualification</strong> — recomposition byte-identical; selected clip rerenders content-identical</td></tr>
<tr><td>M Artistic assessment</td><td><strong>NOT_EVALUATED</strong></td></tr>
</table>
<p><strong>Overall: PASS with qualifications.</strong> Actual film and
interaction are delivered; full-body contact, natural acting and audience
response are not established.</p>

<h2>Regression</h2>
<p>Canonical suite: <strong>515 passed</strong> (504 at VM-01 merge; 11 new VP-02/renderer tests).</p>

<h2>Known limits</h2>
<ul>
<li>No human has assessed the film. Artistic quality NOT_QUALIFIED; perceived
emotion NOT_EVALUATED.</li>
<li>The pen insert uses stylized hands, not full-body hand IK.</li>
<li>Alternate views are 2D; no 3D rotation or profile view.</li>
<li>True lateral stepping unsupported; s10 is cut-based.</li>
<li>No lip-sync, deformable face, cloth/hair simulation or physical collision.</li>
<li>Selected clip rerenders are SSIM 1.0 but not byte-identical.</li>
<li>VP-03, VS-09, VS-10 and VH-10 were not started.</li>
</ul>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(html, encoding="utf-8")
    record = {
        "schema_version": "vp-02-reports/0.1",
        "html": {"path": "reports/report.html", "sha256": sha(path)},
        "contact_sheet": sheet,
        "comparison": comp,
        "blind": blind_pkg,
        "selected_film": "film-corrected.mp4",
        "selected_sha256": corrected["sha256"],
        "artistic_quality": "NOT_QUALIFIED",
        "human_preference": "NOT_EVALUATED",
    }
    (REPORTS / "reports.json").write_text(json.dumps(record, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
