"""VS-05: refined articulated engineer rig (elbows, knees, feet, gaze)."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from video_harness.vector import (SVG_NS, VectorComponent, VectorComponentMap,
                                  sha256_text, validate_svg_text,
                                  write_svg_text)
from video_harness.vector_actor import ActorRig, VectorJoint, validate_rig

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "examples" / "harness" / "vector-actor" / "v2"
ASSETS = OUT / "assets"
SOURCE = ASSETS / "source-engineer.svg"


def _g(parent, gid, transform=None):
    node = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": gid})
    if transform:
        node.set("transform", transform)
    return node


def _path(parent, eid, d, fill, stroke="#0B1728", width=5):
    node = ET.SubElement(parent, f"{{{SVG_NS}}}path", {
        "id": eid, "d": d, "fill": fill, "stroke": stroke,
        "stroke-width": str(width), "stroke-linejoin": "round"})
    return node


def _line(parent, eid, d, color, width=4):
    return ET.SubElement(parent, f"{{{SVG_NS}}}path", {
        "id": eid, "d": d, "fill": "none", "stroke": color,
        "stroke-width": str(width), "stroke-linecap": "round"})


def main() -> int:
    ASSETS.mkdir(parents=True, exist_ok=True)
    source_text = SOURCE.read_text(encoding="utf-8")
    write_svg_text(ASSETS / "source-engineer.svg", source_text)
    source = ET.fromstring(source_text)
    by_id = {n.get("id"): n for n in source.iter() if n.get("id")}

    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": "512", "height": "512", "viewBox": "0 0 512 512",
        "role": "img", "aria-label": "Refined articulated engineer"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = (
        "Refined articulated engineer (VS-05)")
    actor = _g(root, "actor-root")
    hips = _g(actor, "hips")

    # Legs: derived segmented components, appearance preserved by palette.
    leg_data = {
        "left": ((232, 300), (226, 380), (220, 456),
                 "M216 300 L248 300 L242 380 L210 380 Z",
                 "M210 380 L242 380 L236 456 L204 456 Z",
                 (192, 444)),
        "right": ((280, 300), (286, 380), (292, 456),
                  "M264 300 L296 300 L302 380 L270 380 Z",
                  "M270 380 L302 380 L308 456 L276 456 Z",
                  (264, 444)),
    }
    for side, (hip, knee, ankle, thigh_d, shin_d, foot_xy) in leg_data.items():
        thigh = _g(hips, f"leg-{side}-thigh")
        _path(thigh, f"thigh-{side}", thigh_d, "#182F4F")
        _line(thigh, f"thigh-stripe-{side}",
              f"M{hip[0] - 4} 322 L{knee[0] - 4} 372", "#2A9DB8", 4)
        shin = _g(thigh, f"leg-{side}-shin")
        _path(shin, f"shin-{side}", shin_d, "#182F4F")
        _line(shin, f"shin-stripe-{side}",
              f"M{knee[0] - 2} 390 L{ankle[0] - 2} 444", "#2A9DB8", 4)
        foot = _g(shin, f"foot-{side}")
        ET.SubElement(foot, f"{{{SVG_NS}}}rect", {
            "id": f"shoe-{side}", "x": str(foot_xy[0]), "y": str(foot_xy[1]),
            "width": "58", "height": "26", "rx": "10",
            "fill": "#12161D", "stroke": "#05070A", "stroke-width": "5"})

    torso = _g(hips, "torso-joint")
    # Arms behind torso.
    arm_data = {
        "left": ((196, 192), (176, 256), (164, 318),
                 "M186 192 L208 192 L188 256 L164 256 Z",
                 "M164 256 L188 256 L176 318 L152 318 Z"),
        "right": ((316, 192), (336, 256), (348, 318),
                  "M304 192 L326 192 L348 256 L324 256 Z",
                  "M324 256 L348 256 L360 318 L336 318 Z"),
    }
    for side, (shoulder, elbow, wrist, upper_d, lower_d) in arm_data.items():
        upper = _g(torso, f"arm-{side}-upper")
        _path(upper, f"upper-{side}", upper_d, "#1D3557")
        fore = _g(upper, f"arm-{side}-fore")
        _path(fore, f"fore-{side}", lower_d, "#1D3557")
        ET.SubElement(fore, f"{{{SVG_NS}}}ellipse", {
            "id": f"hand-{side}", "cx": str(wrist[0]), "cy": str(wrist[1] + 4),
            "rx": "16", "ry": "20", "fill": "#EBC49C",
            "stroke": "#7A5230", "stroke-width": "4"})
        _line(fore, f"hand-lines-{side}",
              f"M{wrist[0] - 10} {wrist[1] + 10} L{wrist[0] + 10} {wrist[1] + 8} "
              f"M{wrist[0] - 10} {wrist[1] + 18} L{wrist[0] + 10} {wrist[1] + 16}",
              "#B07A52", 3)

    # Original torso, belt, neck retain appearance.
    for element_id in ("torso", "belt", "neck"):
        torso.append(by_id[element_id])

    head = _g(torso, "head-joint")
    for element_id in ("head", "hair", "face-details"):
        head.append(by_id[element_id])
    face = by_id["face-details"]
    # Independent gaze: replace the solid eye dots with sclera + pupils.
    for element_id in ("eye-left", "eye-right", "eye-left-highlight",
                       "eye-right-highlight"):
        node = by_id.get(element_id)
        if node is not None and node in list(face):
            face.remove(node)
    for side, cx in (("left", 233), ("right", 279)):
        gaze = _g(face, f"gaze-{side}")
        ET.SubElement(gaze, f"{{{SVG_NS}}}ellipse", {
            "id": f"sclera-{side}", "cx": str(cx), "cy": "122",
            "rx": "8", "ry": "5.5", "fill": "#FFFFFF",
            "stroke": "#7A5230", "stroke-width": "1.5"})
        ET.SubElement(gaze, f"{{{SVG_NS}}}circle", {
            "id": f"pupil-{side}", "cx": str(cx), "cy": "122", "r": "2.8",
            "fill": "#14181F"})
    ET.SubElement(face, f"{{{SVG_NS}}}path", {
        "id": "mouth-smile", "d": "M238 158 Q256 170 274 158",
        "fill": "none", "stroke": "#8A5A50", "stroke-width": "5",
        "stroke-linecap": "round", "display": "none"})
    ET.SubElement(face, f"{{{SVG_NS}}}path", {
        "id": "mouth-tense", "d": "M240 160 L272 160",
        "fill": "none", "stroke": "#8A5A50", "stroke-width": "4",
        "stroke-linecap": "round", "display": "none"})
    ET.SubElement(face, f"{{{SVG_NS}}}ellipse", {
        "id": "mouth-open", "cx": "256", "cy": "160", "rx": "13", "ry": "2",
        "fill": "#5B2E2A", "stroke": "#8A5A50", "stroke-width": "2",
        "display": "none"})

    rig_text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(rig_text)
    if not validation.ok:
        raise SystemExit(f"rig v2 profile invalid: {validation.errors}")
    write_svg_text(ASSETS / "engineer-rig-v2.svg", rig_text)

    rig = ActorRig(
        actor_id="CHAR-VS05-ENGINEER", source_sha256=sha256_text(rig_text),
        mouth_smile_id="mouth-smile", mouth_tense_id="mouth-tense",
        pupil_left_id="pupil-left", pupil_right_id="pupil-right",
        joints=[
            VectorJoint(id="actor-root", parent=None, pivot=[0, 0],
                        kind="root"),
            VectorJoint(id="hips", parent="actor-root", pivot=[256, 300]),
            VectorJoint(id="leg-left-thigh", parent="hips", pivot=[232, 300],
                        limits=[-32, 32]),
            VectorJoint(id="leg-left-shin", parent="leg-left-thigh",
                        pivot=[226, 380], limits=[-55, 5]),
            VectorJoint(id="foot-left", parent="leg-left-shin",
                        pivot=[220, 456], limits=[-45, 45]),
            VectorJoint(id="leg-right-thigh", parent="hips", pivot=[280, 300],
                        limits=[-32, 32]),
            VectorJoint(id="leg-right-shin", parent="leg-right-thigh",
                        pivot=[286, 380], limits=[-55, 5]),
            VectorJoint(id="foot-right", parent="leg-right-shin",
                        pivot=[292, 456], limits=[-45, 45]),
            VectorJoint(id="torso-joint", parent="hips", pivot=[256, 300],
                        limits=[-12, 12]),
            VectorJoint(id="arm-left-upper", parent="torso-joint",
                        pivot=[196, 192], limits=[-120, 95]),
            VectorJoint(id="arm-left-fore", parent="arm-left-upper",
                        pivot=[176, 256], limits=[0, 145]),
            VectorJoint(id="arm-right-upper", parent="torso-joint",
                        pivot=[316, 192], limits=[-120, 95]),
            VectorJoint(id="arm-right-fore", parent="arm-right-upper",
                        pivot=[336, 256], limits=[-145, 0]),
            VectorJoint(id="head-joint", parent="torso-joint",
                        pivot=[256, 165], limits=[-22, 22]),
        ])
    errors = validate_rig(rig_text, rig)
    if errors:
        raise SystemExit(f"rig v2 invalid: {errors}")
    write_svg_text(ASSETS / "rig-v2.json",
                   rig.model_dump_json(indent=2) + "\n")

    components: list[VectorComponent] = []
    def walk(node, parent):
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
        asset_id="CHAR-VS05-ENGINEER", version="v2",
        source_sha256=sha256_text(rig_text), components=components)
    write_svg_text(ASSETS / "rig-v2-components.json",
                   mapping.model_dump_json(indent=2) + "\n")
    report = {
        "source": str(SOURCE.relative_to(REPO)),
        "source_sha256": sha256_text(source_text),
        "rig_sha256": sha256_text(rig_text),
        "joints": [j.model_dump() for j in rig.joints],
        "groups": [c.id for c in components],
        "profile_metrics": validation.metrics,
        "refinements": [
            "segmented upper/lower arms with elbow pivots",
            "segmented thighs/shins with knee pivots",
            "independent foot groups",
            "independent sclera/pupils for gaze",
            "smile/tense mouth variants and open mouth",
            "joint limits recorded and enforced",
        ],
    }
    write_svg_text(OUT / "rig-v2-build.json",
                   json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in (
        "source_sha256", "rig_sha256", "profile_metrics")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
