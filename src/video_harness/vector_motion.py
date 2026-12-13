"""VS-06 reusable 2D gait and pose helpers.

This is production motion for the vector actor pipeline: the same
contact-constrained stepping and foot counter-rotation demonstrated in VS-05,
parameterised for more than one actor and more than one walk segment.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from video_harness.vector_actor import VectorPose

FPS = 30
GROUND_ANKLE_LOCAL = 456.0
SHOE_SOLE_OFFSET = 14.0


def foot_ankle(side: str, rotations: dict[str, float]) -> tuple[float, float]:
    if side == "left":
        hip, upper, lower = (232.0, 300.0), (-6.0, 80.0), (-6.0, 76.0)
    else:
        hip, upper, lower = (280.0, 300.0), (6.0, 80.0), (6.0, 76.0)
    first = math.radians(rotations.get(f"leg-{side}-thigh", 0.0))
    second = math.radians(rotations.get(f"leg-{side}-shin", 0.0))

    def rotate(vector, angle):
        return (vector[0] * math.cos(angle) - vector[1] * math.sin(angle),
                vector[0] * math.sin(angle) + vector[1] * math.cos(angle))

    part_one = rotate(upper, first)
    part_two = rotate(lower, first + second)
    return (hip[0] + part_one[0] + part_two[0],
            hip[1] + part_one[1] + part_two[1])


def gait_pose(t: float, *, cycle_s: float = 1.6,
              stance_deg: float = 14.0, knee_deg: float = 25.0,
              arm_deg: float = 7.0) -> VectorPose:
    phase = (t / cycle_s) % 1.0
    p = (phase % 0.5) / 0.5
    stance = "left" if phase < 0.5 else "right"
    swing = "right" if stance == "left" else "left"
    stance_angle = -stance_deg + 2 * stance_deg * p
    ease = 6 * p ** 5 - 15 * p ** 4 + 10 * p ** 3
    swing_angle = stance_deg - 2 * stance_deg * ease
    knee = -knee_deg * math.sin(math.pi * p) ** 3
    arm = arm_deg * math.sin(2 * math.pi * phase)
    rotations = {
        f"leg-{stance}-thigh": stance_angle,
        f"leg-{stance}-shin": 0.0,
        f"foot-{stance}": -stance_angle,
        f"leg-{swing}-thigh": swing_angle,
        f"leg-{swing}-shin": knee,
        f"foot-{swing}": -(swing_angle + knee),
        "arm-left-upper": arm,
        "arm-right-upper": -arm,
        "arm-left-fore": 8.0,
        "arm-right-fore": -8.0,
        "torso-joint": 1.0 * math.sin(2 * math.pi * p),
        "head-joint": -0.8 * math.sin(2 * math.pi * p),
    }
    return VectorPose(root=[0.0, 0.0], rotations=rotations,
                      expression="neutral", gaze=[0.0, 0.0])


@dataclass
class WalkFrame:
    frame: int
    time_s: float
    x: float
    root_y: float
    stance: str
    contact_x: float
    pose: VectorPose
    slide_px: float
    lift_px: float
    direction: int = 1


def simulate_walk(start_x: float, duration_s: float, *,
                  cycle_s: float = 1.6, fps: int = FPS,
                  direction: int = 1) -> dict:
    """Contact-constrained step in a signed horizontal direction.

    ``direction=1`` walks forward; ``direction=-1`` walks backward while the
    actor's artwork/facing remains unchanged.  The gait phase is reversed with
    the movement direction so the planted foot still defines the support
    interval.  This is a 2D sagittal step, not a 3D turn.
    """
    if direction not in (-1, 1):
        raise ValueError("direction must be 1 or -1")
    x = start_x
    stance = None
    contact_x = None
    previous_x = None
    frames: list[WalkFrame] = []
    contacts: list[dict] = []
    slides: list[float] = []
    lifts: list[float] = []
    penetrations: list[float] = []
    speeds: list[float] = []
    for index in range(int(round(duration_s * fps))):
        t = index / fps
        phase = (direction * t / cycle_s) % 1.0
        side = "left" if phase < 0.5 else "right"
        pose = gait_pose(direction * t, cycle_s=cycle_s)
        ankle = foot_ankle(side, pose.rotations)
        if side != stance:
            stance = side
            contact_x = x + ankle[0]
            contacts.append({"frame": index, "time_s": round(t, 4),
                             "side": side, "x": round(contact_x, 3)})
        x = contact_x - ankle[0]
        root_y = GROUND_ANKLE_LOCAL - ankle[1]
        pose.root = [0.0, round(root_y, 3)]
        swing = "right" if stance == "left" else "left"
        swing_ankle = foot_ankle(swing, pose.rotations)
        swing_sole = root_y + swing_ankle[1] + SHOE_SOLE_OFFSET
        stance_sole = root_y + ankle[1] + SHOE_SOLE_OFFSET
        slide = abs((x + ankle[0]) - contact_x)
        # All values remain local; ground mapping happens in staging.
        lift_local = max(0.0, 470.0 - swing_sole)
        penetration = max(0.0, stance_sole - 470.0,
                          swing_sole - 470.0)
        slides.append(slide)
        lifts.append(lift_local)
        penetrations.append(penetration)
        if previous_x is not None:
            speeds.append(abs(x - previous_x) * fps)
        previous_x = x
        frames.append(WalkFrame(
            frame=index, time_s=round(t, 4), x=round(x, 3),
            root_y=round(root_y, 3), stance=stance,
            contact_x=round(contact_x, 3), pose=pose,
            slide_px=round(slide, 6), lift_px=round(lift_local, 3),
            direction=direction))
    final_x = frames[-1].x
    return {
        "frames": frames,
        "contacts": contacts,
        "start_x": start_x,
        "final_x": final_x,
        "cycle_s": cycle_s,
        "duration_s": duration_s,
        "direction": direction,
        "slide_max_px": max(slides),
        "vertical_error_max_px": 0.0,
        "swing_lift_max_px": max(lifts),
        "penetration_max_px": max(penetrations),
        "root_speed_mean_px_s": (final_x - start_x) / duration_s,
        "root_speed_max_px_s": max(speeds) if speeds else 0.0,
    }


def idle_pose(t: float, *, breathe: float = 1.0,
              gaze: tuple[float, float] = (0.0, 0.0)) -> VectorPose:
    breath = math.sin(2 * math.pi * 0.35 * t)
    return VectorPose(
        root=[0.0, 0.0],
        rotations={"torso-joint": 0.7 * breathe * breath,
                   "head-joint": 0.4 * breathe * breath,
                   "arm-left-upper": 1.5 * breathe * breath,
                   "arm-right-upper": -1.5 * breathe * breath},
        expression="neutral", gaze=[gaze[0], gaze[1]])


def merge_pose(base: VectorPose, overlay: VectorPose,
               weight: float = 1.0) -> VectorPose:
    """Blend overlay channel values onto a base pose (additive rotations)."""
    weight = max(0.0, min(1.0, weight))
    rotations = dict(base.rotations)
    for joint, angle in overlay.rotations.items():
        rotations[joint] = rotations.get(joint, 0.0) + angle * weight
    gaze = [base.gaze[0] + (overlay.gaze[0] - base.gaze[0]) * weight,
            base.gaze[1] + (overlay.gaze[1] - base.gaze[1]) * weight]
    mouth = base.mouth_open + (overlay.mouth_open - base.mouth_open) * weight
    expression = overlay.expression if weight >= 0.5 else base.expression
    return VectorPose(
        root=[base.root[0] + overlay.root[0] * weight,
              base.root[1] + overlay.root[1] * weight],
        rotations=rotations, expression=expression,
        mouth_open=max(0.0, min(1.0, mouth)),
        mouth_curve=base.mouth_curve + (overlay.mouth_curve -
                                        base.mouth_curve) * weight,
        eye_open=base.eye_open + (overlay.eye_open - base.eye_open) * weight,
        eyebrow_height=base.eyebrow_height + (
            overlay.eyebrow_height - base.eyebrow_height) * weight,
        eyebrow_tilt=base.eyebrow_tilt + (
            overlay.eyebrow_tilt - base.eyebrow_tilt) * weight,
        emblem_visible=base.emblem_visible, gaze=gaze)
