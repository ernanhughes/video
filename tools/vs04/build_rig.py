"""Build a derived articulated rig from the accepted constrained engineer.

The original generated SVG is preserved unchanged. The rig wraps real groups
with joint pivots and splits the combined leg/shoe groups; it does not redraw
the artwork.
"""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from video_harness.vector import (SVG_NS, VectorComponent, VectorComponentMap,
                                  sha256_text, validate_svg_text,
                                  write_svg_text)
from video_harness.vector_actor import ActorRig, VectorJoint, validate_rig

REPO = Path(__file__).resolve().parents[2]
SOURCE = REPO / "build" / "vs03r" / "generated" / "constrained" / "engineer.svg"
OUT = REPO / "examples" / "harness" / "vector-actor"
ASSETS = OUT / "assets"


def _child(parent: ET.Element, tag: str, **attrs) -> ET.Element:
    node = ET.SubElement(parent, f"{{{SVG_NS}}}{tag}")
    for key, value in attrs.items():
        node.set(key.replace("_", "-"), str(value))
    return node


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    source_text = SOURCE.read_text(encoding="utf-8")
    write_svg_text(ASSETS / "source-engineer.svg", source_text)
    source = ET.fromstring(source_text)
    engineer = next(n for n in source.iter()
                    if n.tag.rsplit("}", 1)[-1] == "g"
                    and n.get("id") == "engineer")
    by_id = {n.get("id"): n for n in engineer.iter() if n.get("id")}

    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": "512", "height": "512", "viewBox": "0 0 512 512",
        "role": "img", "aria-label": "Articulated research engineer"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = "Articulated engineer"
    ET.SubElement(root, f"{{{SVG_NS}}}desc").text = (
        "Derived from the accepted constrained engineer; groups wrapped "
        "with joint transforms only.")
    actor = _child(root, "g", id="actor-root")
    hips = _child(actor, "g", id="hips")

    # Legs + their shoes become independent joints.
    for side in ("left", "right"):
        joint = _child(hips, "g", id=f"leg-{side}-joint")
        for element_id in (f"leg-{side}", f"leg-stripe-{side}",
                           f"shoe-{side}"):
            node = by_id[element_id]
            joint.append(node)

    torso_joint = _child(hips, "g", id="torso-joint")
    for element_id in ("arm-left", "arm-right", "neck", "torso", "belt"):
        torso_joint.append(by_id[element_id])
    head_joint = _child(torso_joint, "g", id="head-joint")
    for element_id in ("head", "hair", "face-details"):
        head_joint.append(by_id[element_id])
    face_details = by_id["face-details"]
    mouth_open = _child(face_details, "ellipse", id="mouth-open",
                        cx="256", cy="160", rx="13", ry="2",
                        fill="#5B2E2A", stroke="#8A5A50", stroke_width="2",
                        display="none")

    rig_text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(rig_text)
    if not validation.ok:
        raise SystemExit(f"rig profile invalid: {validation.errors}")
    write_svg_text(ASSETS / "engineer-rig.svg", rig_text)

    rig = ActorRig(
        actor_id="CHAR-VS04-ENGINEER", source_sha256=sha256_text(rig_text),
        joints=[
            VectorJoint(id="actor-root", parent=None, pivot=[0, 0],
                        kind="root"),
            VectorJoint(id="hips", parent="actor-root", pivot=[256, 300]),
            VectorJoint(id="leg-left-joint", parent="hips", pivot=[248, 300]),
            VectorJoint(id="leg-right-joint", parent="hips", pivot=[264, 300]),
            VectorJoint(id="torso-joint", parent="hips", pivot=[256, 300]),
            VectorJoint(id="arm-left", parent="torso-joint", pivot=[196, 192]),
            VectorJoint(id="arm-right", parent="torso-joint", pivot=[316, 192]),
            VectorJoint(id="head-joint", parent="torso-joint", pivot=[256, 165]),
        ])
    errors = validate_rig(rig_text, rig)
    if errors:
        raise SystemExit(f"rig invalid: {errors}")
    write_svg_text(ASSETS / "rig.json", rig.model_dump_json(indent=2) + "\n")

    # Explicit component map over the derived groups.
    components: list[VectorComponent] = []
    def walk(node, parent: str | None) -> None:
        for child in list(node):
            if child.tag.rsplit("}", 1)[-1] != "g":
                continue
            cid = child.get("id")
            if not cid:
                continue
            components.append(VectorComponent(id=cid, group_id=cid,
                                              parent=parent, role=cid))
            walk(child, cid)
    walk(root, None)
    mapping = VectorComponentMap(
        asset_id="CHAR-VS04-ENGINEER", version="v1",
        source_sha256=sha256_text(rig_text), components=components)
    write_svg_text(ASSETS / "rig-components.json",
                   mapping.model_dump_json(indent=2) + "\n")

    report = {
        "source": str(SOURCE.relative_to(REPO)),
        "source_sha256": sha256_text(source_text),
        "rig_sha256": sha256_text(rig_text),
        "joints": [j.model_dump() for j in rig.joints],
        "groups": [c.id for c in components],
        "profile_metrics": validation.metrics,
        "source_preserved": True,
        "refinements": [
            "split combined legs/shoes into independent leg joints",
            "wrapped head/hair/face-details under a head joint",
            "added mouth-open ellipse for approximate speaking",
            "removed background/ground-shadow/ground-line from actor asset",
        ],
    }
    write_svg_text(OUT / "rig-build.json",
                   json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2)[:2500])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
