"""VS-06 reusable gait/pose helpers."""

from __future__ import annotations

from video_harness.vector_actor import VectorPose
from video_harness.vector_motion import (gait_pose, merge_pose,
                                         simulate_walk)


def test_contact_walk_keeps_planted_foot_endpoint() -> None:
    walk = simulate_walk(100.0, 2.8, cycle_s=2.4)
    assert len(walk["frames"]) == 84
    assert walk["final_x"] > walk["start_x"]
    assert walk["slide_max_px"] < 1e-9
    assert walk["penetration_max_px"] < 0.2
    assert walk["swing_lift_max_px"] > 8.0
    assert walk["contacts"]


def test_backward_walk_keeps_planted_foot_endpoint() -> None:
    walk = simulate_walk(100.0, 1.0, cycle_s=3.2, direction=-1)
    assert walk["direction"] == -1
    assert walk["final_x"] < walk["start_x"]
    assert walk["slide_max_px"] < 1e-9
    assert walk["penetration_max_px"] < 0.2
    assert walk["contacts"]


def test_gait_pose_has_foot_counter_rotation() -> None:
    pose = gait_pose(0.2, cycle_s=2.4)
    for side in ("left", "right"):
        thigh = pose.rotations[f"leg-{side}-thigh"]
        shin = pose.rotations[f"leg-{side}-shin"]
        foot = pose.rotations[f"foot-{side}"]
        assert abs(foot + thigh + shin) < 1e-9


def test_merge_pose_is_additive_and_weighted() -> None:
    base = VectorPose(rotations={"head-joint": 1.0}, gaze=[0.0, 0.0])
    overlay = VectorPose(rotations={"head-joint": 3.0},
                         gaze=[2.0, 1.0], expression="concerned")
    merged = merge_pose(base, overlay, 0.5)
    assert abs(merged.rotations["head-joint"] - 2.5) < 1e-9
    assert merged.gaze == [1.0, 0.5]
    assert merged.expression == "concerned"
