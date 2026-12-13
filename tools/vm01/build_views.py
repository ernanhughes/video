"""VM-01: persistent multi-view artwork for Volker and Julia.

The views are deterministic 2D derivations of the accepted cutout artwork, not
independent generated portraits and not a 3D character.  Front, three-quarter,
rear-three-quarter and rear views reuse the existing 14-joint hierarchy.  The
rear views remove face-specific components and add back-of-head/costume
components; the sidecar records what is hidden by orientation.
"""

from __future__ import annotations

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (SVG_NS, render_svg, sha256_text,
                                  validate_svg_text, write_svg_text)
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose, validate_rig

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
CHARS = VM / "characters"
VP01 = REPO / "productions" / "vp-01" / "characters"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find(root: ET.Element, element_id: str) -> ET.Element | None:
    for node in root.iter():
        if node.get("id") == element_id:
            return node
    return None


def _parent(root: ET.Element, node: ET.Element) -> ET.Element | None:
    for candidate in root.iter():
        if node in list(candidate):
            return candidate
    return None


def _remove(root: ET.Element, element_id: str) -> None:
    node = _find(root, element_id)
    if node is None:
        return
    parent = _parent(root, node)
    if parent is not None:
        parent.remove(node)


def _add(parent: ET.Element, tag: str, **attrs: str) -> ET.Element:
    return ET.SubElement(parent, f"{{{SVG_NS}}}{tag}",
                         {key.replace("_", "-"): str(value)
                          for key, value in attrs.items()})


def _set(root: ET.Element, element_id: str, **attrs: str) -> None:
    node = _find(root, element_id)
    if node is None:
        return
    for key, value in attrs.items():
        node.set(key.replace("_", "-"), value)


def _base(actor: str) -> tuple[str, dict, dict]:
    if actor == "volker":
        svg = (VP01 / "volker-rig.svg").read_text(encoding="utf-8")
        rig = json.loads((VP01 / "volker-rig.json").read_text(encoding="utf-8"))
        palette = {"hair": "#C4C9CF", "hair_dark": "#7A818A",
                   "suit": "#2B3038", "suit_dark": "#1B1F25",
                   "skin": "#D6B08D", "skin_dark": "#7B5A3C",
                   "accent": "#8C2F39"}
    else:
        svg = (VP01 / "julia-rig.svg").read_text(encoding="utf-8")
        rig = json.loads((VP01 / "julia-rig.json").read_text(encoding="utf-8"))
        palette = {"hair": "#17171D", "hair_dark": "#0A0A0D",
                   "suit": "#4C2E3B", "suit_dark": "#34202A",
                   "skin": "#D8A47C", "skin_dark": "#7A4F34",
                   "accent": "#C7A36B"}
    return svg, rig, palette


def _rear(svg: str, palette: dict, actor: str) -> str:
    root = ET.fromstring(svg)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = f"{actor.title()} rear view"
    root.set("aria-label", f"{actor.title()} rear view")
    # Remove face and front-only costume details.
    for element_id in (
            "face-details", "badge", "emblem", "pocket-left", "pocket-right",
            "pocket-square", "tie", "shirt-front", "lapel-left",
            "lapel-right", "zipper", "zipper-pull", "lapel-pin",
            "glasses", "age-line-left", "age-line-right", "forehead-line",
            "scarf"):
        _remove(root, element_id)
    _set(root, "face", fill=palette["hair"],
         stroke=palette["hair_dark"])
    _set(root, "neck-shape", fill=palette["skin"],
         stroke=palette["skin_dark"])
    _set(root, "torso-uniform", fill=palette["suit"],
         stroke=palette["suit_dark"])
    _set(root, "shoulder-panel-left", fill=palette["suit_dark"])
    _set(root, "shoulder-panel-right", fill=palette["suit_dark"])
    _set(root, "collar-shape", fill=palette["suit_dark"])
    _set(root, "collar-trim", stroke=palette["accent"])
    hair = _find(root, "hair")
    if hair is not None:
        _add(hair, "path", id="rear-hair",
             d="M200 110 Q200 48 256 44 Q312 48 312 110 L312 178 "
               "Q300 194 256 194 Q212 194 200 178 Z",
             fill=palette["hair"], stroke=palette["hair_dark"],
             stroke_width="5", stroke_linejoin="round")
        _add(hair, "path", id="rear-part", d="M256 48 L256 188",
             fill="none", stroke=palette["hair_dark"], stroke_width="2",
             opacity="0.55")
    torso = _find(root, "torso")
    if torso is not None:
        _add(torso, "path", id="back-yoke",
             d="M188 178 L324 178 L316 232 L196 232 Z",
             fill=palette["suit_dark"], opacity="0.65")
        _add(torso, "path", id="back-seam", d="M256 210 L256 300",
             fill="none", stroke=palette["suit_dark"], stroke_width="3")
        _add(torso, "path", id="back-vent", d="M244 272 L256 300 L268 272",
             fill="none", stroke=palette["suit_dark"], stroke_width="3")
        _add(torso, "path", id="rear-collar",
             d="M226 178 L256 202 L286 178 L292 188 L256 218 L220 188 Z",
             fill=palette["suit_dark"], stroke=palette["suit_dark"],
             stroke_width="3")
    # Julia keeps a scarf tail visible from the back; Volker gets a back vent.
    if actor == "julia":
        torso = _find(root, "torso")
        if torso is not None:
            _add(torso, "path", id="scarf-tail",
                 d="M256 210 L266 292 L252 292 Z",
                 fill=palette["accent"], opacity="0.85")
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"{actor} rear invalid: {validation.errors}")
    return text


