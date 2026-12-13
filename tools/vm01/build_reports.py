"""VM-01 HTML report and blind review package."""

from __future__ import annotations

import hashlib
import json
import random
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
VP = REPO / "productions" / "vp-01"
REPORTS = VM / "reports"
REVIEW = VM / "review"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def facial_comparison() -> dict:
    panels = [
        ("Analytical composure", VM / "clips/corridor-facial-analytical_composure.mp4"),
        ("Growing unease", VM / "clips/corridor-facial-growing_unease.mp4"),
        ("Concealed disagreement", VM / "clips/corridor-facial-concealed_disagreement.mp4"),
    ]
    canvas = Image.new("RGB", (3 * 650, 590), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    for index, (label, path) in enumerate(panels):
        still = REPORTS / f"facial-panel-{index}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", "4.0", "-i", str(path),
                        "-frames:v", "1", str(still), "-loglevel", "error"],
                       check=True)
        image = Image.open(still).convert("RGB").resize((620, 349),
                                                        Image.LANCZOS)
        x = index * 650 + 15
        canvas.paste(image, (x, 45))
        draw.text((x, 14), label, fill=(232, 238, 244), font=font)
    out = REPORTS / "facial-performance-comparison.png"
    canvas.save(out)
    return {"path": "reports/facial-performance-comparison.png",
            "sha256": sha(out)}


