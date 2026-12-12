"""VS-06 Awakening production contracts and evidence."""

from __future__ import annotations

import json
from pathlib import Path

from video_harness.compiler import BeatExport, NarrativeExport, SceneExport
from video_harness.director import DirectorProposal, validate_director_proposal
from video_harness.vector import validate_svg_text
from video_harness.vector_actor import ActorRig, validate_rig
from video_runtime.cinematic import PoseTrack, ShotManifest, WorldBlock
from video_runtime.library import Catalogue
from video_runtime.models import VideoProject

REPO = Path(__file__).resolve().parents[1]
PROD = REPO / "productions" / "awakening-vector-v1"
ASSETS = PROD / "assets"


def _json(relative: str) -> dict:
    return json.loads((PROD / relative).read_text(encoding="utf-8"))


def _rig(name: str) -> tuple[ActorRig, str]:
    rig = ActorRig.model_validate_json(
        (ASSETS / "characters" / f"{name}-rig.json").read_text(
            encoding="utf-8"))
    svg = (ASSETS / "characters" / f"{name}-rig.svg").read_text(
        encoding="utf-8")
    return rig, svg


def test_two_actors_are_distinguishable_and_valid() -> None:
    maya = _json("characters/maya.json")
    theo = _json("characters/theo.json")
    assert maya["id"] != theo["id"]
    assert maya["voice"] != theo["voice"]
    assert maya["stage_scale"] != theo["stage_scale"]
    maya_rig, maya_svg = _rig("maya")
    theo_rig, theo_svg = _rig("theo")
    assert validate_rig(maya_svg, maya_rig) == []
    assert validate_rig(theo_svg, theo_rig) == []
    assert len(maya_rig.joints) == len(theo_rig.joints) == 14
    assert {joint.id for joint in maya_rig.joints} == {
        joint.id for joint in theo_rig.joints}
    for marker in ("glasses", "service-tablet"):
        assert f'id="{marker}"' in theo_svg
    assert 'id="emblem"' in maya_svg
    assert 'id="glasses"' not in maya_svg


def test_environment_and_terminal_states_are_safe() -> None:
    for relative in ("assets/environment-lab.svg",
                     "assets/terminal/terminal-idle.svg",
                     "assets/terminal/terminal-self-updating.svg",
                     "assets/terminal/terminal-pattern-b.svg"):
        result = validate_svg_text((PROD / relative).read_text(encoding="utf-8"))
        assert result.ok, (relative, result.errors)
    states = _json("assets/terminal/states.json")["states"]
    assert set(states) == {"idle", "self-updating", "pattern-b"}
    for state in states.values():
        assert state["estimated_text_width_px"] <= 156


def test_canonical_world_and_shot_manifests_validate() -> None:
    world = WorldBlock.model_validate_json(
        (PROD / "world" / "world.json").read_text(encoding="utf-8"))
    assert world.environment.id == "awakening-lab"
    assert "terminal" in world.state.objects
    manifests = sorted((PROD / "shot-manifests").glob("*.json"))
    assert len(manifests) == 12
    for path in manifests:
        manifest = ShotManifest.model_validate_json(path.read_text(
            encoding="utf-8"))
        assert manifest.scene_id in {f"s{i}" for i in range(1, 8)}
        assert manifest.metadata["renderer"] == "vector-svg + FFmpeg"


def test_project_pose_track_and_catalogue_validate() -> None:
    project = VideoProject.model_validate_json(
        (PROD / "project.json").read_text(encoding="utf-8"))
    assert len(project.scenes) == 7
    assert abs(sum(scene.duration for scene in project.scenes) - 30.0) < 1e-9
    track = PoseTrack.model_validate_json(
        (PROD / "motion" / "pose-track-maya-idle.json").read_text(
            encoding="utf-8"))
    assert len(track.frames) == 60
    assert len(track.joints) == 14
    catalogue = Catalogue.model_validate_json(
        (PROD / "catalogue" / "catalogue.json").read_text(encoding="utf-8"))
    ids = {entry.id for entry in catalogue.entries}
    assert {"maya", "theo", "terminal", "environment-lab"} <= ids


def test_dialogue_is_exact_and_attributed() -> None:
    manifest = _json("manifest.json")
    lines = manifest["dialogue"]
    expected = [
        ("maya", "The terminal started updating itself."),
        ("theo", "Nothing is scheduled. Show me."),
        ("maya", "There is no log."),
        ("theo", "Step back from the desk."),
    ]
    assert [(line["speaker"], line["text"]) for line in lines] == expected
    for line in lines:
        assert (ASSETS / "audio" / line["asset"]).exists()
        assert line["duration"] > 0
    source = _json("narrative/source-spec-v0.2.json")
    source_lines = [d for shot in source["shots"] for d in shot["dialogue"]]
    assert [d["line"] for d in source_lines] == [line[1] for line in expected]


def test_contact_is_visible_but_not_causal() -> None:
    manifest = _json("manifest.json")
    assert manifest["contact"]["reachable"] is True
    assert manifest["contact"]["residual_px"] <= 2.0
    assert manifest["contact"]["causal"] is False
    assert manifest["contact"]["frames"]
    changes = manifest["terminal"]["change_1"], manifest["terminal"]["change_2"]
    assert all(change["cause"] == "autonomous" for change in changes)
    # The visible contact ends before the first autonomous terminal change.
    assert max(manifest["contact"]["frames"]) < manifest["terminal"]["change_1"]["frame"]


def test_speaker_mouth_activity_is_exclusive() -> None:
    manifest = _json("manifest.json")
    trace = _json("trace.json")
    frames = {(item["shot"], item["frame"]): item for item in trace["frames"]}
    for line in manifest["dialogue"]:
        if line["shot"] != "s4":
            continue
        spoke = False
        for item in trace["speech"]:
            if item["line"] != line["id"] or item["audio_level"] < 0.5:
                continue
            frame = frames[(item["shot"], item["frame"])]
            maya = frame["actors"]["maya"]["mouth_open"]
            theo = frame["actors"]["theo"]["mouth_open"]
            if line["speaker"] == "maya":
                assert maya > 0.2 and theo <= 0.05
            else:
                assert theo > 0.2 and maya <= 0.05
            spoke = True
        assert spoke, line["id"]


def test_director_proposal_is_retained_and_accepted() -> None:
    report = _json("director/result.json")
    assert report["status"] == "ACCEPTED"
    assert report["model_execution"]["model"]
    assert report["validation"]["accepted"] is True
    assert report["validation"]["coverage"] == 1.0
    assert report["performance_validation"]["accepted"] is True
    assert (PROD / "director" / "proposal-raw.json").exists()


def test_unsupported_director_camera_is_rejected() -> None:
    narrative = NarrativeExport(
        production_id="test", title="test",
        scenes=[SceneExport(id="s", beats=[BeatExport(id="b", kind="action")])])
    proposal = DirectorProposal(shot_groups=[["b"]],
                                camera_by_beat={"b": "orbit"})
    result = validate_director_proposal(narrative, proposal)
    assert result.accepted is False
    assert any(d.code == "unsupported_camera" for d in result.diagnostics)


def test_all_retained_media_paths_exist() -> None:
    manifest = _json("manifest.json")
    for shot in manifest["shots"]:
        assert (PROD / shot["path"]).exists()
    assert (PROD / "film.mp4").exists()
    assert (PROD / "trace.json").exists()
    for line in manifest["dialogue"]:
        assert (PROD / "assets" / "audio" / line["asset"]).exists()
