"""VP-02 capability-grounded director call (one free Worker request)."""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
DIR = PROD / "director"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/mimo-v2.6-flash-free"

CAPABILITIES = """\
AVAILABLE PRODUCTION CAPABILITIES:
- 2D SVG cutout actors with 14 rigid joints; rigid group transforms.
- Patrick views: front, rear-three-quarter, rear. Sheila views: front,
  rear-three-quarter, rear.
- Facial channels: eye openness, eyebrow height/tilt, mouth curve, gaze offset,
  head/torso rotation, amplitude mouth. No lip-sync, no deformable face.
- Motion: forward contact-constrained walk, stop, turn, direction-aware
  backward step (step_back), cut-based restaging (restage_cut). True lateral
  stepping is NOT supported.
- Environment: persistent 2560x1440 kitchen at pre-dawn; window/rain, counter,
  sink, kettle, mug, table, chairs, fridge, sheep magnet, radiator, dog bed,
  coat, paper bag, leads. Camera is a 2D crop/zoom; no 3D orbit.
- Props: envelope, pen, paper bag. Visible object interaction is supported for
  the envelope/pen insert: writing, handoff, return, envelope to fridge.
- Audio: offline SAPI dialogue; 24 fps output; 1280x720.
UNSUPPORTED: 3D rotation, true lateral stepping, lip-sync, deformable face,
physical collision, complete-frame generative video.
"""


def main() -> int:
    DIR.mkdir(parents=True, exist_ok=True)
    dialogue = json.loads((PROD / "audio" / "dialogue.json").read_text(
        encoding="utf-8"))["lines"]
    (DIR / "dialogue.json").write_text(json.dumps({"lines": dialogue},
                                                   indent=2) + "\n",
                                       encoding="utf-8")
    prompt = f"""You are a film director for a deterministic 2D cutout production.
Return ONLY a JSON object. Do not use markdown.

SOURCE: LATENT by Ernan Hughes. Kitchen, pre-dawn rain. Two characters:
- Patrick Callaghan: exhausted, guarded, quietly asking for one ordinary day.
- Sheila Murphy: practical, wet from walking the dogs, trying not to hope.

SCENE: Patrick sits/stands at the kitchen table in the dark. Sheila enters with
two dog leads and a paper bag. Their exchange moves from tired banter to
Patrick's plea for one day, then Sheila writes a list on an old envelope and
fixes it to the fridge. A pen is handed from Sheila to Patrick and back; the
envelope is pinned under a sheep magnet. The scene ends with a single laugh and
Sheila looking away.

DIALOGUE (fixed order; durations include lead/tail silence):
{chr(10).join(f'{line["id"]} {line["speaker"]} {line["duration_s"]:.3f}s: {line["text"]}' for line in dialogue)}

{CAPABILITIES}

TASK: Propose 10-12 shots for a 68-78 second film. Preserve dialogue order and
speaker attribution. Use only supported capabilities. Include at least one
rear-view composition and one visible pen/envelope interaction. For each shot:
{{"id":"s1","duration_s":5.0,"camera":"wide|medium|two-shot|close|insert|over_shoulder",
 "focus":"patrick|sheila|both|environment|object",
 "actors":["patrick","sheila"],"dialogue_ids":["d01"],
 "action":"walk|stop|turn|look|reaction|step_back|restage_cut|object|none",
 "composition":"short description","performance_note":"observable behaviour"}}

Return {{"title":"One Good Day","shots":[...],
 "performance_notes":["..."],"unsupported_requests":[]}}.
Durations must sum to 68-78 seconds. Do not invent dialogue.
"""
    request = {"prompt": prompt, "workspace": {"root": str(DIR)},
               "execution": {"model": MODEL}}
    (DIR / "request.json").write_text(json.dumps(request, indent=2) + "\n",
                                      encoding="utf-8")
    started = time.time()
    process = subprocess.run([str(WORKER), "run", "--file",
                              str(DIR / "request.json")],
                             capture_output=True, text=True, timeout=900)
    (DIR / "worker-stdout.txt").write_text(process.stdout or "",
                                           encoding="utf-8")
    (DIR / "worker-stderr.txt").write_text(process.stderr or "",
                                           encoding="utf-8")
    record = {"schema_version": "vp-02-director/0.1",
              "model_requested": MODEL,
              "worker_exit": process.returncode,
              "elapsed_s": round(time.time() - started, 2),
              "status": "NOT_EVALUATED"}
    if process.returncode != 0:
        record["status"] = "BLOCKED"
        record["blocker"] = (process.stderr or process.stdout or "")[-1500:]
        (DIR / "result.json").write_text(json.dumps(record, indent=2) + "\n",
                                         encoding="utf-8")
        print(json.dumps(record, indent=2))
        return 0
    try:
        envelope = json.loads(process.stdout)
        output = envelope.get("output", "")
        record["work_request_id"] = envelope.get("request_id")
        record["model_execution"] = envelope.get("execution")
        record["raw_output"] = output
        cleaned = re.sub(r"^```(?:json)?\s*", "", output.strip())
        cleaned = re.sub(r"\s*```$", "", cleaned)
        payload = json.loads(cleaned)
        record["proposal"] = payload
        record["raw_valid_json"] = cleaned == output.strip()
        shots = payload.get("shots", [])
        total = sum(float(shot.get("duration_s", 0)) for shot in shots)
        record["shot_count"] = len(shots)
        record["proposed_total_s"] = round(total, 2)
        allowed = {"walk", "stop", "turn", "look", "reaction", "step_back",
                   "restage_cut", "object", "none"}
        record["unsupported_actions"] = [
            shot for shot in shots if shot.get("action") not in allowed]
        record["status"] = ("ACCEPTED" if 10 <= len(shots) <= 12 and
                            68 <= total <= 78 and
                            not record["unsupported_actions"] else "PARTIAL")
    except Exception as exc:
        record["status"] = "REJECTED"
        record["parse_error"] = f"{type(exc).__name__}: {exc}"
    (DIR / "result.json").write_text(json.dumps(record, indent=2) + "\n",
                                     encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("status", "worker_exit", "elapsed_s", "shot_count",
                       "proposed_total_s", "raw_valid_json")
                      if key in record}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
