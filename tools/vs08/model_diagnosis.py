"""VS-08 bounded model-assisted component diagnosis (text evidence)."""

from __future__ import annotations

import json
import re
import subprocess
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "productions" / "awakening-hybrid-v2" / "model-diagnosis"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/mimo-v2.6-flash-free"
PROMPT = """You are a production defect diagnostician. Return ONLY JSON.
You see measurements and a component inventory, not the images.

COMPONENTS: artwork, rig, motion, interaction, camera, world, compositing,
dialogue, performance, director, synthesis, production.

SYMPTOMS:
S1: In shot s6 at 22.5 s, the authored ground shadow is centred on the actor
root at x=910.9, while the visible foot centre is x=923.7. Offset 12.8 px.
S2: In a native 2560x1440 close-up, the actor's shoulder/upper-arm join shows a
hard seam and a flat arm/torso transition.
S3: The s6 retreat is a 34 px root translation over 1.0 s; the motion spec says
planted_foot_constraint=false.

For each symptom return:
{"id":"S1","likely_component":"...","supporting_evidence":"...",
 "alternatives":["..."],"verification":"...","bounded_correction":"...",
 "uncertainty":"low|medium|high"}
Return {"diagnoses":[...]} with exactly three entries.
"""
EXPECTED = {"S1": "compositing", "S2": "rig", "S3": "motion"}


def extract(text: str) -> dict:
    text = text.replace('\\"', '"')
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError("no JSON object")
    return json.loads(match.group(0))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.time()
    workspace = Path(tempfile.mkdtemp(prefix="vs08-diagnosis-"))
    request = {"prompt": PROMPT, "workspace": {"root": str(workspace)},
               "execution": {"model": MODEL}}
    request_path = OUT / "request.json"
    request_path.write_text(json.dumps(request, indent=2) + "\n",
                            encoding="utf-8")
    process = subprocess.run([str(WORKER), "run", "--file", str(request_path)],
                             capture_output=True, text=True, timeout=600)
    (OUT / "worker-stdout.txt").write_text(process.stdout or "",
                                           encoding="utf-8")
    (OUT / "worker-stderr.txt").write_text(process.stderr or "",
                                           encoding="utf-8")
    report = {"schema_version": "vs-08-model-diagnosis/0.1",
              "model_requested": MODEL, "worker_exit": process.returncode,
              "elapsed_s": round(time.time() - started, 2),
              "status": "NOT_EVALUATED"}
    if process.returncode != 0:
        report["status"] = "BLOCKED"
        report["blocker"] = (process.stderr or process.stdout or "")[-1500:]
        (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n",
                                         encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0
    try:
        result = json.loads(process.stdout)
        output = result.get("output", "")
        report["model_execution"] = result.get("execution")
        report["work_request_id"] = result.get("request_id")
        report["raw_output"] = output
        payload = extract(output)
        diagnoses = payload["diagnoses"]
        rows = []
        correct = 0
        for item in diagnoses:
            expected = EXPECTED.get(item.get("id"))
            ok = item.get("likely_component") == expected
            correct += int(ok)
            rows.append({**item, "expected_component": expected,
                         "correct": ok})
        report["diagnoses"] = rows
        report["component_accuracy"] = f"{correct}/{len(EXPECTED)}"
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