def _rear_three_quarter(svg: str, palette: dict, actor: str) -> str:
    root = ET.fromstring(svg)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = f"{actor.title()} rear three-quarter view"
    root.set("aria-label", f"{actor.title()} rear three-quarter view")
    head = _find(root, "head-joint")
    if head is not None:
        # A narrow cheek/jaw edge and one ear read as a turned-away view.
        _add(head, "path", id="three-quarter-jaw",
             d="M296 120 Q316 132 306 164 Q300 178 286 184 L286 150 Z",
             fill=palette["skin"], stroke=palette["skin_dark"],
             stroke_width="3")
        _add(head, "circle", id="three-quarter-ear", cx="306", cy="128",
             r="8", fill=palette["skin"], stroke=palette["skin_dark"],
             stroke_width="3")
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"{actor} rear3q invalid: {validation.errors}")
    return text


def _three_quarter(svg: str, palette: dict, actor: str) -> str:
    root = ET.fromstring(svg)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = f"{actor.title()} three-quarter view"
    root.set("aria-label", f"{actor.title()} three-quarter view")
    details = _find(root, "face-details")
    if details is not None:
        details.set("transform", "translate(-7 0)")
    hair = _find(root, "hair")
    if hair is not None:
        _add(hair, "path", id="three-quarter-side-hair",
             d="M292 82 Q320 92 316 146 Q312 174 292 186 L286 150 "
               "Q300 126 292 82 Z",
             fill=palette["hair"], stroke=palette["hair_dark"],
             stroke_width="4")
    head = _find(root, "head-joint")
    if head is not None:
        _add(head, "circle", id="three-quarter-ear", cx="310", cy="128",
             r="8", fill=palette["skin"], stroke=palette["skin_dark"],
             stroke_width="3")
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"{actor} 3q invalid: {validation.errors}")
    return text


