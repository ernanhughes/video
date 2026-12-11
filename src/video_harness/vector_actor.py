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


class ActorRig(BaseModel):
    schema_version: str = "vs04-rig/0.1"
    actor_id: str = Field(min_length=1)
    source_sha256: str = Field(min_length=64, max_length=64)
    joints: list[VectorJoint] = Field(min_length=1)
    mouth_line_id: str = "mouth"
    mouth_open_id: str = "mouth-open"
    eyebrow_left_id: str = "eyebrow-left"
    eyebrow_right_id: str = "eyebrow-right"
    emblem_id: str = "emblem"


class VectorPose(BaseModel):
    root: list[float] = Field(default_factory=lambda: [0.0, 0.0],
                              min_length=2, max_length=2)
    rotations: dict[str, float] = Field(default_factory=dict)
    expression: Literal["neutral", "concerned", "surprised",
                        "speaking"] = "neutral"
    mouth_open: float = Field(default=0.0, ge=0.0, le=1.0)
    emblem_visible: bool = True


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
    left = _find(root, rig.eyebrow_left_id)
    right = _find(root, rig.eyebrow_right_id)
    if left is not None and right is not None:
        for eyebrow in (left, right):
            if "transform" in eyebrow.attrib:
                del eyebrow.attrib["transform"]
        if pose.expression == "concerned":
            left.set("transform", "rotate(9 233 106)")
            right.set("transform", "rotate(-9 279 106)")
        elif pose.expression == "surprised":
            left.set("transform", "translate(0 -5)")
            right.set("transform", "translate(0 -5)")
    result = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(result)
    if not validation.ok:
        raise RigError("posed SVG invalid: " + "; ".join(validation.errors))
    return result


def pose_fingerprint(svg: str) -> str:
    return hashlib.sha256(svg.encode("utf-8")).hexdigest()


def write_pose(path: Path, svg: str) -> Path:
    return write_svg_text(path, svg)
