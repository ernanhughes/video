"""VS-08S capability-grounded diagnosis comparison (one free model call)."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "productions" / "awakening-synthesis-v1" / "grounded-diagnosis"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/mimo-v2.6-flash-free"

PROMPT = """You are a production defect diagnostician. Return ONLY JSON.
You see measurements and the ACTUAL implementation inventory, not the images.

ACTUAL REPRESENTATION:
- actors: 2D SVG cutout groups with rigid group transforms and fixed pivots.
- no UV maps, no normal maps, no mesh skinning, no texture padding.
- terminal: vector SVG with text and bounded layout/recolour revisions.
- scene: Blender RGB/depth/foreground mask + 2D compositing layers.
- supported operations: component transform, recolour, visibility, layer
  reorder, joint-pivot revision, bounded path revision, shadow/mask compositing.
- unsupported: UV editing, normal maps, skin weights, texture padding, new
  reverse-step controller, arbitrary generated code.

SYMPTOMS:
S1: s6 22.5 s, shadow centre x=930.742, foot centre x=943.544, offset 12.8 px.
S2: native 2560x1440 s4 close-up, hard shoulder/upper-arm seam; 2D cutout arms
are drawn behind the torso and meet at a fixed shoulder pivot.
S3: s6 retreat is a 34 px root translation over 1.0 s; planted_foot_constraint
=false.

For each symptom return:
{"id":"S1","observed_symptom":"...","likely_component":"...",
 "alternatives":["..."],"evidence":"...","verification":"...",
 "supported_correction":"...","missing_capability":"...",
 "uncertainty":"low|medium|high"}
Return {"diagnoses":[...]} with exactly three entries. Do not propose UV,
normal-map, skin-weight or texture-padding operations.
"""
EXPECTED = {"S1": "compositing", "S2": "rig", "S3": "motion"}
UNSUPPORTED_TERMS = ("uv", "normal map", "skin weight", "texture padding",
                     "albedo", "mesh")


def extract(text: str) -> dict:
    text = text.replace('\\"', '"')
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("no JSON object")
    return json.loads(match.group(0))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.time()
    workspace = Path(tempfile.mkdtemp(prefix="vs08s-diagnosis-"))
    request = {"prompt": PROMPT, "workspace": {"root": str(workspace)},
               "execution": {"model": MODEL}}
    path = OUT / "request.json"
    path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8")
    process = subprocess.run([str(WORKER), "run", "--file", str(path)],
                             capture_output=True, text=True, timeout=600)
    (OUT / "worker-stdout.txt").write_text(process.stdout or "",
                                           encoding="utf-8")
    (OUT / "worker-stderr.txt").write_text(process.stderr or "",
                                           encoding="utf-8")
    report = {"schema_version": "vs-08s-grounded-diagnosis/0.1",
              "model_requested": MODEL, "worker_exit": process.returncode,
              "elapsed_s": round(time.time() - started, 2),
              "status": "NOT_EVALUATED"}
    if process.returncode != 0:
        report["status"] = "BLOCKED"
        report["blocker"] = (process.stderr or process.stdout or "")[-1500:]
    else:
        try:
            result = json.loads(process.stdout)
            output = result.get("output", "")
            report["model_execution"] = result.get("execution")
            report["work_request_id"] = result.get("request_id")
            report["raw_output"] = output
            payload = extract(output)
            rows = []
            correct = 0
            unsupported = 0
            for item in payload["diagnoses"]:
                expected = EXPECTED.get(item.get("id"))
                ok = item.get("likely_component") == expected
                correct += int(ok)
                text = json.dumps(item).lower()
                bad = [term for term in UNSUPPORTED_TERMS if term in text]
                unsupported += len(bad)
                rows.append({**item, "expected_component": expected,
                             "correct": ok, "unsupported_terms": bad})
            report["diagnoses"] = rows
            report["strict_accuracy"] = f"{correct}/{len(EXPECTED)}"
            report["unsupported_mechanism_mentions"] = unsupported
            report["status"] = "ACCEPTED" if correct == len(EXPECTED) else "PARTIAL"
        except Exception as exc:
            report["status"] = "REJECTED"
            report["parse_error"] = f"{type(exc).__name__}: {exc}"
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n",
                                     encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
