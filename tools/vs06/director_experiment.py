"""VS-06: bounded model-assisted director experiment.

One free OpenCode route is called through Worker with the frozen seven-beat
narrative, the actual capability inventory and a strict JSON schema. The
proposal is validated with the existing DirectorProposal seam; rejected output
is retained. The deterministic film never depends on this run.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time
from pathlib import Path

from video_harness.compiler import (BeatExport, CharacterExport,
                                    DialogueLine, NarrativeExport,
                                    SceneExport)
from video_harness.director import (DirectorProposal,
                                    validate_director_proposal)
from video_harness.performance_recipes import RECIPES

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1"
OUT = PROD / "director"
WORKER = Path("C:/Projects/worker/worker.cmd")
MODEL = "opencode/seaglass-alpha-free"

BEATS = [
    ("beat-1", "Establish the laboratory; Maya works at the terminal; idle.",
     "", "static"),
    ("beat-2", "Theo enters through the east doorway carrying a tablet.",
     "", "static"),
    ("beat-3", "Theo approaches the terminal and stops.",
     "", "static"),
    ("beat-4", "Maya and Theo exchange the three scheduled dialogue lines.",
     "dialogue", "static"),
    ("beat-5", "The terminal changes pattern autonomously.",
     "", "static"),
    ("beat-6", "Both engineers react and step back; Theo speaks.",
     "dialogue", "static"),
    ("beat-7", "Camera approaches the terminal; the pattern holds.",
     "", "push_in"),
]

PROMPT = """You are the cinematic and performance director for a short 2D vector film.
Return ONLY one JSON object, with no prose and no code fences.

FROZEN STORY (authoritative; do not invent dialogue or facts):
Maya is working late in the AI laboratory when the terminal begins updating
itself. Theo enters through the east doorway carrying a service tablet and
crosses to the terminal. They exchange three lines about the unscheduled
activity. The terminal display changes pattern twice. Both engineers step back
from the desk as the camera moves closer to the screen.

CHARACTERS: maya (night-shift uniform, Zira voice), theo (teal field vest,
glasses, tablet, David voice).

DIALOGUE, exact, already recorded:
1. Maya: "The terminal started updating itself."
2. Theo: "Nothing is scheduled. Show me."
3. Maya: "There is no log."
4. Theo: "Step back from the desk."

BEATS (cover every beat exactly once):
beat-1 establish lab / Maya at terminal / idle
beat-2 Theo enters through doorway
beat-3 Theo approaches terminal
beat-4 three-line dialogue exchange
beat-5 terminal changes pattern autonomously
beat-6 both react and step back; Theo line 4
beat-7 push-in on terminal; pattern holds

AVAILABLE CAPABILITIES:
cameras: static, push_in (2D crop/scale only; not 3D rotation)
motions: none, walk, reach, turn, look, reaction
performance recipes: attentive_listening, guarded_listening, discovery,
concern, concealed_fear, hesitation, reassurance
The terminal transition is AUTONOMOUS in the source. Do not make it depend on
a hand press. Do not add characters, objects, dialogue or camera types.

Return this exact schema:
{
  "version": "0.1",
  "shot_groups": [["beat-1"], ["beat-2"], ["beat-3"], ["beat-4"],
                  ["beat-5"], ["beat-6"], ["beat-7"]],
  "camera_by_beat": {"beat-1": "static", "...": "..."},
  "motion_by_beat": {"beat-1": "none", "...": "..."},
  "pauses_s": {"beat-4": 0.0},
  "reaction_beat_ids": ["beat-6"],
  "performance_by_beat": {"beat-4": "concern", "...": "..."},
  "rationale": "one short paragraph"
}
"""


def narrative() -> NarrativeExport:
    beats = []
    for beat_id, summary, kind, _camera in BEATS:
        if kind == "dialogue":
            beats.append(BeatExport(
                id=beat_id, kind="dialogue", summary=summary,
                dialogue=DialogueLine(speaker="maya",
                                      text="The terminal started updating itself."),
                hold_s=2.0))
        else:
            beats.append(BeatExport(id=beat_id, kind="action", summary=summary,
                                    hold_s=2.0))
    return NarrativeExport(
        production_id="awakening-vs06", title="The Awakening",
        characters=[CharacterExport(id="CHAR-VS06-MAYA", name="Maya",
                                    voice="Microsoft Zira Desktop"),
                    CharacterExport(id="CHAR-VS06-THEO", name="Theo",
                                    voice="Microsoft David Desktop")],
        scenes=[SceneExport(id="lab", location="AI laboratory",
                            time_of_day="night", beats=beats)])


def extract_json(text: str) -> dict:
    cleaned = text.strip()
    cleaned = cleaned.replace("\\\"", "\"")
    match = re.search(r"\{.*\}", cleaned, re.S)
    if not match:
        raise ValueError("no JSON object found in model output")
    return json.loads(match.group(0))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.time()
    workspace = Path(tempfile.mkdtemp(prefix="vs06-director-"))
    request = {
        "prompt": PROMPT,
        "workspace": {"root": str(workspace)},
        "execution": {"model": MODEL},
    }
    request_path = OUT / "request.json"
    request_path.write_text(json.dumps(request, indent=2) + "\n",
                            encoding="utf-8")
    process = subprocess.run(
        [str(WORKER), "run", "--file", str(request_path)],
        capture_output=True, text=True, timeout=600)
    (OUT / "worker-stdout.txt").write_text(process.stdout or "",
                                           encoding="utf-8")
    (OUT / "worker-stderr.txt").write_text(process.stderr or "",
                                           encoding="utf-8")
    report: dict = {
        "schema_version": "vs-06-director/0.1",
        "model_requested": MODEL,
        "worker_exit": process.returncode,
        "elapsed_s": round(time.time() - started, 2),
        "workspace": "temporary empty workspace",
        "status": "NOT_EVALUATED",
        "model_execution": None,
        "validation": None,
    }
    if process.returncode != 0:
        report["status"] = "BLOCKED"
        report["blocker"] = (process.stderr or process.stdout or "")[-2000:]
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
    except json.JSONDecodeError:
        output = process.stdout
        report["raw_output"] = output
    try:
        payload = extract_json(output)
        (OUT / "proposal-raw.json").write_text(
            json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        proposal = DirectorProposal.model_validate(payload)
        validation = validate_director_proposal(narrative(), proposal)
        report["validation"] = validation.model_dump()
        recipe_errors = []
        performance = payload.get("performance_by_beat", {})
        for beat_id, recipe in performance.items():
            if recipe not in RECIPES:
                recipe_errors.append(f"{beat_id}: unknown recipe {recipe!r}")
            if beat_id not in {beat[0] for beat in BEATS}:
                recipe_errors.append(f"unknown performance beat {beat_id!r}")
        report["performance_validation"] = {
            "proposal": performance, "errors": recipe_errors,
            "accepted": not recipe_errors,
        }
        report["status"] = ("ACCEPTED" if validation.accepted
                            and not recipe_errors else "REJECTED")
    except Exception as exc:
        report["status"] = "REJECTED"
        report["parse_error"] = f"{type(exc).__name__}: {exc}"
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n",
                                     encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
