"""VM-01 multi-view, direction-aware motion, shadow and performance tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.performance_recipes import apply_recipe
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose, validate_rig
from video_runtime.media_probe import probe_media

REPO = Path(__file__).resolve().parents[1]
VM = REPO / "productions" / "vm-01"
VP = REPO / "productions" / "vp-01"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_compiler_panel_animatic_rendered_with_audio() -> None:
    film = VP / "compiled" / "film-panel.mp4"
    assert film.exists()
    info = probe_media(film)
    assert info.has_video and info.has_audio
    assert info.width == 1280 and info.height == 720
    assert abs((info.duration or 0) - 82.0) < 0.2
    manifest = _json(VP / "compiled" / "film-panel.batches.json")
    assert len(manifest["scenes"]) == 17
    assert all(scene["command_length"] < 28000
               for scene in manifest["scenes"])


def test_multi_view_manifest_and_rigs() -> None:
    manifest = _json(VM / "views.json")
    assert len(manifest["views"]) == 8
    ids = {view["view_id"] for view in manifest["views"]}
    assert {"volker-front", "volker-three-quarter",
            "volker-rear-three-quarter", "volker-rear"} <= ids
    assert {"julia-front", "julia-rear"} <= ids
    for view in manifest["views"]:
        svg = (VM / view["svg"]).read_text(encoding="utf-8")
        rig = ActorRig.model_validate_json(
            (VM / view["rig"]).read_text(encoding="utf-8"))
        assert validate_rig(svg, rig) == []
    rear = ActorRig.model_validate_json(
        (VM / "characters/volker-rear-rig.json").read_text(encoding="utf-8"))
    assert rear.mouth_line_id == ""
    assert rear.eyebrow_left_id == ""


def test_view_correspondence_and_orientation() -> None:
    record = _json(VM / "view-correspondence.json")
    assert len(record["rows"]) == 2
    assert all(row["status"] == "PASS" for row in record["rows"])
    assert all(row["same_joint_pivots"] for row in record["rows"])
    assert all(row["same_actor_id"] for row in record["rows"])


def test_over_the_shoulder_clip_is_real_rear_view() -> None:
    record = _json(VM / "corridor-clips.json")
    ots = record["ots"]
    assert ots["foreground_view"] == "julia-rear"
    assert ots["background_view"] == "volker-front"
    info = probe_media(VM / ots["clip"])
    assert info.has_video and info.has_audio
    assert abs((info.duration or 0) - 7.0) < 0.1


def test_restaged_two_shot_improves_spacing() -> None:
    record = _json(VM / "corridor-clips.json")["restaged_s8"]
    assert record["body_edge_gap_after_px"] > record["body_edge_gap_before_px"]
    assert record["centres_after"] == [1450.0, 1950.0]
    assert "no lateral foot-slide claim" in record["method"]


def test_direction_aware_retreat_keeps_contact() -> None:
    record = _json(VM / "retreat.json")
    assert abs(record["retreat_px"]) >= 30
    assert record["slide_max_px"] < 1.0
    assert record["penetration_max_px"] < 0.2
    info = probe_media(VM / record["revised_clip"])
    assert info.has_video and info.has_audio


def test_dual_shadow_reduces_support_switch_jump() -> None:
    record = _json(VM / "contact-shadow.json")
    for actor in ("julia", "volker"):
        assert record[actor]["dual_max_jump_px"] < \
            record[actor]["original_max_jump_px"]
        assert record[actor]["dual_mean_jump_px"] < \
            record[actor]["original_mean_jump_px"]


def test_facial_channels_and_matched_clips() -> None:
    record = _json(VM / "corridor-clips.json")
    assert len(record["facial"]) == 3
    for item in record["facial"]:
        info = probe_media(VM / item["clip"])
        assert info.has_video and info.has_audio
    base = VectorPose()
    unease = apply_recipe(base, "growing_unease")
    disagreement = apply_recipe(base, "concealed_disagreement")
    assert unease.eye_open > 1.0
    assert unease.eyebrow_height > 0
    assert disagreement.eye_open < 1.0
    assert disagreement.eyebrow_tilt < 0
    assert unease.mouth_curve != disagreement.mouth_curve
    svg = (VM / "characters/volker-front.svg").read_text(encoding="utf-8")
    rig = ActorRig.model_validate_json(
        (VM / "characters/volker-front-rig.json").read_text(encoding="utf-8"))
    posed = evaluate_pose(svg, rig, unease)
    assert 'ry="5.94"' in posed or 'ry="5.9' in posed
    assert "translate(0 -2.00)" in posed


def test_director_capabilities_accept_views_and_reject_unsupported() -> None:
    record = _json(VM / "director-capabilities.json")
    assert record["status"] == "PASS"
    assert record["director_proposal"]["accepted"] is True
    valid = {item["instruction"]["kind"] for item in record["validation"]
             if item["accepted"]}
    assert {"set_view", "step_back", "restage_cut"} <= valid
    assert "step_lateral" not in valid
    invalid = [item for item in record["validation"] if not item["accepted"]]
    assert len(invalid) >= 2


def test_revised_film_is_complete_and_retained() -> None:
    record = _json(VM / "corridor-clips.json")["revised_film"]
    info = probe_media(VM / "film-revised.mp4")
    assert info.has_video and info.has_audio
    assert abs((info.duration or 0) - 82.0) < 0.1
    assert _sha(VM / "film-revised.mp4") == record["sha256"]
    assert (VP / "film-corrected.mp4").exists()


def test_protected_information_and_clean_rebuild() -> None:
    protected = _json(VM / "protected-checks.json")
    assert protected["status"] == "PASS"
    assert protected["dialogue_text_and_speaker_preserved"] is True
    assert protected["narrative_order_preserved"] is True
    assert protected["revised_runtime_in_range"] is True
    assert protected["generative_model_used"] is False
    rebuild = _json(VM / "clean-rebuild.json")
    assert rebuild["status"] == "PASS"
    assert all(row["same_sha256"] for row in rebuild["artifacts"])


def test_joint_seam_candidates_are_rejected_and_finding_remains_open() -> None:
    record = _json(VM / "joint-seam" / "result.json")
    assert record["status"] == "REJECTED"
    assert (VM / record["comparison"]).exists()
    assert record["variants"]["a"]["radius"] == 22
    assert record["variants"]["b"]["radius"] == 14
    lifecycle = _json(VM / "joint-seam" / "lifecycle.json")
    assert lifecycle["status"] == "OPEN"
    assert lifecycle["baseline_modified"] is False
    assert lifecycle["local_patch_attempts"]["total"] == 3


def test_retreat_closure_and_reproducibility_are_separate() -> None:
    closure = _json(VM / "retreat-closure.json")
    assert closure["lifecycle"] == "CLOSED_WITHIN_GEOMETRIC_SCOPE"
    assert closure["absolute_endpoint_error_px"] <= \
        closure["endpoint_tolerance_px"]
    assert closure["all_support_slide_within_0_1_px"] is True
    assert closure["all_support_penetration_within_0_1_px"] is True
    repro = _json(VM / "reproducibility.json")
    assert all(row["classification"] == "BYTE_IDENTICAL"
               for row in repro["selected_clips"])
    assert repro["retreat"]["classification"] == "CONTENT_EQUIVALENT"
    assert repro["retreat"]["source_frames_identical"] is True
    assert repro["compiler_panel"]["classification"] == "BYTE_IDENTICAL"


def test_step_lateral_is_not_advertised_as_physical_motion() -> None:
    from video_harness.director import SUPPORTED_MOTIONS
    assert "step_lateral" not in SUPPORTED_MOTIONS
    assert "restage_cut" in SUPPORTED_MOTIONS
    record = _json(VM / "director-capabilities.json")
    assert "step_lateral" in record["unsupported_action_kinds"]
    assert "restage_cut" in record["action_kinds"]


def test_permanent_baselines_unchanged() -> None:
    assert _sha(VP / "film-corrected.mp4") == \
        "7ce83c0ce7b174ec2dae8cdf95c0d07f8520f8d5cf9bfa37fa61a91a86b67b95"
    assert _sha(REPO / "productions/awakening-hybrid-v2/film-corrected.mp4") == \
        "424654a470f5bc9a993f3299f685a3921dff55dcd1e97a2b2a5c3ecca3b0285b"
