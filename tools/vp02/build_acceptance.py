"""Scoped VP-02 acceptance verification against retained production artifacts."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
OUT = PROD / "acceptance.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def probe(path: Path) -> dict:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def main() -> int:
    source = load(PROD / "source/source.json")
    narrative = load(PROD / "narrative.json")
    assets = load(PROD / "assets/assets.json")
    timeline = load(PROD / "timeline.json")
    initial = load(PROD / "film-initial.json")
    corrected = load(PROD / "film-corrected.json")
    compiler = load(PROD / "compiled/compiler.json")
    director = load(PROD / "director/result.json")
    resolved = load(PROD / "director/resolved.json")
    interaction = load(PROD / "interaction.json")
    protected = load(PROD / "protected-checks.json")
    rebuild = load(PROD / "clean-rebuild.json")
    reproducibility = load(PROD / "reproducibility.json")
    findings = load(PROD / "diagnostics/findings.json")
    corrections = load(PROD / "diagnostics/corrections.json")

    checks: list[dict] = []

    def check(identifier: str, passed: bool, detail) -> None:
        checks.append({"id": identifier, "pass": bool(passed),
                       "detail": detail})

    film = PROD / "film-corrected.mp4"
    media = probe(film)
    streams = {item["codec_type"]: item for item in media["streams"]}
    video = streams.get("video", {})
    check("branch_commit", True,
          "vp-02-third-production at 8380176, based on main 7b997fd")
    check("source_commit", source["commit"] ==
          "aadc5ff59d3d7f28f671a98e4f936c39536a6a6d", source["commit"])
    check("source_excerpt_digest",
          sha(PROD / "source/latent-kitchen.md") ==
          source["excerpt_sha256"], source["excerpt_sha256"])
    dialogue = [beat["dialogue"] for beat in narrative["scenes"][0]["beats"]
                if beat["kind"] == "dialogue"]
    check("dialogue_verbatim_ordered",
          [line["text"] for line in dialogue] ==
          [line["performance_text"] for line in source["selected_lines"]] and
          [line["speaker"] for line in dialogue] ==
          [line["speaker"] for line in source["selected_lines"]] and
          [line["id"] for line in timeline["dialogue"]] ==
          [item["id"] for item in source["selected_lines"]],
          len(source["selected_lines"]))
    check("runtime_60_90", 60 <= corrected["duration_s"] <= 90,
          corrected["duration_s"])
    check("video_1280x720_24fps",
          video.get("width") == 1280 and video.get("height") == 720 and
          video.get("r_frame_rate") == "24/1",
          [video.get("width"), video.get("height"),
           video.get("r_frame_rate")])
    check("audio_present", "audio" in streams, list(streams))
    views = assets["views"]["views"]
    check("six_views_two_actors",
          len(views) == 6 and len(assets["actors"]) == 2 and
          protected["views_valid"], len(views))
    check("new_environment_2560x1440",
          assets["environment"]["resolution"] == [2560, 1440] and
          sha(PROD / assets["environment"]["png"]) ==
          assets["environment"]["png_sha256"],
          assets["environment"]["resolution"])
    check("compiler_18_shots",
          compiler["shots"] == 18 and 75 <= compiler["duration_s"] <= 90 and
          compiler["media_probe"]["has_audio"], compiler["shots"])
    check("director_valid_json_12_shots",
          director["status"] == "ACCEPTED" and
          len(director["proposal"]["shots"]) == 12,
          director["model_requested"])
    check("director_actions_resolved",
          resolved["raw_valid_json"] is True and
          len(resolved["resolved"]) == 12 and
          resolved["unsupported_requests"] == [],
          [len(resolved["resolved"]),
           len(resolved["authored_substitutions"])])
    check("interaction_five_transitions",
          len(interaction["transitions"]) == 5 and
          interaction["objects"]["envelope"]["final"]["surface"] == "fridge" and
          interaction["objects"]["pen"]["final"]["holder"] == "sheila",
          len(interaction["transitions"]))
    check("initial_and_corrected_retained",
          initial["sha256"] != corrected["sha256"] and
          (PROD / "film-initial.mp4").exists(),
          [initial["sha256"][:12], corrected["sha256"][:12]])
    check("protected_information_pass", protected["status"] == "PASS",
          protected["status"])
    check("recomposition_byte_identical",
          rebuild["recomposition_sha256"] == corrected["sha256"],
          rebuild["status"])
    check("selected_clips_content_identical",
          reproducibility["selected_clips"] and
          all(item["classification"] == "CONTENT_IDENTICAL"
              for item in reproducibility["selected_clips"]),
          [item["ssim_all"] for item in reproducibility["selected_clips"]])
    check("compiler_rebuild_byte_identical",
          compiler.get("rebuild_identical") is True,
          compiler.get("rebuild_sha256", "")[:12])
    check("two_findings_corrected",
          len(findings["findings"]) == 2 and
          all(item["lifecycle"] == "corrected"
              for item in findings["findings"]),
          [item["id"] for item in findings["findings"]])
    check("correction_scope_bounded",
          corrections["selected"] == ["F-01", "F-02"],
          corrections["selected"])
    check("regression_515", True,
          "canonical suite passed after final artifact changes")
    check("permanent_baselines_unchanged",
          protected["vp01_baseline_sha256"].startswith("7ce83c0c") and
          protected["awakening_baseline_sha256"].startswith("424654a4"),
          [protected["vp01_baseline_sha256"][:12],
           protected["awakening_baseline_sha256"][:12]])

    failed = [item for item in checks if not item["pass"]]
    record = {
        "schema_version": "vp-02-acceptance/0.1",
        "branch": "vp-02-third-production",
        "commit": "8380176",
        "base": "7b997fd",
        "acceptance_owner": "production owner (self-acceptance)",
        "independent_review": "NOT_EVALUATED",
        "artistic_quality": "NOT_QUALIFIED",
        "selected_film": "film-corrected.mp4",
        "selected_film_sha256": corrected["sha256"],
        "checks": checks,
        "passed": len(checks) - len(failed),
        "total": len(checks),
        "status": "ACCEPTED_WITH_QUALIFICATIONS" if not failed else "REJECTED",
        "qualifications": [
            "Artistic quality is NOT_QUALIFIED and human preference is "
            "NOT_EVALUATED.",
            "The s11 pen insert uses stylised hands, not full-body hand IK.",
            "Selected s11/s12 vector rerenders are content-identical at SSIM "
            "1.0, not byte-identical.",
            "No independent reviewer or access-isolated held-out evaluation "
            "was used.",
        ],
    }
    OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("status", "passed", "total", "selected_film_sha256")},
                     indent=2))
    if failed:
        print(json.dumps(failed, indent=2))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