def blind() -> dict:
    REVIEW.mkdir(parents=True, exist_ok=True)
    items = [("VP-01 original", VP / "film-corrected.mp4"),
             ("VM-01 revised", VM / "film-revised.mp4")]
    random.Random(1201).shuffle(items)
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
<title>VM-01 blind review</title><style>
body{{background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial;margin:0}}
main{{max-width:1100px;margin:auto;padding:30px}}video{{width:100%;background:#000}}
section{{margin:24px 0;border-bottom:1px solid #263748;padding-bottom:18px}}
h1,h2{{font-weight:600}}li{{margin:6px 0}}.meta{{color:#8fa6b8}}
</style></head><body><main>
<h1>The Corridor — VM-01 blind review</h1>
<p class="meta">Two complete 82-second candidates. Identity is randomised.
Do not read reports/blind-map.json before scoring.</p>
{''.join(cards)}
<h2>Questions</h2><ol>
<li>Which candidate is more cinematically effective, and why?</li>
<li>Does the over-the-shoulder composition improve the spatial relationship?</li>
<li>Does the wider two-shot improve character separation?</li>
<li>Did the revised cut make any character or dialogue harder to follow?</li>
<li>What did you believe the characters were feeling, and when did it change?</li>
<li>Were any joints, shadows, faces or view changes distracting?</li>
<li>Which candidate would you publish?</li>
</ol>
<p><strong>Human assessment: NOT_EVALUATED.</strong></p>
</main></body></html>"""
    path = REVIEW / "review.html"
    path.write_text(html, encoding="utf-8")
    return {"path": "review/review.html", "sha256": sha(path),
            "status": "NOT_EVALUATED", "map": "reports/blind-map.json"}


def main() -> int:
    REPORTS.mkdir(parents=True, exist_ok=True)
    corridor = load(VM / "corridor-clips.json")
    retreat = load(VM / "retreat.json")
    shadow = load(VM / "contact-shadow.json")
    views = load(VM / "views.json")
    correspondence = load(VM / "view-correspondence.json")
    director = load(VM / "director-capabilities.json")
    protected = load(VM / "protected-checks.json")
    rebuild = load(VM / "clean-rebuild.json")
    joint = load(VM / "joint-seam/result.json")
    facial = facial_comparison()
    blind_pkg = blind()
    report = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>VM-01 performance and orientation</title><style>
body{{margin:0;background:#0c1118;color:#dce6ef;font:16px/1.55 Segoe UI,Arial}}
main{{max-width:1180px;margin:auto;padding:32px}}h1,h2,h3{{font-weight:600}}
video,img{{width:100%;background:#000;border:1px solid #263748}}
a{{color:#7dd3c7}}table{{width:100%;border-collapse:collapse;margin:14px 0}}
th,td{{text-align:left;padding:8px;border-bottom:1px solid #1b2836;vertical-align:top}}
th{{color:#8fa6b8}}.meta{{color:#8fa6b8}}code{{color:#f2c14e}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:18px}}
</style></head><body><main>
<h1>VM-01 — Multi-view actors and direction-aware performance</h1>
<p class="meta">Specialist upgrade built on the accepted Awakening and Corridor
productions. Eight derived views for two actors, a supported
over-the-shoulder composition, direction-aware backward stepping, a
cut-based restaged two-shot, dual contact shadows and extended facial
channels. No generative video or new animation framework.</p>

<h2>Revised complete film</h2>
<video controls src="../film-revised.mp4"></video>
<p><a href="../film-revised.mp4">film-revised.mp4</a> · 82.0 s · 1280×720 ·
30 fps · SHA-256 <code>{corridor['revised_film']['sha256'][:24]}…</code></p>

<h2>Original VP-01 film (retained)</h2>
<video controls src="../../vp-01/film-corrected.mp4"></video>

<h2>Compiler repair — previously blocked panel animatic</h2>
<video controls src="../../vp-01/compiled/film-panel.mp4"></video>
<p>Scene-batched rendering: 17 scenes, each below the Windows command-line
limit, then concat assembly. <a href="../../vp-01/compiled/film-panel.batches.json">batch manifest</a>.</p>

<h2>Orientation: original vs over-the-shoulder</h2>
<img src="corridor-comparisons.png" alt="Corridor comparisons">
<p>Original s9 medium (left) and new rear-view over-the-shoulder composition
with Julia's back in the foreground and Volker facing camera.</p>
<p><a href="../clips/corridor-original-s9.mp4">original s9</a> ·
<a href="../clips/corridor-ots.mp4">over-the-shoulder clip</a></p>

<h2>Multi-view actors</h2>
<img src="multi-view-sheet.png" alt="multi-view sheet">
<p>Volker: front, three-quarter, rear-three-quarter, rear. Julia: front,
three-quarter, rear-three-quarter, rear. The views reuse the accepted 14-joint
hierarchy; rear views remove face-specific components and are not
expression-capable.</p>
<p><a href="../views.json">views manifest</a> ·
<a href="../view-correspondence.json">view correspondence</a></p>

<h2>Direction-aware retreat</h2>
<img src="awakening-retreat-comparison.png" alt="retreat comparison">
<p>Original Awakening root-translation retreat (left) and direction-aware
backward step (right): {retreat['retreat_px']:.1f} px, slide
{retreat['slide_max_px']:.3f} px, penetration
{retreat['penetration_max_px']:.3f} px.</p>
<p><a href="../clips/awakening-retreat-original.mp4">original</a> ·
<a href="../clips/awakening-retreat-revised.mp4">revised</a></p>

<h2>Restaged two-shot</h2>
<p>Body-edge gap {corridor['restaged_s8']['body_edge_gap_before_px']:.1f} px →
{corridor['restaged_s8']['body_edge_gap_after_px']:.1f} px. This is cut-based
restaging, not a true lateral step.</p>
<p><a href="../clips/corridor-original-s8.mp4">original s8</a> ·
<a href="../clips/corridor-restaged-s8.mp4">restaged s8</a></p>

<h2>Contact-shadow continuity</h2>
<img src="contact-shadow-comparison.png" alt="contact shadow comparison">
<table><tr><th>Actor</th><th>Original max jump</th><th>Dual max jump</th></tr>
<tr><td>Julia</td><td>{shadow['julia']['original_max_jump_px']:.1f} px</td><td>{shadow['julia']['dual_max_jump_px']:.1f} px</td></tr>
<tr><td>Volker</td><td>{shadow['volker']['original_max_jump_px']:.1f} px</td><td>{shadow['volker']['dual_max_jump_px']:.1f} px</td></tr>
</table>
<p>Dual contact contributions reduce the support-switch discontinuity; this is
not physical light transport.</p>

<h2>Facial performance</h2>
<img src="facial-performance-comparison.png" alt="facial comparison">
<p>Matched Julia close-ups for d02 with three authored interpretations.
Perceived emotion is <strong>NOT_EVALUATED</strong>.</p>
<p><a href="../clips/corridor-facial-analytical_composure.mp4">analytical</a> ·
<a href="../clips/corridor-facial-growing_unease.mp4">unease</a> ·
<a href="../clips/corridor-facial-concealed_disagreement.mp4">disagreement</a></p>

<h2>Joint seam experiment</h2>
<img src="../joint-seam/awakening-shoulder-comparison.png" alt="joint seam">
<p>Two rotating shoulder-gusset variants were rendered. Both fill the gap but
introduce a visible rounded shoulder bulge; both are <strong>REJECTED</strong>
and retained.</p>

<h2>Director capabilities</h2>
<p>Valid: set_view, step_back, restage_cut, over_shoulder. Invalid: step_lateral
as physical movement, profile view, rear view on Maya, reverse_walk. The
director proposal with <code>view_by_beat</code> validates.</p>
<p><a href="../director-capabilities.json">capability manifest</a></p>

<h2>Protected information and rebuild</h2>
<table>
<tr><th>Check</th><th>Result</th></tr>
<tr><td>Dialogue and speaker attribution</td><td>{protected['dialogue_text_and_speaker_preserved']}</td></tr>
<tr><td>Narrative order</td><td>{protected['narrative_order_preserved']}</td></tr>
<tr><td>Revised runtime</td><td>{protected['revised_runtime_s']} s</td></tr>
<tr><td>View correspondence</td><td>{protected['view_correspondence']}</td></tr>
<tr><td>Clean rebuild</td><td>{rebuild['status']} ({rebuild['wall_s']:.1f} s)</td></tr>
<tr><td>Generative model used</td><td>{protected['generative_model_used']}</td></tr>
</table>
<p><a href="../protected-checks.json">protected checks</a> ·
<a href="../clean-rebuild.json">clean rebuild</a> ·
<a href="../reproducibility.json">reproducibility classification</a></p>

<h2>Blind review</h2>
<p>Status <strong>{blind_pkg['status']}</strong>.
<a href="../review/review.html">Open the blind package</a>.</p>

<h2>VI-01A gate</h2>
<p><strong>CLOSED_WITH_LIMITATION</strong> on branch
<code>vi-01a-gate-closure</code> at <code>7f7ecd4</code>. Independent held-out
qualification is not established: there is no independent label custodian,
execution/scoring owner or reviewer, and the labels remain on the shared
filesystem. No VI-01B comparison was executed.</p>

<h2>Gate verdicts</h2>
<table>
<tr><th>Gate</th><th>Verdict</th></tr>
<tr><td>VM-01A Compiler repair</td><td><strong>PASS</strong> — 17-scene panel animatic rendered with audio</td></tr>
<tr><td>VM-01B Persistent multi-view identity</td><td><strong>PASS</strong> — 8 views, 2 actors, documented correspondence</td></tr>
<tr><td>VM-01C View-specific articulation</td><td><strong>PASS</strong> — rigs validate; rear expression limits recorded</td></tr>
<tr><td>VM-01D Cinematic orientation</td><td><strong>PASS</strong> — actual rear-view over-the-shoulder clip</td></tr>
<tr><td>VM-01E Direction-aware motion</td><td><strong>PASS with limitation</strong> — reverse step 33 px, slide 0; true lateral step unsupported</td></tr>
<tr><td>VM-01F Contact continuity</td><td><strong>PASS with qualification</strong> — jump reduced 230→36 px / 259→41 px</td></tr>
<tr><td>VM-01G Facial performance</td><td><strong>PASS with qualification</strong> — channels and 3 clips; perceived emotion NOT_EVALUATED</td></tr>
<tr><td>VM-01H Reuse</td><td><strong>PASS</strong> — two actors, two productions, generic action schema</td></tr>
<tr><td>VM-01I Protected information</td><td><strong>PASS</strong> — 18/18 checks</td></tr>
<tr><td>VM-01J Reliability</td><td><strong>PASS</strong> - clean rebuild byte-identical; retreat content-equivalent; 504 passed</td></tr>
<tr><td>VM-01K Artistic assessment</td><td><strong>NOT_EVALUATED</strong></td></tr>
</table>
<p><strong>Overall: PARTIAL / QUALIFIED PASS.</strong> The reusable
improvements are real, but lateral stepping remains an approximation and no
human has assessed the revised film.</p>

<h2>Known limits</h2>
<ul>
<li>Alternate views are 2D substitutions, not continuous 3D rotation.</li>
<li>Rear views have no facial expression channels.</li>
<li>True lateral stepping is unsupported; restaging is cut-based.</li>
<li>Dual shadows are an authored continuity aid, not light transport.</li>
<li>The shoulder-gusset candidates are rejected.</li>
<li>No human observer has scored character recognition or emotional communication.</li>
<li>VP-02, VS-09, VS-10 and VH-10 were not started.</li>
</ul>
</main></body></html>"""
    path = REPORTS / "report.html"
    path.write_text(report, encoding="utf-8")
    record = {
        "schema_version": "vm-01-reports/0.1",
        "html": {"path": "reports/report.html", "sha256": sha(path)},
        "facial_comparison": facial,
        "blind": blind_pkg,
        "selected_film": "film-revised.mp4",
        "selected_sha256": corridor["revised_film"]["sha256"],
        "artistic_quality": "NOT_QUALIFIED",
        "human_preference": "NOT_EVALUATED",
    }
    (REPORTS / "reports.json").write_text(json.dumps(record, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
