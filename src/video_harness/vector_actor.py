"""VS-04: articulated vector actor — rig validation and deterministic poses.

The rig is a derived SVG that preserves the accepted generated artwork; only
groups are wrapped with joint transforms. Pose evaluation sets joint
rotations, root translation, expression and mouth state, then validates the
result with the accepted safe SVG profile.

This is a 2D cutout rig, not a skeletal/mesh or 3D rig. Distinguish:
- whole-character translation;
- articulated limb rotation;
- approximate mouth opening, never lip-sync.
"""

from __future__ import annotations

import hashlib
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from video_harness.vector import (SVG_NS, sha256_text, validate_svg_text,
                                  write_svg_text)


class RigError(RuntimeError):
    pass


class VectorJoint(BaseModel):
    id: str = Field(min_length=1)
    parent: str | None = None
    pivot: list[float] = Field(min_length=2, max_length=2)
    kind: Literal["root", "rotate"] = "rotate"
    limits: list[float] | None = Field(default=None, min_length=2,
                                       max_length=2)


class ActorRig(BaseModel):
    schema_version: str = "vs04-rig/0.1"
    actor_id: str = Field(min_length=1)
    source_sha256: str = Field(min_length=64, max_length=64)
    joints: list[VectorJoint] = Field(min_length=1)
    mouth_line_id: str = "mouth"
    mouth_open_id: str = "mouth-open"
    mouth_smile_id: str | None = None
    mouth_tense_id: str | None = None
    eyebrow_left_id: str = "eyebrow-left"
    eyebrow_right_id: str = "eyebrow-right"
    emblem_id: str = "emblem"
    pupil_left_id: str | None = None
    pupil_right_id: str | None = None
    eye_left_id: str | None = "sclera-left"
    eye_right_id: str | None = "sclera-right"


class VectorPose(BaseModel):
    root: list[float] = Field(default_factory=lambda: [0.0, 0.0],
                              min_length=2, max_length=2)
    rotations: dict[str, float] = Field(default_factory=dict)
    expression: Literal["neutral", "concerned", "surprised", "speaking",
                        "happy", "tense"] = "neutral"
    mouth_open: float = Field(default=0.0, ge=0.0, le=1.0)
    mouth_curve: float = Field(default=0.0, ge=-1.0, le=1.0)
    eye_open: float = Field(default=1.0, ge=0.0, le=1.25)
    eyebrow_height: float = Field(default=0.0, ge=-8.0, le=8.0)
    eyebrow_tilt: float = Field(default=0.0, ge=-20.0, le=20.0)
    emblem_visible: bool = True
    gaze: list[float] = Field(default_factory=lambda: [0.0, 0.0],
                              min_length=2, max_length=2)


def _find(root: ET.Element, element_id: str) -> ET.Element | None:
    for node in root.iter():
        if node.get("id") == element_id:
            return node
    return None


def validate_rig(rig_svg: str, rig: ActorRig) -> list[str]:
    errors = validate_svg_text(rig_svg).errors
    if sha256_text(rig_svg) != rig.source_sha256:
        errors.append("rig source digest mismatch")
    ids = {joint.id for joint in rig.joints}
    if len(ids) != len(rig.joints):
        errors.append("duplicate joint ids")
    for joint in rig.joints:
        if _find(ET.fromstring(rig_svg), joint.id) is None:
            errors.append(f"joint group not found: {joint.id}")
        if joint.parent is not None and joint.parent not in ids:
            errors.append(f"joint {joint.id} parent {joint.parent} missing")
        if not (0 <= joint.pivot[0] <= 512 and 0 <= joint.pivot[1] <= 512):
            errors.append(f"joint {joint.id} pivot outside canvas")
        if joint.limits is not None:
            if joint.limits[0] > joint.limits[1]:
                errors.append(f"joint {joint.id} limits reversed")
            elif not (-180 <= joint.limits[0] <= joint.limits[1] <= 180):
                errors.append(f"joint {joint.id} limits outside [-180,180]")
    # parent cycle
    by_id = {joint.id: joint for joint in rig.joints}
    for joint in rig.joints:
        seen: set[str] = set()
        current = joint
        while current is not None:
            if current.id in seen:
                errors.append(f"joint parent cycle at {current.id}")
                break
            seen.add(current.id)
            current = by_id.get(current.parent) if current.parent else None
    return errors


