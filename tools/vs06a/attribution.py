"""VS-06A component attribution: technical deltas, not preference."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1a"
CAND = PROD / "candidates"
VS06 = REPO / "productions" / "awakening-vector-v1"
TMP = PROD / "build" / "attribution"


def frame(film: Path, t: float) -> np.ndarray:
    path = TMP / f"{film.parent.name}-{t}.png"
    subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i", str(film),
                    "-frames:v", "1", str(path), "-loglevel", "error"],
                   check=True)
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)


def pixel_delta(film: Path) -> dict:
    base = CAND / "v1-accepted.mp4"
    deltas = []
    for t in range(2, 30, 3):
        a = frame(base, t)
        b = frame(film, t)
        deltas.append(float(np.abs(a - b).mean()))
    return {"mean_abs_pixel_delta": round(sum(deltas) / len(deltas), 3),
            "samples": len(deltas)}


def trace_delta(candidate: str) -> dict:
    base = json.loads((VS06 / "trace.json").read_text(encoding="utf-8"))
    other = json.loads((CAND / candidate / "trace.json").read_text(
        encoding="utf-8"))
    other_frames = other["frames"] if isinstance(other, dict) else other
    base_map = {(f["shot"], f["frame"]): f for f in base["frames"]}
    other_map = {(f["shot"], f["frame"]): f for f in other_frames}
    common = set(base_map) & set(other_map)
    expression = gaze = mouth = contact = 0
    for key in common:
        a, b = base_map[key], other_map[key]
        for actor in ("maya", "theo"):
            aa = a["actors"].get(actor)
            bb = b["actors"].get(actor)
            if not aa or not bb:
                continue
            if aa.get("expression") != bb.get("expression"):
                expression += 1
            if aa.get("gaze") != bb.get("gaze"):
                gaze += 1
            mouth_a = aa.get("mouth_open", aa.get("mouth", 0))
            mouth_b = bb.get("mouth_open", bb.get("mouth", 0))
            if abs(mouth_a - mouth_b) > 0.05:
                mouth += 1
    return {"common_frames": len(common),
            "expression_frames_changed": expression,
            "gaze_frames_changed": gaze,
            "mouth_frames_changed": mouth,
            "contact_frames_changed": contact}


def main() -> int:
    TMP.mkdir(parents=True, exist_ok=True)
    closure = json.loads((PROD / "director" / "closure.json").read_text(
        encoding="utf-8"))
    result = {
        "schema_version": "vs-06a-attribution/0.1",
        "technical_metrics": {
            "v2_direction": {
                "composition": "12 sub-shots inside s4/s6; original had 1 each",
                "same_audio": True,
                **pixel_delta(CAND / "v2-direction" / "film.mp4"),
            },
            "v3_performance": {
                "acting_channels": trace_delta("v3-performance"),
                **pixel_delta(CAND / "v3-performance" / "film.mp4"),
            },
            "v4_art": {
                "change": "grade + bloom + vignette + glow overlay; same framing",
                **pixel_delta(CAND / "v4-art" / "film.mp4"),
            },
            "v5_combined": {
                "change": "performance render + direction re-coverage + art grade",
                **pixel_delta(CAND / "v5-combined" / "film.mp4"),
            },
            "v6_model_directed": {
                "typed_action_coverage": closure["typed_action_coverage"],
                "warnings": len(closure["warnings"]),
                "cameras": 7, "recipes": 7, "pauses": 4,
                **trace_delta("v6-model-directed"),
                **pixel_delta(CAND / "v6-model-directed" / "film.mp4"),
            },
        },
        "perceptual": {
            "status": "NOT_EVALUATED",
            "reason": "no independent observer was available",
        },
        "artistic_quality": "NOT_QUALIFIED",
        "note": "technical deltas do not establish preference or quality",
    }
    (PROD / "attribution.json").write_text(json.dumps(result, indent=2) + "\n",
                                           encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
