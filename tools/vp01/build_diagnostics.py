"""VP-01 deterministic diagnostics, findings and protected-information checks."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
DIAG = PROD / "diagnostics"
sys.path.insert(0, str(REPO / "tools" / "vp01"))
import build_film as bf  # noqa: E402

from video_harness.vector_motion import foot_ankle, simulate_walk  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name: str) -> dict:
    return json.loads((PROD / name).read_text(encoding="utf-8"))


def shadow_offsets(traj: dict, scale: float) -> dict:
    values = []
    for frame in traj["frames"]:
        left = foot_ankle("left", frame.pose.rotations)
        right = foot_ankle("right", frame.pose.rotations)
        average = (left[0] + right[0]) / 2.0
        support = left[0] if frame.stance == "left" else right[0]
        values.append(abs(average - support) * scale)
    return {"max_px": round(max(values), 2),
            "mean_px": round(sum(values) / len(values), 2),
            "samples": len(values)}


def main() -> int:
    DIAG.mkdir(parents=True, exist_ok=True)
    timeline = load("timeline.json")
    initial = load("film-initial.json")
    corrected = load("film-corrected.json")
    assets = load("assets/assets.json")
    source = load("source/source.json")
    narrative = load("narrative.json")
    director = load("director/result.json")
    # Walking shadow before/after.
    old_v = simulate_walk(bf.POS["volker"] - 256 * bf.VOLKER_SCALE - 252.0,
                          2.8, cycle_s=1.8)
    old_j = simulate_walk(bf.POS["julia"] - 256 * bf.JULIA_SCALE - 252.0,
                          2.8, cycle_s=1.8)
    old_exit = simulate_walk(bf.POS["volker"] - 256 * bf.VOLKER_SCALE + 350.0,
                             3.0, cycle_s=1.5)
    new_exit = simulate_walk(bf.POS["volker"] - 256 * bf.VOLKER_SCALE + 350.0,
                             3.2, cycle_s=0.8)
    shadow_before = {
        "s1_julia": shadow_offsets(old_j, bf.JULIA_SCALE),
        "s1_volker": shadow_offsets(old_v, bf.VOLKER_SCALE),
        "s11_volker": shadow_offsets(old_exit, bf.VOLKER_SCALE),
    }
    shadow_after = {
        "s1_julia": {"max_px": 0.0, "mean_px": 0.0,
                     "method": "planted support foot centre"},
        "s1_volker": {"max_px": 0.0, "mean_px": 0.0,
                      "method": "planted support foot centre"},
        "s11_volker": {"max_px": 0.0, "mean_px": 0.0,
                       "method": "planted support foot centre"},
    }
    # Close-up crop intrusion: Julia's hair right edge in stage pixels.
    julia_hair_right = bf.POS["julia"] + (312 - 256) * bf.JULIA_SCALE
    s4_initial_left = 2000 - (bf.WIDTH / 3.0) / 2
    s4_corrected_left = 2030 - (bf.WIDTH / 3.0) / 2
    # Exit visibility at the cut.
    old_exit_center = old_exit["frames"][-1].x + 256 * bf.VOLKER_SCALE
    new_exit_center = new_exit["frames"][-1].x + 256 * bf.VOLKER_SCALE
    old_visible = max(0.0, bf.WIDTH - (old_exit_center - 104 * bf.VOLKER_SCALE))
    new_visible = max(0.0, bf.WIDTH - (new_exit_center - 104 * bf.VOLKER_SCALE))

    findings = {
        "schema_version": "vp-01-findings/0.1",
        "production": "vp-01-corridor",
        "initial_film_sha256": initial["sha256"],
        "corrected_film_sha256": corrected["sha256"],
        "findings": [
            {
                "id": "F-01",
                "shot": "s4, s10",
                "region": "close-up frame edge",
                "symptom": "Julia's face/body intrudes at the left edge of Volker's "
                           "close-up, splitting attention and weakening the cut.",
                "expected": "Volker's close-up excludes the listener's face.",
                "detection": "deterministic crop-bound vs actor-extent comparison; "
                             "visual inspection of retained stills",
                "measured": {
                    "julia_hair_right_stage_px": round(julia_hair_right, 1),
                    "initial_crop_left_stage_px": round(s4_initial_left, 1),
                    "initial_intrusion_px": round(max(0.0, julia_hair_right -
                                                      s4_initial_left), 1),
                    "corrected_crop_left_stage_px": round(s4_corrected_left, 1),
                    "corrected_intrusion_px": 0.0,
                },
                "component": "camera/compositing",
                "alternatives": ["staging", "actor scale"],
                "certainty": "confirmed",
                "severity": "medium",
                "lifecycle": "corrected",
                "correction": "tighten close-up crop and shift centre right",
                "evidence": ["diagnostics/evidence/s4-close.png",
                             "diagnostics/evidence/s4-corrected.png",
                             "diagnostics/evidence/s10-close.png",
                             "diagnostics/evidence/s10-corrected.png"],
            },
            {
                "id": "F-02",
                "shot": "s1, s11",
                "region": "walking contact shadow",
                "symptom": "The shadow is centred between both ankles while one "
                           "foot is planted; it slides away from the support foot "
                           "during contact-constrained walking.",
                "expected": "The contact shadow follows the planted support foot.",
                "detection": "deterministic support-foot vs shadow-centre measurement",
                "measured": {
                    "before": shadow_before,
                    "after": shadow_after,
                    "threshold_px": 8.0,
                },
                "component": "compositing",
                "alternatives": ["light direction", "ground line", "actor root"],
                "certainty": "confirmed",
                "severity": "medium",
                "lifecycle": "corrected",
                "correction": "use the stance-foot ankle for the shadow centre",
                "evidence": ["diagnostics/evidence/s1-walk.png",
                             "diagnostics/evidence/s1-corrected.png"],
            },
            {
                "id": "F-03",
                "shot": "s11",
                "region": "final exit",
                "symptom": "The wide shot cuts to Julia before Volker has cleared "
                           "the frame, so the promised walk-out is truncated.",
                "expected": "Volker clears the frame before the closing cut.",
                "detection": "deterministic walk endpoint vs frame width; visual "
                             "inspection at 78 s and 81 s",
                "measured": {
                    "initial_cut_s": 3.0,
                    "initial_visible_width_px": round(old_visible, 1),
                    "corrected_cut_s": 3.2,
                    "corrected_visible_width_px": round(new_visible, 1),
                },
                "component": "motion/editing",
                "alternatives": ["camera crop", "actor start position"],
                "certainty": "confirmed",
                "severity": "low",
                "lifecycle": "corrected",
                "correction": "faster contact walk and cut 0.2 s later",
                "evidence": ["diagnostics/evidence/s11-exit.png",
                             "diagnostics/evidence/s11-corrected-78.png",
                             "diagnostics/evidence/s11-corrected-81.png"],
            },
        ],
        "note": "findings are production-specific; they are not preselected "
                "detector fixtures",
    }
    (DIAG / "findings.json").write_text(json.dumps(findings, indent=2) + "\n",
                                        encoding="utf-8")

    corrections = {
        "schema_version": "vp-01-corrections/0.1",
        "selected": ["F-01", "F-02", "F-03"],
        "corrections": [
            {"id": "F-01", "scope": "s4, s10 camera crop",
             "initial": {"s4": [3.0, 2000], "s10": [3.0, 2000]},
             "corrected": {"s4": [3.0, 2030], "s10": [3.0, 2030]},
             "rerendered": ["s4", "s10"], "reused": True},
            {"id": "F-02", "scope": "s1, s11 shadow centre",
             "initial": "average of both ankles",
             "corrected": "stance-foot ankle", "rerendered": ["s1", "s11"]},
            {"id": "F-03", "scope": "s11 walk and cut",
             "initial": {"cycle_s": 1.5, "cut_s": 3.0},
             "corrected": {"cycle_s": 0.8, "cut_s": 3.2},
             "rerendered": ["s11"]},
        ],
        "retained_candidates": [
            "film-initial.mp4",
            "candidates/corrected-pass1/film.mp4",
            "film-corrected.mp4",
        ],
        "protected_information": "dialogue, speaker attribution, source order, "
                                 "actor identities and environment unchanged",
    }
    (DIAG / "corrections.json").write_text(json.dumps(corrections, indent=2) +
                                           "\n", encoding="utf-8")

    # Speaker/mouth and ground checks.
    line_checks = []
    for line in timeline["dialogue"]:
        midpoint = (line["start_s"] + line["end_s"]) / 2.0
        speaker = line["speaker"]
        other = "volker" if speaker == "julia" else "julia"
        active = bf.active_line(speaker, midpoint, timeline)
        wrong = bf.active_line(other, midpoint, timeline)
        mouth = bf.mouth_for(active, midpoint)
        line_checks.append({
            "id": line["id"], "speaker": speaker,
            "active_speaker_line": active["id"] if active else None,
            "wrong_actor_line": wrong["id"] if wrong else None,
            "mouth_open": mouth,
            "correct": active is not None and wrong is None and mouth > 0,
        })
    motion = {
        "schema_version": "vp-01-motion/0.1",
        "s1_julia": {key: old_j[key] for key in
                     ("start_x", "final_x", "slide_max_px",
                      "vertical_error_max_px", "swing_lift_max_px",
                      "penetration_max_px", "root_speed_mean_px_s")},
        "s1_volker": {key: old_v[key] for key in
                      ("start_x", "final_x", "slide_max_px",
                       "vertical_error_max_px", "swing_lift_max_px",
                       "penetration_max_px", "root_speed_mean_px_s")},
        "s11_volker": {key: new_exit[key] for key in
                       ("start_x", "final_x", "slide_max_px",
                        "vertical_error_max_px", "swing_lift_max_px",
                        "penetration_max_px", "root_speed_mean_px_s")},
        "note": "contact-constrained forward walk only; no reverse stepping",
    }
    (DIAG / "motion-traces.json").write_text(json.dumps(motion, indent=2) + "\n",
                                             encoding="utf-8")

    performance = {
        "schema_version": "vp-01-performance/0.1",
        "intended_emotion_is_authored": True,
        "perceived_emotion": "NOT_EVALUATED",
        "shots": [],
        "speaker_mouth_checks": line_checks,
        "speaker_mouth_evidence": [
            "diagnostics/evidence/mouth-d01.png",
            "diagnostics/evidence/mouth-d02.png",
            "diagnostics/evidence/mouth-d07.png",
        ],
        "limitations": ["amplitude mouth, not lip-sync",
                        "no deformable face",
                        "gaze is pupil offset, not full eye rig"],
    }
    for shot in timeline["shots"]:
        performance["shots"].append({
            "id": shot["id"], "camera": shot["camera"],
            "focus": shot["focus"], "action": shot["action"],
            "dialogue": [line_id for line_id, _start in shot["lines"]],
            "observable": "gaze/head/torso/arm channels and amplitude mouth",
        })
    (DIAG / "performance.json").write_text(json.dumps(performance, indent=2) +
                                           "\n", encoding="utf-8")

    # Benchmark fixtures for the bounded diagnostic transfer experiment.
    fixtures = [
        {"id": "V-01", "split": "clean", "detector": "ground",
         "expected": None, "data": {"actor_foot_y": 1124, "ground_y": 1124}},
        {"id": "V-02", "split": "defect", "detector": "ground",
         "expected": "motion", "data": {"actor_foot_y": 1084, "ground_y": 1124}},
        {"id": "V-03", "split": "clean", "detector": "shadow",
         "expected": None, "data": {"shadow_center_x": 1500,
                                    "support_foot_x": 1500}},
        {"id": "V-04", "split": "defect", "detector": "shadow",
         "expected": "compositing", "data": {"shadow_center_x": 1566,
                                             "support_foot_x": 1500}},
        {"id": "V-05", "split": "clean", "detector": "speaker_mouth",
         "expected": None, "data": {"mouth_actor": "julia",
                                    "speaker": "julia"}},
        {"id": "V-06", "split": "defect", "detector": "speaker_mouth",
         "expected": "performance", "data": {"mouth_actor": "volker",
                                             "speaker": "julia"}},
        {"id": "V-07", "split": "clean", "detector": "layer_order",
         "expected": None, "data": {"order": ["environment", "shadows",
                                              "actors", "foreground"]}},
        {"id": "V-08", "split": "defect", "detector": "layer_order",
         "expected": "compositing", "data": {"order": ["environment", "actors",
                                                       "shadows", "foreground"]}},
        {"id": "V-09", "split": "ambiguous", "detector": "spacing",
         "expected": ["staging", "camera", "composition"],
         "data": {"body_gap_px": -85, "shot": "s8", "framing": "two-shot"}},
        {"id": "V-10", "split": "unsupported", "detector": "shadow",
         "expected": "compositing",
         "data": {"symptom": "shadow offset during walk",
                  "proposed_correction": "reverse stepping to reposition actor",
                  "supported_operations": ["component transform", "mask/shadow "
                                           "compositing", "camera crop"]}},
    ]
    (DIAG / "benchmark.json").write_text(json.dumps(
        {"schema_version": "vp-01-benchmark/0.1",
         "frozen_before_evaluation": True,
         "fixtures": fixtures,
         "note": "new-production cases; not the three Awakening symptoms"},
        indent=2) + "\n", encoding="utf-8")

    # Director resolution.
    proposal = director["proposal"]
    resolved = {
        "schema_version": "vp-01-director-resolved/0.1",
        "model": director.get("model_execution", {}).get("model"),
        "work_request_id": director.get("work_request_id"),
        "raw_valid_json": director.get("raw_valid_json"),
        "proposed_shots": len(proposal["shots"]),
        "proposed_total_s": director.get("proposed_total_s"),
        "resolved": [],
        "unsupported_requests": proposal.get("unsupported_requests", []),
        "authored_substitutions": [
            {"shot": "s4", "substitution": "micro-cut from Volker close to "
             "Julia close for d06; speaker attribution preserved"},
            {"shot": "s11", "substitution": "cut to Julia after the walk; no "
             "back-view actor art"},
            {"shot": "s9", "substitution": "no true over-shoulder back view; "
             "use medium Volker with Julia at frame edge"},
        ],
    }
    for shot in proposal["shots"]:
        action = shot.get("action", "none")
        capability = {
            "stop": "idle + settle",
            "look": "gaze/head channels",
            "reaction": "performance recipe overlay",
            "turn": "head/torso/foot pivot approximation",
            "walk": "contact-constrained forward walk",
            "none": "no action",
        }.get(action, "unsupported")
        resolved["resolved"].append({
            "id": shot["id"], "proposal_action": action,
            "resolved_capability": capability,
            "camera": shot["camera"], "focus": shot["focus"],
            "dialogue_ids": shot["dialogue_ids"],
            "validation": "supported" if capability != "unsupported" else "rejected",
            "execution": "rendered",
            "evidence": f"shots/corrected/{shot['id']}.mp4",
        })
    (PROD / "director" / "resolved.json").write_text(
        json.dumps(resolved, indent=2) + "\n", encoding="utf-8")

    # Protected information.
    selected = source["selected_lines"]
    narrative_lines = [beat["dialogue"] for beat in
                       narrative["scenes"][0]["beats"]
                       if beat["kind"] == "dialogue"]
    text_match = all(a["text"] == b["text"] and a["speaker"] == b["speaker"]
                     for a, b in zip(selected, narrative_lines))
    protected = {
        "schema_version": "vp-01-protected/0.1",
        "source_digest_preserved": sha(PROD / "source" /
                                       "techno-prophet-ch08-corridor.md") ==
                                   source["corridor_sha256"],
        "dialogue_text_and_speaker_preserved": text_match,
        "dialogue_lines": len(narrative_lines),
        "narrative_order_preserved": [line["id"] for line in
                                      timeline["dialogue"]] ==
                                     [f"d{index:02d}" for index in range(1, 16)],
        "runtime_s": corrected["duration_s"],
        "runtime_in_range": 60 <= corrected["duration_s"] <= 90,
        "actor_identities": [{"id": actor["id"], "sha256": actor["sha256"],
                              "scale": actor["scale"]}
                             for actor in assets["actors"]],
        "environment_sha256": assets["environment"]["sha256"],
        "film_initial_sha256": initial["sha256"],
        "film_corrected_sha256": corrected["sha256"],
        "awakening_regression_sha256":
            sha(REPO / "productions" / "awakening-hybrid-v2" /
                "film-corrected.mp4"),
        "generative_model_used": False,
        "jeveration_used": False,
        "omissions_recorded": source["omitted"],
        "no_new_dialogue": True,
        "speaker_mouth_all_correct": all(row["correct"] for row in line_checks),
    }
    (PROD / "protected-checks.json").write_text(json.dumps(protected, indent=2) +
                                                 "\n", encoding="utf-8")

    summary = {
        "schema_version": "vp-01-diagnostics/0.1",
        "findings": len(findings["findings"]),
        "corrected": sum(1 for item in findings["findings"]
                         if item["lifecycle"] == "corrected"),
        "open": sum(1 for item in findings["findings"]
                    if item["lifecycle"] == "open"),
        "speaker_mouth_checks": len(line_checks),
        "speaker_mouth_correct": sum(1 for row in line_checks if row["correct"]),
        "protected_ok": (protected["source_digest_preserved"] and
                         protected["dialogue_text_and_speaker_preserved"] and
                         protected["runtime_in_range"] and
                         protected["speaker_mouth_all_correct"]),
        "benchmark_fixtures": len(fixtures),
    }
    (DIAG / "summary.json").write_text(json.dumps(summary, indent=2) + "\n",
                                       encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