def evaluate_pose(rig_svg: str, rig: ActorRig,
                  pose: VectorPose) -> str:
    errors = validate_rig(rig_svg, rig)
    if errors:
        raise RigError("invalid rig: " + "; ".join(errors))
    root = ET.fromstring(rig_svg)
    for joint in rig.joints:
        group = _find(root, joint.id)
        if group is None:
            raise RigError(f"joint group not found: {joint.id}")
        if joint.kind == "root":
            group.set("transform",
                      f"translate({pose.root[0]:.3f} {pose.root[1]:.3f})")
        else:
            angle = float(pose.rotations.get(joint.id, 0.0))
            if joint.limits is not None and not (
                    joint.limits[0] <= angle <= joint.limits[1]):
                raise RigError(
                    f"joint {joint.id} angle {angle:.2f} outside "
                    f"{joint.limits}")
            group.set("transform",
                      f"rotate({angle:.3f} {joint.pivot[0]:.3f} "
                      f"{joint.pivot[1]:.3f})")
    emblem = _find(root, rig.emblem_id)
    if emblem is not None:
        emblem.set("display", "inline" if pose.emblem_visible else "none")
    mouth = _find(root, rig.mouth_line_id)
    mouth_open = _find(root, rig.mouth_open_id)
    openness = pose.mouth_open
    if pose.expression == "surprised":
        openness = max(openness, 0.75)
    if pose.expression == "speaking":
        openness = max(openness, 0.35)
    if mouth is not None and mouth_open is not None:
        mouth.set("display", "none" if openness > 0.05 else "inline")
        mouth_open.set("display", "inline" if openness > 0.05 else "none")
        mouth_open.set("ry", f"{2 + 7 * openness:.2f}")
    smile = _find(root, rig.mouth_smile_id) if rig.mouth_smile_id else None
    tense = _find(root, rig.mouth_tense_id) if rig.mouth_tense_id else None
    curve = pose.mouth_curve
    if pose.expression == "happy":
        curve = max(curve, 0.6)
    elif pose.expression == "tense":
        curve = min(curve, -0.5)
    if smile is not None and tense is not None:
        smile.set("display", "inline" if curve > 0.15
                  and openness <= 0.05 else "none")
        tense.set("display", "inline" if curve < -0.15
                  and openness <= 0.05 else "none")
        if (curve > 0.15 or curve < -0.15) and openness <= 0.05:
            if mouth is not None:
                mouth.set("display", "none")
    for pupil_id in (rig.pupil_left_id, rig.pupil_right_id):
        pupil = _find(root, pupil_id) if pupil_id else None
        if pupil is not None:
            pupil.set("transform",
                      f"translate({pose.gaze[0]:.2f} {pose.gaze[1]:.2f})")
            if pose.eye_open < 0.95:
                pupil.set("r", f"{max(0.5, 2.8 * pose.eye_open):.2f}")
    for eye_id in (rig.eye_left_id, rig.eye_right_id):
        eye = _find(root, eye_id) if eye_id else None
        if eye is not None:
            eye.set("ry", f"{max(0.8, 5.5 * pose.eye_open):.2f}")
    left = _find(root, rig.eyebrow_left_id) if rig.eyebrow_left_id else None
    right = _find(root, rig.eyebrow_right_id) if rig.eyebrow_right_id else None
    if left is not None and right is not None:
        expression_transform = ""
        if pose.expression == "concerned":
            expression_transform = "rotate(9 233 106)"
        elif pose.expression == "surprised":
            expression_transform = "translate(0 -5)"
        for eyebrow, center in ((left, (233, 106)), (right, (279, 106))):
            if "transform" in eyebrow.attrib:
                del eyebrow.attrib["transform"]
            pieces = []
            if pose.eyebrow_height:
                pieces.append(f"translate(0 {-pose.eyebrow_height:.2f})")
            if pose.eyebrow_tilt:
                sign = 1 if eyebrow is left else -1
                pieces.append(
                    f"rotate({sign * pose.eyebrow_tilt:.2f} "
                    f"{center[0]} {center[1]})")
            if expression_transform:
                pieces.append(expression_transform)
            if pieces:
                eyebrow.set("transform", " ".join(pieces))
    result = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(result)
    if not validation.ok:
        raise RigError("posed SVG invalid: " + "; ".join(validation.errors))
    return result


def pose_fingerprint(svg: str) -> str:
    return hashlib.sha256(svg.encode("utf-8")).hexdigest()


def write_pose(path: Path, svg: str) -> Path:
    return write_svg_text(path, svg)
