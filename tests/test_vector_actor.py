"""VS-04 articulated vector actor tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.vector import validate_svg_text
from video_harness.vector_actor import (ActorRig, RigError, VectorPose,
                                        evaluate_pose, validate_rig)
from video_runtime.project_io import load_project
from video_runtime.validation import validate_project

REPO = Path(__file__).resolve().parents[1]
OUT = REPO / "examples" / "harness" / "vector-actor"


def _rig() -> tuple[str, ActorRig]:
    svg = (OUT / "assets" / "engineer-rig.svg").read_text(encoding="utf-8")
    rig = ActorRig.model_validate_json(
        (OUT / "assets" / "rig.json").read_text(encoding="utf-8"))
    return svg, rig


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_rig_is_valid_and_source_preserved() -> None:
    svg, rig = _rig()
    assert validate_rig(svg, rig) == []
    assert validate_svg_text(svg).ok
    assert rig.source_sha256 == hashlib.sha256(svg.encode()).hexdigest()
    source = (OUT / "assets" / "source-engineer.svg").read_text(encoding="utf-8")
    report = json.loads((OUT / "rig-build.json").read_text(encoding="utf-8"))
    assert report["source_sha256"] == hashlib.sha256(
        source.encode()).hexdigest()
    assert report["source_preserved"] is True


def test_pose_is_deterministic_and_articulates() -> None:
    svg, rig = _rig()
    pose = VectorPose(root=[10, -2],
                      rotations={"leg-left-joint": 20,
                                 "leg-right-joint": -20,
                                 "arm-left": -12, "arm-right": 12},
                      expression="neutral")
    first = evaluate_pose(svg, rig, pose)
    second = evaluate_pose(svg, rig, pose)
    assert first == second
    assert "rotate(20.000 248.000 300.000)" in first
    assert "rotate(-20.000 264.000 300.000)" in first
    assert "translate(10.000 -2.000)" in first
    assert validate_svg_text(first).ok


def test_expressions_and_mouth_opening() -> None:
    svg, rig = _rig()
    speaking = evaluate_pose(svg, rig, VectorPose(expression="speaking",
                                                  mouth_open=0.7))
    assert 'id="mouth-open"' in speaking
    assert 'display="inline"' in speaking
    assert "rx" in speaking
    surprised = evaluate_pose(svg, rig, VectorPose(expression="surprised"))
    assert "translate(0 -5)" in surprised
    concerned = evaluate_pose(svg, rig, VectorPose(expression="concerned"))
    assert "rotate(9 233 106)" in concerned


def test_invalid_pivot_and_unknown_joint_rejected() -> None:
    svg, rig = _rig()
    bad = rig.model_copy(deep=True)
    bad.joints[1].pivot = [900, 900]
    assert any("pivot" in error for error in validate_rig(svg, bad))
    unknown = rig.model_copy(deep=True)
    unknown.joints.append(rig.joints[1].model_copy(
        update={"id": "ghost", "parent": None}))
    assert any("not found" in error for error in validate_rig(svg, unknown))


def test_production_project_and_film() -> None:
    project_path = OUT / "project.json"
    project = load_project(project_path)
    report = validate_project(project, project_path=project_path.resolve(),
                              probe_assets=True)
    assert report.ok, [issue.model_dump() for issue in report.issues]
    manifest = json.loads((OUT / "manifest.json").read_text(encoding="utf-8"))
    film = OUT / "film.mp4"
    assert _sha(film) == manifest["films"]["final"]["sha256"]
    assert manifest["films"]["final"]["probe"]["format"]["duration"] == "12.000000"
    assert manifest["films"]["final"]["reproducible"] is True
    assert (OUT / "walk-demo.mp4").is_file()
    assert (OUT / "pose-sheet.png").is_file()
    assert (OUT / "walk-strip.png").is_file()
