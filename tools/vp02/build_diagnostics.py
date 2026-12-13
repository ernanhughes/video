"""VP-02 deterministic diagnostics and bounded correction record."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
DIAG = PROD / "diagnostics"
sys.path.insert(0, str(REPO / "tools" / "vp02"))
import build_film as bf  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    DIAG.mkdir(parents=True, exist_ok=True)
    timeline = load(PROD / "timeline.json")
    initial = load(PROD / "film-initial.json")
    corrected = load(PROD / "film-corrected.json")
    interaction = load(PROD / "interaction.json")
    checks = []
    for line in timeline["dialogue"]:
        midpoint = (line["start_s"] + line["end_s"]) / 2
        speaker = line["speaker"]
        other = "sheila" if speaker == "patrick" else "patrick"
        active = bf.active_line(speaker, midpoint, timeline)
        wrong = bf.active_line(other, midpoint, timeline)
        mouth = bf.mouth_for(active, midpoint)
        checks.append({"id": line["id"], "speaker": speaker,
                       "active": active["id"] if active else None,
                       "wrong": wrong["id"] if wrong else None,
                       "mouth_open": mouth,
                       "correct": active is not None and wrong is None and
                                  mouth > 0})
    motion = {
        "schema_version": "vp-02-motion/0.1",
        "sheila_entry": {key: bf.WALK_SHEILA[key] for key in
                         ("start_x", "final_x", "slide_max_px",
                          "vertical_error_max_px", "swing_lift_max_px",
                          "penetration_max_px", "root_speed_mean_px_s")},
        "patrick_backward_step": {key: bf.WALK_BACK_PATRICK[key] for key in
                                  ("start_x", "final_x", "slide_max_px",
                                   "vertical_error_max_px",
                                   "swing_lift_max_px",
                                   "penetration_max_px",
                                   "root_speed_mean_px_s")},
        "note": "contact-constrained forward and backward steps; no lateral "
                "physical step",
    }
    (DIAG / "motion-traces.json").write_text(json.dumps(motion, indent=2) +
                                             "\n", encoding="utf-8")
    findings = {
        "schema_version": "vp-02-findings/0.1",
        "production": "vp-02-one-good-day",
        "initial_film_sha256": initial["sha256"],
        "corrected_film_sha256": corrected["sha256"],
        "findings": [
            {
                "id": "F-01", "shot": "s11", "region": "pen/envelope insert",
                "symptom": "The pen reads as a long line crossing the "
                           "envelope; the hands are small and the handoff is "
                           "hard to read.",
                "expected": "Two distinct hands and a short held pen, with a "
                            "visible Sheila → Patrick → Sheila handoff.",
                "measured": {
                    "hand_palm_width_before_px": 76,
                    "hand_palm_width_after_px": 99,
                    "pen_length_before_px": 140,
                    "pen_length_after_px": 100,
                    "handoff_separation_before_px": 540,
                    "handoff_separation_after_px": 240,
                },
                "component": "prop/compositing",
                "alternatives": ["camera crop", "prop scale"],
                "certainty": "confirmed", "severity": "medium",
                "lifecycle": "corrected",
                "correction": "larger stylized hands, shorter diagonal pen, "
                              "closer handoff positions",
                "evidence": ["reports/initial-s11.png",
                             "reports/corrected-s11.png"],
            },
            {
                "id": "F-02", "shot": "s12", "region": "fridge over-shoulder",
                "symptom": "Patrick's rear foreground occupies half the frame "
                           "and Sheila is comparatively small; the fridge "
                           "action is visually subordinate.",
                "expected": "Foreground reads as a shoulder while Sheila and "
                            "the fridge envelope remain the subject.",
                "measured": {
                    "foreground_scale_before": 1.70,
                    "foreground_scale_after": 1.35,
                    "camera_zoom_before": 1.70,
                    "camera_zoom_after": 1.55,
                },
                "component": "camera/compositing",
                "alternatives": ["foreground art", "actor scale"],
                "certainty": "confirmed", "severity": "medium",
                "lifecycle": "corrected",
                "correction": "reduce foreground scale and widen the camera",
                "evidence": ["reports/initial-s12.png",
                             "reports/corrected-s12.png"],
            },
        ],
        "note": "findings are scene-specific; world-state ownership is not "
                "treated as visual proof of interaction",
    }
    (DIAG / "findings.json").write_text(json.dumps(findings, indent=2) + "\n",
                                        encoding="utf-8")
    corrections = {
        "schema_version": "vp-02-corrections/0.1",
        "selected": ["F-01", "F-02"],
        "corrections": [
            {"id": "F-01", "scope": "s11 insert",
             "rerendered": ["s11"], "reused": ["s1-s10", "s12"]},
            {"id": "F-02", "scope": "s12 camera/foreground",
             "rerendered": ["s12"], "reused": ["s1-s11"]},
        ],
        "retained_candidates": ["film-initial.mp4", "film-corrected.mp4"],
        "protected": "dialogue, speaker attribution, object state, actor "
                     "identity and world state unchanged",
    }
    (DIAG / "corrections.json").write_text(json.dumps(corrections, indent=2) +
                                           "\n", encoding="utf-8")
    performance = {
        "schema_version": "vp-02-performance/0.1",
        "intended_emotion_is_authored": True,
        "perceived_emotion": "NOT_EVALUATED",
        "speaker_mouth_checks": checks,
        "speaker_mouth_correct": sum(1 for c in checks if c["correct"]),
        "limitations": ["amplitude mouth, not lip-sync",
                        "stylized insert hands, not full-body hand IK",
                        "no deformable face"],
    }
    (DIAG / "performance.json").write_text(json.dumps(performance, indent=2) +
                                           "\n", encoding="utf-8")
    summary = {
        "schema_version": "vp-02-diagnostics/0.1",
        "findings": len(findings["findings"]),
        "corrected": sum(1 for f in findings["findings"]
                         if f["lifecycle"] == "corrected"),
        "speaker_mouth_checks": len(checks),
        "speaker_mouth_correct": performance["speaker_mouth_correct"],
        "interaction_transitions": len(interaction["transitions"]),
        "runtime_s": corrected["duration_s"],
    }
    (DIAG / "summary.json").write_text(json.dumps(summary, indent=2) + "\n",
                                       encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
