"""VS-08 actual production findings with frame evidence."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v2"
SOURCE = REPO / "productions" / "awakening-hybrid-v1"
OUT = PROD / "diagnostics"
EVIDENCE = OUT / "evidence"
sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs06a"))
import build_candidates as bc  # noqa: E402
from video_harness.vector_motion import foot_ankle  # noqa: E402


def frame(t: float, name: str) -> str:
    path = EVIDENCE / name
    subprocess.run(["ffmpeg", "-y", "-ss", str(t), "-i",
                    str(SOURCE / "film.mp4"), "-frames:v", "1", str(path),
                    "-loglevel", "error"], check=True)
    return f"diagnostics/evidence/{name}"


def shadow_measure(t: float) -> dict:
    pose, x, _ = bc.performance_pose("maya", "s6", t, False, [], bc.LINE_START)
    left = foot_ankle("left", pose.rotations)
    right = foot_ankle("right", pose.rotations)
    scale = bc.bf.MAYA_SCALE
    foot_center = ((x + left[0] * scale) + (x + right[0] * scale)) / 2
    root_center = x + 256 * scale
    return {"foot_center_x": round(foot_center, 3),
            "shadow_center_x": round(root_center, 3),
            "offset_px": round(abs(foot_center - root_center), 3)}


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    findings = [
        {
            "id": "F-01", "production": "awakening-hybrid-v1", "shot": "s4",
            "frames": "13.0–13.4 s", "coordinate_space": "1280 stage",
            "region": "Maya shoulder / upper arm",
            "symptom": "Native close-up exposes a hard shoulder seam and flat "
                       "arm/torso join.",
            "expected": "Shoulder and sleeve read as one garment; no dark gap.",
            "evidence": [frame(13.0, "F-01-shoulder.png")],
            "detection": "visual inspection at native close-up",
            "severity": "medium", "certainty": "confirmed",
            "component": "rig/artwork",
            "alternatives": ["lighting", "arm draw order", "camera crop"],
            "verification": "shoulder-cap revision attempted; rejected as a "
                            "new visible artifact; original retained",
            "lifecycle": "rejected", "correction": "none",
        },
        {
            "id": "F-02", "production": "awakening-hybrid-v1", "shot": "s6",
            "frames": "22.5 s", "coordinate_space": "1280 stage",
            "region": "Maya ground shadow",
            "symptom": "Shadow is centred on the actor root while the braced "
                       "feet have shifted; the contact cue is displaced.",
            "expected": "Shadow follows the visible foot support area.",
            "evidence": [frame(22.5, "F-02-shadow.png")],
            "detection": "deterministic foot-center vs shadow-center measurement",
            "measured": shadow_measure(0.5),
            "severity": "medium", "certainty": "confirmed",
            "component": "compositing",
            "alternatives": ["light direction", "ground line", "actor root"],
            "verification": "foot-relative shadow revision; measure alignment",
            "lifecycle": "diagnosed", "correction": "B",
        },
        {
            "id": "F-04", "production": "awakening-hybrid-v1", "shot": "s6",
            "frames": "22.1–23.0 s", "coordinate_space": "1280 stage",
            "region": "desk front / Maya lower body",
            "symptom": "The desk-front foreground object was deliberately "
                       "excluded from the H4 mask; Maya's lower body does not "
                       "occlude behind it.",
            "expected": "Foreground desk edge occludes the actor where it "
                        "should, without hiding the terminal hand.",
            "evidence": [frame(22.5, "F-04-desk.png")],
            "detection": "layer/mask inspection",
            "measured": {"desk_front_mask": "excluded in H4"},
            "severity": "low", "certainty": "confirmed",
            "component": "compositing",
            "alternatives": ["actor position", "camera crop"],
            "verification": "Blender desk-front mask; hand remains visible",
            "lifecycle": "diagnosed", "correction": "C",
        },
        {
            "id": "F-03", "production": "awakening-hybrid-v1", "shot": "s6",
            "frames": "22.1–23.0 s", "coordinate_space": "1280 stage",
            "region": "retreat",
            "symptom": "Retreat is a 34 px root translation with braced legs; "
                       "feet are not contact-constrained.",
            "expected": "Planted-foot support phases during the step back.",
            "evidence": [frame(23.0, "F-03-retreat.png")],
            "detection": "motion specification / trace",
            "measured": {"root_displacement_px": 34, "duration_s": 1.0,
                         "planted_foot_constraint": False},
            "severity": "high", "certainty": "confirmed",
            "component": "motion",
            "alternatives": ["camera cut", "actor scale"],
            "verification": "reverse contact-step attempt or explicit limitation",
            "lifecycle": "diagnosed", "correction": "A",
        },
    ]
    (OUT / "findings.json").write_text(json.dumps({
        "schema_version": "vs-08-findings/0.1",
        "production": "awakening-hybrid-v1",
        "film_sha256": "2941998158e298148dbf56c17741908c2bd96cf084df159e860fffb2a930dd6c",
        "findings": findings,
        "note": "symptom and diagnosis are separate fields; alternatives and "
                "certainty are retained",
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(findings, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
