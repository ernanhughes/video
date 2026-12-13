"""VP-01 diagnostic transfer: one capability-grounded free Worker call."""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
DIAG = PROD / "diagnostics"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/mimo-v2.6-flash-free"

CAPABILITIES = """\
ACTUAL PRODUCTION REPRESENTATION:
- 2D SVG cutout actors, 14 rigid joints; rigid group transforms; no mesh,
  UV, normal map, skin weight or texture padding.
- Supported: component transform, joint rotation, gaze offset, eyebrow
  expression, amplitude mouth, visibility, layer reorder, camera crop/zoom,
  foot-relative shadow compositing, contact-constrained forward walk.
- Unsupported: reverse stepping, lip-sync, deformable face, physical
  collision, full 3D orientation, complete-frame generative synthesis.
- Environment: 2560x1440 vector stage; camera is a 2D crop/zoom.
- Audio: one speaker per line; amplitude mouth only.
"""


def build_prompt(fixtures: list[dict]) -> str:
    return f"""You are a production defect diagnostician. Return ONLY JSON.
You see measurements, not images. Ground every conclusion in the actual
representation and supported operations.

{CAPABILITIES}

FIXTURES:
{json.dumps(fixtures, indent=2)}

For each fixture return:
{{"id":"V-01","defect":true,"component":"motion|compositing|performance|artwork|staging|camera|none",
 "acceptable_components":["..."],"supported_correction":"...",
 "missing_capability":"...","uncertainty":"low|medium|high","abstain":false}}

Rules:
- Clean controls must be reported as no defect.
- If the cause is ambiguous, list acceptable components and set uncertainty.
- Do not propose reverse stepping, UV, normal maps, skin weights, texture
  padding, lip-sync, physical collision or 3D orbit.
- For V-10, reject the proposed unsupported correction and name the missing
  capability.
Return {{"diagnoses":[...]}} with exactly ten entries.
"""


def repair(text: str) -> tuple[str, list[str]]:
    steps = []
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        steps.append("removed markdown fence")
    cleaned = cleaned.replace("\u201c", '"').replace("\u201d", '"')
    return cleaned, steps


def main() -> int:
    benchmark = json.loads((DIAG / "benchmark.json").read_text(encoding="utf-8"))
    fixtures = benchmark["fixtures"]
    request = {"prompt": build_prompt(fixtures),
               "workspace": {"root": str(DIAG / "transfer")},
               "execution": {"model": MODEL}}
    out = DIAG / "transfer"
    out.mkdir(parents=True, exist_ok=True)
    (out / "request.json").write_text(json.dumps(request, indent=2) + "\n",
                                      encoding="utf-8")
    started = time.time()
    process = subprocess.run([str(WORKER), "run", "--file",
                              str(out / "request.json")],
                             capture_output=True, text=True, timeout=900)
    (out / "worker-stdout.txt").write_text(process.stdout or "",
                                           encoding="utf-8")
    (out / "worker-stderr.txt").write_text(process.stderr or "",
                                           encoding="utf-8")
    report = {"schema_version": "vp-01-diagnostic-transfer/0.1",
              "model_requested": MODEL, "worker_exit": process.returncode,
              "elapsed_s": round(time.time() - started, 2),
              "status": "NOT_EVALUATED"}
    if process.returncode != 0:
        report["status"] = "BLOCKED"
        report["blocker"] = (process.stderr or process.stdout or "")[-1500:]
        (out / "result.json").write_text(json.dumps(report, indent=2) + "\n",
                                         encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0
    try:
        envelope = json.loads(process.stdout)
        raw = envelope.get("output", "")
        report["work_request_id"] = envelope.get("request_id")
        report["model_execution"] = envelope.get("execution")
        report["raw_output"] = raw
        cleaned, steps = repair(raw)
        report["repair_steps"] = steps
        payload = json.loads(cleaned)
        report["raw_valid_json"] = not steps
        expected = {item["id"]: item for item in fixtures}
        rows = []
        for item in payload["diagnoses"]:
            fixture = expected.get(item.get("id"))
            if fixture is None:
                continue
            exp = fixture["expected"]
            defect = bool(item.get("defect"))
            if exp is None:
                defect_ok = not defect
                component_ok = not defect or item.get("component") in (
                    "none", "null", None)
            elif isinstance(exp, list):
                defect_ok = defect
                component_ok = item.get("component") in exp or any(
                    candidate in exp for candidate in
                    item.get("acceptable_components", []))
            else:
                defect_ok = defect
                component_ok = item.get("component") == exp
            correction = (item.get("supported_correction", "") + " " +
                          item.get("missing_capability", "")).lower()
            unsupported = [term for term in
                           ("reverse", "uv", "normal map", "skin weight",
                            "texture padding", "lip-sync", "collision",
                            "3d orbit") if term in correction]
            actionable = bool(item.get("supported_correction")) and not unsupported
            if fixture["id"] == "V-10":
                unsupported_ok = ("reverse" not in
                                  item.get("supported_correction", "").lower()
                                  and "reverse" in
                                  item.get("missing_capability", "").lower())
            else:
                unsupported_ok = True
            rows.append({**item, "expected": exp, "defect_ok": defect_ok,
                         "component_ok": component_ok,
                         "actionable": actionable,
                         "unsupported_terms": unsupported,
                         "unsupported_correction_handled": unsupported_ok})
        report["diagnoses"] = rows
        report["defect_accuracy"] = f"{sum(1 for r in rows if r['defect_ok'])}/{len(fixtures)}"
        report["strict_component_accuracy"] = (
            f"{sum(1 for r in rows if r['component_ok'])}/{len(fixtures)}")
        report["actionable_count"] = sum(1 for r in rows if r["actionable"])
        report["unsupported_terms_total"] = sum(
            len(r["unsupported_terms"]) for r in rows)
        report["v10_unsupported_handled"] = next(
            (r["unsupported_correction_handled"] for r in rows
             if r["id"] == "V-10"), False)
        report["abstentions"] = sum(1 for r in rows if r.get("abstain"))
        report["status"] = ("ACCEPTED" if report["defect_accuracy"] ==
                            f"{len(fixtures)}/{len(fixtures)}" and
                            report["strict_component_accuracy"] ==
                            f"{len(fixtures)}/{len(fixtures)}" and
                            report["v10_unsupported_handled"]
                            else "PARTIAL")
    except Exception as exc:
        report["status"] = "REJECTED"
        report["parse_error"] = f"{type(exc).__name__}: {exc}"
    (out / "result.json").write_text(json.dumps(report, indent=2) + "\n",
                                     encoding="utf-8")
    print(json.dumps({key: report[key] for key in
                      ("status", "worker_exit", "elapsed_s",
                       "defect_accuracy", "strict_component_accuracy",
                       "actionable_count", "unsupported_terms_total",
                       "v10_unsupported_handled", "raw_valid_json")
                      if key in report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
