"""VP-01 capability-grounded model director (one free Worker call)."""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
DIR = PROD / "director"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/mimo-v2.6-flash-free"

CAPABILITIES = """\
AVAILABLE CAPABILITIES (actual implementation):
- 2D SVG cutout actors with 14 rigid joints: root, hips, torso, head,
  two upper arms, two forearms, two thighs, two shins, two feet.
- Supported actor channels: whole-actor translation, joint rotation, gaze
  offset, eyebrow expression (neutral/concerned/surprised/happy/tense),
  mouth open (amplitude-driven, not lip-sync), emblem visibility.
- Supported actions: contact-constrained forward walk, stop, turn in place,
  look/gaze, reach (2D IK), reaction overlay. No reverse stepping, no
  physical collision, no true 3D orientation, no deformable face.
- Environment: persistent 2D vector corridor with floor, doors, bench, large
  window, eucalyptus/lawn, foreground pillar. Camera is a 2D crop/zoom of a
  native 2560x1440 stage; no 3D camera rotation.
- Audio: offline Windows SAPI voices; exact dialogue lines; one speaker per
  line; amplitude mouth activity only.
- Editing: cuts, static frames, 2D push-in via crop, no transitions except cut.
UNSUPPORTED: UV maps, normal maps, skin weights, mesh deformation, texture
padding, lip-sync, reverse stepping, physical collision, 3D camera orbit,
complete-frame generative synthesis.
"""

DIR.mkdir(parents=True, exist_ok=True)
(DIR / "dialogue.json").write_text(
    (PROD / "audio" / "dialogue.json").read_text(encoding="utf-8"),
    encoding="utf-8")

PROMPT = f"""You are a film director for a deterministic 2D cutout production.
Return ONLY a JSON object. Do not use markdown.

SOURCE: Techno Prophet, chapter 8, corridor excerpt. Two characters:
- Julia Chen: research interpreter; controlled, precise; carries a notebook.
- Victor Volker: senior operator; calm, exact, owns the room; silver hair,
  charcoal suit.

SCENE: university corridor outside a lecture hall, late afternoon. A large
window overlooks eucalyptus and lawn. Volker stops at the window; Julia stands
a half-step behind. Students remain offscreen in the lecture hall. The exchange
moves from technical explanation to a quiet threat. Volker walks away at the
end; Julia remains.

DIALOGUE (fixed order; durations include lead/tail silence):
{chr(10).join(f'{line["id"]} {line["speaker"]} {line["duration_s"]:.3f}s: {line["text"]}' for line in json.loads((DIR / "dialogue.json").read_text(encoding="utf-8"))["lines"])}

{CAPABILITIES}

TASK: Propose 10-12 shots for a 72-84 second film. Preserve dialogue order and
speaker attribution. Use only the capabilities above. For each shot return:
{{"id":"s1","duration_s":5.0,"camera":"wide|medium|two-shot|close|insert",
 "focus":"julia|volker|both|environment","actors":["julia","volker"],
 "dialogue_ids":["d01"],"action":"walk|stop|turn|look|reaction|none",
 "composition":"short description","performance_note":"observable behaviour"}}

Return:
{{"title":"The Corridor","shots":[...],
 "performance_notes":["..."],"unsupported_requests":[]}}
The shot durations should sum to 72-84 seconds. Do not invent dialogue.
Do not propose unsupported operations. If a source beat cannot be expressed,
put it in unsupported_requests rather than pretending.
"""


def repair(text: str) -> tuple[str, list[str]]:
    steps: list[str] = []
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
        steps.append("removed markdown fence")
    cleaned = cleaned.replace("\u201c", '"').replace("\u201d", '"')
    cleaned = cleaned.replace("\u2019", "'")
    return cleaned, steps


def main() -> int:
    # Dialogue metadata was copied next to the request at module load.
    request = {"prompt": PROMPT,
               "workspace": {"root": str(DIR)},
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
    record = {"schema_version": "vp-01-director/0.1",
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
        cleaned, steps = repair(output)
        record["repair_steps"] = steps
        payload = json.loads(cleaned)
        record["proposal"] = payload
        record["raw_valid_json"] = not steps and cleaned == output.strip()
        shots = payload.get("shots", [])
        total = sum(float(shot.get("duration_s", 0)) for shot in shots)
        record["shot_count"] = len(shots)
        record["proposed_total_s"] = round(total, 2)
        allowed = {"walk", "stop", "turn", "look", "reaction", "none"}
        unsupported = [shot for shot in shots
                       if shot.get("action") not in allowed]
        record["unsupported_actions"] = unsupported
        record["status"] = ("ACCEPTED" if 10 <= len(shots) <= 12
                            and 72 <= total <= 84 and not unsupported
                            else "PARTIAL")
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
