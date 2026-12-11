"""VS-05: refined rig, gaze/mouth channels and bounded text layout."""

from __future__ import annotations

from pathlib import Path

import pytest

from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  sha256_text, validate_svg_text)
from video_harness.vector_actor import (ActorRig, RigError, VectorPose,
                                        evaluate_pose, validate_rig)

REPO = Path(__file__).resolve().parents[1]
ASSETS = REPO / "examples" / "harness" / "vector-actor" / "v2" / "assets"


def _rig() -> tuple[ActorRig, str]:
    rig = ActorRig.model_validate_json(
        (ASSETS / "rig-v2.json").read_text(encoding="utf-8"))
    svg = (ASSETS / "engineer-rig-v2.svg").read_text(encoding="utf-8")
    return rig, svg


def test_refined_rig_has_segmented_limbs_and_valid_hierarchy() -> None:
    rig, svg = _rig()
    assert validate_rig(svg, rig) == []
    assert len(rig.joints) == 14
    ids = {joint.id for joint in rig.joints}
    for required in ("arm-left-fore", "arm-right-fore", "leg-left-shin",
                     "leg-right-shin", "foot-left", "foot-right",
                     "head-joint"):
        assert required in ids
    assert rig.pupil_left_id == "pupil-left"
    assert rig.pupil_right_id == "pupil-right"


def test_gaze_and_mouth_channels_are_applied() -> None:
    rig, svg = _rig()
    posed = evaluate_pose(svg, rig, VectorPose(
        gaze=[2.5, -1.0], expression="surprised"))
    assert 'transform="translate(2.50 -1.00)"' in posed
    assert 'id="mouth-open"' in posed
    assert 'display="none"' in posed
    assert "ry=\"7.25\"" in posed


def test_smile_and_tense_variants_replace_the_line_mouth() -> None:
    rig, svg = _rig()
    happy = evaluate_pose(svg, rig, VectorPose(expression="happy"))
    tense = evaluate_pose(svg, rig, VectorPose(expression="tense"))
    assert 'id="mouth-smile"' in happy
    assert 'id="mouth-tense"' in tense
    assert happy != tense


def test_joint_limit_violation_is_rejected() -> None:
    rig, svg = _rig()
    with pytest.raises(RigError, match="outside"):
        evaluate_pose(svg, rig, VectorPose(
            rotations={"foot-left": 60.0}))


def test_set_text_layout_is_bounded_and_recorded() -> None:
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" '
           'viewBox="0 0 512 512"><g id="screen"><text id="label" x="10" '
           'y="20" font-size="48" text-anchor="start">SIGNAL</text></g></svg>')
    mapping = VectorComponentMap(
        asset_id="LAYOUT", version="v1", source_sha256=sha256_text(svg),
        components=[VectorComponent(id="screen", group_id="screen",
                                    role="screen")])
    result = apply_vector_revision(
        svg, mapping, VectorRevision(
            asset_id="LAYOUT", component_id="screen", op="set_text_layout",
            params={"element_id": "label", "x": 256, "y": 200,
                    "font_size": 30, "text_anchor": "middle"},
            rationale="fit text on screen"))
    assert result.ok, result.errors
    assert 'x="256"' in result.svg
    assert 'y="200"' in result.svg
    assert 'font-size="30"' in result.svg
    assert 'text-anchor="middle"' in result.svg
    assert validate_svg_text(result.svg).ok
    assert any(change.get("attribute") == "font-size"
               for change in result.diff)


def test_set_text_layout_rejects_non_text_element() -> None:
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" '
           'viewBox="0 0 100 100"><g id="screen"><rect id="panel" x="0" '
           'y="0" width="10" height="10"/></g></svg>')
    mapping = VectorComponentMap(
        asset_id="LAYOUT", version="v1", source_sha256=sha256_text(svg),
        components=[VectorComponent(id="screen", group_id="screen",
                                    role="screen")])
    result = apply_vector_revision(
        svg, mapping, VectorRevision(
            asset_id="LAYOUT", component_id="screen", op="set_text_layout",
            params={"element_id": "panel", "x": 10},
            rationale="invalid layout target"))
    assert not result.ok
    assert any("not <text>" in error for error in result.errors)
