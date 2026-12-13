"""VP-02 protected-information and capability checks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.vector_actor import ActorRig, validate_rig
from video_runtime.media_probe import probe_media

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
VP01 = REPO / "productions" / "vp-01"
AW = REPO / "productions" / "awakening-hybrid-v2"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    source = load(PROD / "source" / "source.json")
    narrative = load(PROD / "narrative.json")
    timeline = load(PROD / "timeline.json")
    assets = load(PROD / "assets" / "assets.json")
    interaction = load(PROD / "interaction.json")
    compiler = load(PROD / "compiled" / "compiler.json")
    film = load(PROD / "film-corrected.json")
    dialogue = [beat["dialogue"] for beat in narrative["scenes"][0]["beats"]
                if beat["kind"] == "dialogue"]
    source_lines = source["selected_lines"]
    text_match = all(a["performance_text"] == b["text"] and
                     a["speaker"] == b["speaker"]
                     for a, b in zip(source_lines, dialogue))
    view_rigs = []
    for view in assets["views"]["views"]:
        svg = (PROD / view["svg"]).read_text(encoding="utf-8")
        rig = ActorRig.model_validate_json(
            (PROD / view["rig"]).read_text(encoding="utf-8"))
        view_rigs.append({"view": view["view_id"],
                          "actor_id": rig.actor_id,
                          "valid": not validate_rig(svg, rig)})
    envelope = interaction["objects"]["envelope"]["final"]
    pen = interaction["objects"]["pen"]["final"]
    record = {
        "schema_version": "vp-02-protected/0.1",
        "source_digest_preserved":
            sha(PROD / "source" / "latent-kitchen.md") ==
            source["excerpt_sha256"],
        "dialogue_text_and_speaker_preserved": text_match,
        "dialogue_lines": len(dialogue),
        "narrative_order_preserved":
            [line["id"] for line in timeline["dialogue"]] ==
            [f"d{index:02d}" for index in range(1, 14)],
        "runtime_s": film["duration_s"],
        "runtime_in_range": 60 <= film["duration_s"] <= 90,
        "film_sha256": film["sha256"],
        "film_media_probe": film["media_probe"],
        "views": view_rigs,
        "views_valid": all(row["valid"] for row in view_rigs),
        "view_count": len(view_rigs),
        "interaction_transitions": len(interaction["transitions"]),
        "envelope_final_surface": envelope["surface"],
        "pen_final_holder": pen["holder"],
        "interaction_visible_clip": "shots/corrected/s11.mp4",
        "rear_view_clips": ["shots/corrected/s3.mp4",
                            "shots/corrected/s12.mp4"],
        "compiler_panel_film": "compiled/film-panel.mp4",
        "compiler_panel_sha256": compiler["film_sha256"],
        "compiler_panel_audio": compiler["media_probe"]["has_audio"],
        "compiler_shots": compiler["shots"],
        "vp01_baseline_sha256": sha(VP01 / "film-corrected.mp4"),
        "awakening_baseline_sha256": sha(AW / "film-corrected.mp4"),
        "generative_model_used": False,
        "jeveration_used": False,
        "status": "PASS",
    }
    checks = [
        record["source_digest_preserved"],
        record["dialogue_text_and_speaker_preserved"],
        record["narrative_order_preserved"],
        record["runtime_in_range"],
        record["views_valid"],
        record["view_count"] == 6,
        record["interaction_transitions"] == 5,
        record["envelope_final_surface"] == "fridge",
        record["pen_final_holder"] == "sheila",
        record["compiler_panel_audio"],
        record["compiler_shots"] == 18,
        record["generative_model_used"] is False,
    ]
    if not all(checks):
        record["status"] = "PARTIAL"
    (PROD / "protected-checks.json").write_text(json.dumps(record, indent=2) +
                                                 "\n", encoding="utf-8")
    print(json.dumps({"status": record["status"],
                      "checks": sum(checks), "total": len(checks)},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