def _write_view(actor: str, view: str, svg: str, base_rig: dict,
                orientation: str, orientation_deg: int,
                supported_expressions: list[str]) -> dict:
    name = f"{actor}-{view}"
    svg_path = CHARS / f"{name}.svg"
    write_svg_text(svg_path, svg)
    rig = dict(base_rig)
    rig["source_sha256"] = sha256_text(svg)
    if view in ("rear", "rear-three-quarter"):
        rig["mouth_line_id"] = ""
        rig["mouth_open_id"] = ""
        rig["mouth_smile_id"] = None
        rig["mouth_tense_id"] = None
        rig["eyebrow_left_id"] = ""
        rig["eyebrow_right_id"] = ""
        rig["emblem_id"] = ""
        rig["pupil_left_id"] = None
        rig["pupil_right_id"] = None
    rig_path = CHARS / f"{name}-rig.json"
    rig_path.write_text(json.dumps(rig, indent=2) + "\n", encoding="utf-8")
    rig_model = ActorRig.model_validate(rig)
    errors = validate_rig(svg, rig_model)
    if errors:
        raise SystemExit(f"{name} rig invalid: {errors}")
    return {
        "schema_version": "vm-01-actor-view/0.1",
        "actor_id": base_rig["actor_id"],
        "appearance_version": "v1",
        "view_id": name,
        "orientation": orientation,
        "orientation_deg": orientation_deg,
        "svg": f"characters/{name}.svg",
        "rig": f"characters/{name}-rig.json",
        "source_digest": sha256_text(svg),
        "rig_compatibility": "reuses the accepted 14-joint hierarchy; pivots "
                             "unchanged for this 2D derivation",
        "local_coordinate_system": "512x512 actor-local, y down",
        "rest_pose": "neutral",
        "ground_anchor": [256, 470],
        "hand_anchors": {"left": [164, 322], "right": [348, 322]},
        "costume_attachments": (["notebook"] if actor == "julia" else
                                ["tie", "lapel-pin"]),
        "supported_expressions": supported_expressions,
        "supported_motions": ["idle", "walk", "step_back", "turn"],
        "limitations": (["face hidden by orientation"]
                        if view in ("rear", "rear-three-quarter") else
                        ["2D three-quarter approximation, not 3D rotation"]),
    }


def _contact_sheet(views: list[dict]) -> dict:
    sheet = Image.new("RGB", (4 * 330, 2 * 390 + 50), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 17)
    small = ImageFont.truetype("arial.ttf", 13)
    draw.text((14, 12), "VM-01 multi-view actor sheet — derived from accepted rigs",
              fill=(232, 238, 244), font=font)
    for index, view in enumerate(views):
        svg = (VM / view["svg"]).read_text(encoding="utf-8")
        rig = ActorRig.model_validate_json(
            (VM / view["rig"]).read_text(encoding="utf-8"))
        pose = VectorPose()
        posed = evaluate_pose(svg, rig, pose)
        path = CHARS / f"{view['view_id']}-rest.svg"
        write_svg_text(path, posed)
        png = CHARS / f"{view['view_id']}-rest.png"
        render_svg(path, png, size=(300, 300))
        image = Image.open(png).convert("RGBA")
        x = 10 + (index % 4) * 330
        y = 48 + (index // 4) * 390
        sheet.paste(image, (x, y), image)
        draw.text((x, y + 306), view["view_id"],
                  fill=(232, 238, 244), font=small)
        draw.text((x, y + 324), f"{view['orientation']} "
                  f"({view['orientation_deg']}°)",
                  fill=(170, 186, 200), font=small)
    path = VM / "reports" / "multi-view-sheet.png"
    sheet.save(path)
    return {"path": "reports/multi-view-sheet.png", "sha256": sha(path)}


def main() -> int:
    for directory in (CHARS, VM / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    views: list[dict] = []
    for actor in ("volker", "julia"):
        svg, rig, palette = _base(actor)
        front = _write_view(actor, "front", svg, rig, "front", 0,
                            ["neutral", "concerned", "surprised",
                             "speaking", "tense"])
        three = _write_view(actor, "three-quarter",
                            _three_quarter(svg, palette, actor), rig,
                            "three-quarter", 35,
                            ["neutral", "concerned", "surprised",
                             "speaking", "tense"])
        rear3q = _write_view(actor, "rear-three-quarter",
                             _rear_three_quarter(
                                 _rear(svg, palette, actor), palette, actor),
                             rig, "rear-three-quarter", 145, ["none"])
        rear = _write_view(actor, "rear", _rear(svg, palette, actor), rig,
                           "rear", 180, ["none"])
        views.extend([front, three, rear3q, rear])
    sheet = _contact_sheet(views)
    manifest = {
        "schema_version": "vm-01-views/0.1",
        "actors": {
            "volker": {"primary": True,
                       "views": [v["view_id"] for v in views
                                 if v["actor_id"].endswith("VOLKER")]},
            "julia": {"primary": False,
                      "views": [v["view_id"] for v in views
                                if v["actor_id"].endswith("JULIA")]},
        },
        "views": views,
        "contact_sheet": sheet,
        "note": "2D view substitution, not continuous 3D rotation; rear views "
                "remove face-specific components and are not expression-capable",
    }
    (VM / "views.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                   encoding="utf-8")
    print(json.dumps({"views": [v["view_id"] for v in views],
                      "sheet": sheet}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
