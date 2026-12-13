"""VP-02 independent production, compiler, interaction and regression tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.vector_actor import ActorRig, validate_rig
from video_runtime.media_probe import probe_media

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "vp-02"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_source_provenance_and_digest() -> None:
    source = _json("source/source.json")
    assert source["book"] == "LATENT"
    assert source["commit"] == "aadc5ff59d3d7f28f671a98e4f936c39536a6a6d"
    assert _sha(PROD / "source/latent-kitchen.md") == \
        source["excerpt_sha256"]
    assert len(source["selected_lines"]) == 13


def test_dialogue_is_verbatim_and_ordered() -> None:
    source = _json("source/source.json")
    narrative = _json("narrative.json")
    lines = [beat["dialogue"] for beat in narrative["scenes"][0]["beats"]
             if beat["kind"] == "dialogue"]
    assert len(lines) == 13
    for expected, actual in zip(source["selected_lines"], lines):
        assert actual["speaker"] == expected["speaker"]
        assert actual["text"] == expected["performance_text"]
    assert [line["id"] for line in _json("timeline.json")["dialogue"]] == \
        [f"d{index:02d}" for index in range(1, 14)]


def test_actor_views_validate() -> None:
    assets = _json("assets/assets.json")
    views = assets["views"]["views"]
    assert len(views) == 6
    ids = {view["view_id"] for view in views}
    assert {"patrick-front", "patrick-rear", "sheila-front",
            "sheila-rear"} <= ids
    for view in views:
        svg = (PROD / view["svg"]).read_text(encoding="utf-8")
        rig = ActorRig.model_validate_json(
            (PROD / view["rig"]).read_text(encoding="utf-8"))
        assert validate_rig(svg, rig) == []
    rear = ActorRig.model_validate_json(
        (PROD / "characters/patrick-rear-rig.json").read_text(
            encoding="utf-8"))
    assert rear.mouth_line_id == ""


def test_kitchen_environment_and_foreground() -> None:
    assets = _json("assets/assets.json")
    env = assets["environment"]
    assert env["resolution"] == [2560, 1440]
    assert (PROD / env["png"]).exists()
    assert (PROD / env["foreground_png"]).exists()
    assert _sha(PROD / env["svg"]) == env["sha256"]


def test_compiler_panel_animatic_rendered_with_audio() -> None:
    record = _json("compiled/compiler.json")
    assert record["shots"] == 18
    assert 60 <= record["duration_s"] <= 90
    assert record["media_probe"]["has_audio"] is True
    film = PROD / "compiled/film-panel.mp4"
    info = probe_media(film)
    assert info.has_video and info.has_audio
    assert _sha(film) == record["film_sha256"]


def test_director_proposal_is_executable() -> None:
    record = _json("director/result.json")
    assert record["status"] == "ACCEPTED"
    assert record["shot_count"] == 12
    assert record["proposed_total_s"] == 74.0
    assert record["raw_valid_json"] is True
    resolved = _json("director/resolved.json")
    assert len(resolved["resolved"]) == 12
    assert all(row["validation"] == "supported"
               for row in resolved["resolved"])


def test_interaction_world_state_and_visible_insert() -> None:
    record = _json("interaction.json")
    assert len(record["transitions"]) == 5
    assert record["objects"]["envelope"]["final"]["surface"] == "fridge"
    assert record["objects"]["pen"]["final"]["holder"] == "sheila"
    assert "pen moves to Patrick" in record["visible_insert"]["shows"]
    for frame in record["visible_insert"]["frames"]:
        assert (PROD / frame).exists()


def test_initial_and_corrected_films_are_complete() -> None:
    initial = _json("film-initial.json")
    corrected = _json("film-corrected.json")
    for record, name in ((initial, "film-initial.mp4"),
                         (corrected, "film-corrected.mp4")):
        info = probe_media(PROD / name)
        assert info.has_video and info.has_audio
        assert info.width == 1280 and info.height == 720
        assert abs((info.duration or 0) - 74.0) < 0.1
        assert _sha(PROD / name) == record["sha256"]


def test_protected_information_and_clean_rebuild() -> None:
    protected = _json("protected-checks.json")
    assert protected["status"] == "PASS"
    assert protected["dialogue_text_and_speaker_preserved"] is True
    assert protected["narrative_order_preserved"] is True
    assert protected["envelope_final_surface"] == "fridge"
    assert protected["pen_final_holder"] == "sheila"
    assert protected["generative_model_used"] is False
    rebuild = _json("clean-rebuild.json")
    assert rebuild["status"] == "PARTIAL"
    assert rebuild["recomposition_sha256"] == \
        _json("film-corrected.json")["sha256"]
    assert rebuild["recomposition_byte_identical"] is True
    assert rebuild["selected_clips_content_identical"] is True
    assert rebuild["selected_clips_byte_identical"] is False
    repro = _json("reproducibility.json")
    assert repro["recomposition"]["classification"] == "BYTE_IDENTICAL"
    assert all(item["classification"] == "CONTENT_IDENTICAL"
               for item in repro["selected_clips"])
    assert repro["compiler_panel"]["classification"] == "BYTE_IDENTICAL"


def test_scoped_acceptance_record() -> None:
    acceptance = _json("acceptance.json")
    assert acceptance["status"] == "ACCEPTED_WITH_QUALIFICATIONS"
    assert acceptance["passed"] == acceptance["total"] == 22
    assert acceptance["selected_film_sha256"] == \
        _json("film-corrected.json")["sha256"]
    assert acceptance["independent_review"] == "NOT_EVALUATED"
    assert acceptance["artistic_quality"] == "NOT_QUALIFIED"


def test_permanent_baselines_unchanged() -> None:
    assert _sha(REPO / "productions/vp-01/film-corrected.mp4") == \
        "7ce83c0ce7b174ec2dae8cdf95c0d07f8520f8d5cf9bfa37fa61a91a86b67b95"
    assert _sha(REPO / "productions/awakening-hybrid-v2/film-corrected.mp4") == \
        "424654a470f5bc9a993f3299f685a3921dff55dcd1e97a2b2a5c3ecca3b0285b"
