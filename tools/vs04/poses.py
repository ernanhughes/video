"""Deterministic pose functions for the VS-04 engineer rig."""

from __future__ import annotations

import math

from video_harness.vector_actor import VectorPose


def idle(t: float) -> VectorPose:
    breath = math.sin(2 * math.pi * 0.5 * t)
    return VectorPose(root=[0.0, 1.2 * breath],
                      rotations={"head-joint": 1.0 * breath,
                                 "torso-joint": 0.4 * breath},
                      expression="neutral")


def walk(t: float, speed: float = 1.6) -> VectorPose:
    phase = 2 * math.pi * speed * t
    swing = math.sin(phase)
    return VectorPose(
        root=[0.0, -abs(math.sin(phase)) * 4.0],
        rotations={
            "leg-left-joint": 24.0 * swing,
            "leg-right-joint": -24.0 * swing,
            "arm-left": -16.0 * swing,
            "arm-right": 16.0 * swing,
            "torso-joint": 1.5 * swing,
            "head-joint": -1.0 * swing,
        },
        expression="neutral")


def walk_contact() -> VectorPose:
    return walk(0.0)


def point() -> VectorPose:
    return VectorPose(root=[0.0, 0.0],
                      rotations={"arm-right": -92.0, "head-joint": -4.0,
                                 "torso-joint": 2.0},
                      expression="neutral")


def reach() -> VectorPose:
    return VectorPose(root=[0.0, 0.0],
                      rotations={"arm-right": -62.0, "torso-joint": 5.0,
                                 "head-joint": 4.0},
                      expression="concerned")


def concerned() -> VectorPose:
    return VectorPose(root=[0.0, 0.0],
                      rotations={"head-joint": 7.0, "torso-joint": -1.0,
                                 "arm-left": 6.0, "arm-right": -6.0},
                      expression="concerned")


def surprised() -> VectorPose:
    return VectorPose(root=[0.0, -2.0],
                      rotations={"head-joint": -5.0, "torso-joint": 2.0,
                                 "arm-left": 10.0, "arm-right": -10.0},
                      expression="surprised", mouth_open=0.8)


def speaking(t: float) -> VectorPose:
    return VectorPose(root=[0.0, 0.0],
                      rotations={"head-joint": 1.5 * math.sin(2 * math.pi * 2 * t),
                                 "torso-joint": 1.0},
                      expression="speaking",
                      mouth_open=0.45 + 0.25 * math.sin(2 * math.pi * 4 * t))
