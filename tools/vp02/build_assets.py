"""VP-02 assets: Patrick, Sheila, kitchen, props and dialogue."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import wave
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (SVG_NS, render_svg, sha256_text,
                                  validate_svg_text, write_svg_text)
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose, validate_rig

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
CHARS = PROD / "characters"
ASSETS = PROD / "assets"
AUDIO = PROD / "audio"
BASE = REPO / "productions" / "vp-01" / "characters"
WIDTH = 2560
HEIGHT = 1440
GROUND = 1124.0
FPS = 24
RATE = 44100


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


def _base(actor: str) -> tuple[str, dict]:
    if actor == "patrick":
        svg = (BASE / "volker-rig.svg").read_text(encoding="utf-8")
        rig = json.loads((BASE / "volker-rig.json").read_text(encoding="utf-8"))
    else:
        svg = (BASE / "julia-rig.svg").read_text(encoding="utf-8")
        rig = json.loads((BASE / "julia-rig.json").read_text(encoding="utf-8"))
    return svg, rig


def build_patrick() -> str:
    svg, _rig = _base("patrick")
    root = ET.fromstring(svg)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = "Patrick Callaghan"
    root.set("aria-label", "Patrick Callaghan, articulated vector actor")
    _set(root, "hair-shape", fill="#4A3428", stroke="#2A1C14",
         d="M202 118 Q198 52 250 44 Q300 40 312 84 Q318 104 306 118 "
           "Q294 82 258 78 Q232 80 220 96 Q210 106 202 118 Z")
    for element_id in ("face", "ear-left", "ear-right", "hand-left",
                       "hand-right", "neck-shape"):
        _set(root, element_id, fill="#D2A57E", stroke="#7A5230")
    _set(root, "torso-uniform", fill="#4A4F55", stroke="#24282D")
    _set(root, "shoulder-panel-left", fill="#3A3F45")
    _set(root, "shoulder-panel-right", fill="#3A3F45")
    _set(root, "collar-shape", fill="#2F343A")
    _set(root, "collar-trim", stroke="#8A8F95")
    _set(root, "zipper", stroke="none")
    _set(root, "zipper-pull", fill="none")
    _set(root, "pocket-left", fill="#41464C")
    _set(root, "pocket-right", fill="#41464C")
    _set(root, "belt-band", fill="#2E3338")
    _set(root, "belt-buckle", fill="#8A8F95", stroke="#5A616A")
    _set(root, "shoe-left", fill="#17191C")
    _set(root, "shoe-right", fill="#17191C")
    _set(root, "badge-plate", fill="#DDE2E8")
    _set(root, "badge-dot", fill="#8C2F39")
    for element_id in ("shirt-front", "tie", "lapel-left", "lapel-right",
                       "pocket-square", "lapel-pin", "badge", "emblem"):
        _remove(root, element_id)
    torso = _find(root, "torso")
    if torso is not None:
        _add(torso, "path", id="jumper-collar",
             d="M226 178 L256 208 L286 178 L296 190 L256 224 L216 190 Z",
             fill="#2F343A", stroke="#1F2328", stroke_width="3")
        _add(torso, "path", id="jumper-rib",
             d="M196 288 L316 288", stroke="#353A40", stroke_width="4")
        _add(torso, "path", id="jumper-rib-2",
             d="M196 296 L316 296", stroke="#353A40", stroke_width="3")
    details = _find(root, "face-details")
    if details is not None:
        _add(details, "path", id="stubble-a", d="M224 150 L232 154 M240 156 "
             "L248 158 M264 158 L272 156 M280 154 L288 150",
             stroke="#6B4A36", stroke_width="2", fill="none",
             opacity="0.7")
        _add(details, "path", id="tired-line-left", d="M218 132 L228 130",
             stroke="#A77C5A", stroke_width="2", fill="none")
        _add(details, "path", id="tired-line-right", d="M284 130 L294 132",
             stroke="#A77C5A", stroke_width="2", fill="none")
    text = ET.tostring(root, encoding="unicode")
    if not validate_svg_text(text).ok:
        raise SystemExit("Patrick SVG invalid")
    return text


def build_sheila() -> str:
    svg, _rig = _base("sheila")
    root = ET.fromstring(svg)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = "Sheila Murphy"
    root.set("aria-label", "Sheila Murphy, articulated vector actor")
    _set(root, "hair-shape", fill="#6B3A2A", stroke="#3A1E14",
         d="M200 118 Q198 50 256 44 Q314 50 312 118 L306 152 Q300 166 290 "
           "166 L286 124 Q280 98 256 98 Q232 98 226 124 L222 166 Q212 166 "
           "206 152 Z")
    for element_id in ("face", "ear-left", "ear-right", "hand-left",
                       "hand-right", "neck-shape"):
        _set(root, element_id, fill="#D8A47C", stroke="#7A4F34")
    _set(root, "torso-uniform", fill="#3E5A52", stroke="#1E302B")
    _set(root, "shoulder-panel-left", fill="#2E443E")
    _set(root, "shoulder-panel-right", fill="#2E443E")
    _set(root, "collar-shape", fill="#253832")
    _set(root, "collar-trim", stroke="#C7A36B")
    _set(root, "pocket-left", fill="#355048")
    _set(root, "pocket-right", fill="#355048")
    _set(root, "belt-band", fill="#24332E")
    _set(root, "belt-buckle", fill="#C7A36B", stroke="#7A6448")
    _set(root, "shoe-left", fill="#1A1A1C")
    _set(root, "shoe-right", fill="#1A1A1C")
    _set(root, "badge-plate", fill="#E9DFC9")
    _set(root, "badge-dot", fill="#8C3D4E")
    for element_id in ("notebook", "emblem", "scarf"):
        _remove(root, element_id)
    torso = _find(root, "torso")
    if torso is not None:
        _add(torso, "path", id="coat-collar",
             d="M226 178 L256 210 L286 178 L298 192 L256 232 L214 192 Z",
             fill="#C7A36B", stroke="#7A6448", stroke_width="3")
        _add(torso, "path", id="coat-placket", d="M256 208 L256 300",
             stroke="#253832", stroke_width="4")
        for index, y in enumerate((224, 252, 280)):
            _add(torso, "circle", id=f"coat-button-{index}", cx="256",
                 cy=str(y), r="4", fill="#C7A36B", stroke="#7A6448",
                 stroke_width="2")
        _add(torso, "path", id="rain-highlight-left",
             d="M214 210 L206 286", stroke="#6F8A82", stroke_width="3",
             opacity="0.55")
    hair = _find(root, "hair")
    if hair is not None:
        _add(hair, "circle", id="hair-bun", cx="256", cy="44", r="24",
             fill="#6B3A2A", stroke="#3A1E14", stroke_width="4")
        _add(hair, "path", id="wet-strand-a", d="M224 70 Q240 86 236 104",
             stroke="#8A4A34", stroke_width="2", fill="none")
        _add(hair, "path", id="wet-strand-b", d="M288 70 Q272 86 276 104",
             stroke="#8A4A34", stroke_width="2", fill="none")
    head = _find(root, "head-joint")
    if head is not None:
        _add(head, "circle", id="earring-sheila", cx="200", cy="132", r="4",
             fill="#C7A36B")
    text = ET.tostring(root, encoding="unicode")
    if not validate_svg_text(text).ok:
        raise SystemExit("Sheila SVG invalid")
    return text


def _rear(svg: str, hair: str, hair_dark: str, suit: str, suit_dark: str,
          accent: str) -> str:
    root = ET.fromstring(svg)
    for element_id in ("face-details", "badge", "emblem", "pocket-left",
                       "pocket-right", "pocket-square", "tie", "shirt-front",
                       "lapel-left", "lapel-right", "zipper", "zipper-pull",
                       "lapel-pin", "glasses", "age-line-left",
                       "age-line-right", "forehead-line", "notebook"):
        _remove(root, element_id)
    _set(root, "face", fill=hair, stroke=hair_dark)
    _set(root, "torso-uniform", fill=suit, stroke=suit_dark)
    _set(root, "shoulder-panel-left", fill=suit_dark)
    _set(root, "shoulder-panel-right", fill=suit_dark)
    _set(root, "collar-shape", fill=suit_dark)
    _set(root, "collar-trim", stroke=accent)
    hair_group = _find(root, "hair")
    if hair_group is not None:
        _add(hair_group, "path", id="rear-hair",
             d="M200 110 Q200 48 256 44 Q312 48 312 110 L312 178 "
               "Q300 194 256 194 Q212 194 200 178 Z",
             fill=hair, stroke=hair_dark, stroke_width="5",
             stroke_linejoin="round")
        _add(hair_group, "path", id="rear-part", d="M256 48 L256 188",
             fill="none", stroke=hair_dark, stroke_width="2",
             opacity="0.55")
    torso = _find(root, "torso")
    if torso is not None:
        _add(torso, "path", id="back-yoke",
             d="M188 178 L324 178 L316 232 L196 232 Z",
             fill=suit_dark, opacity="0.65")
        _add(torso, "path", id="back-seam", d="M256 210 L256 300",
             fill="none", stroke=suit_dark, stroke_width="3")
        _add(torso, "path", id="rear-collar",
             d="M226 178 L256 202 L286 178 L292 188 L256 218 L220 188 Z",
             fill=suit_dark, stroke=suit_dark, stroke_width="3")
    text = ET.tostring(root, encoding="unicode")
    if not validate_svg_text(text).ok:
        raise SystemExit("rear view invalid")
    return text


def _rear_three_quarter(svg: str, skin: str, skin_dark: str) -> str:
    root = ET.fromstring(svg)
    head = _find(root, "head-joint")
    if head is not None:
        _add(head, "path", id="three-quarter-jaw",
             d="M296 120 Q316 132 306 164 Q300 178 286 184 L286 150 Z",
             fill=skin, stroke=skin_dark, stroke_width="3")
        _add(head, "circle", id="three-quarter-ear", cx="306", cy="128",
             r="8", fill=skin, stroke=skin_dark, stroke_width="3")
    text = ET.tostring(root, encoding="unicode")
    if not validate_svg_text(text).ok:
        raise SystemExit("rear3q invalid")
    return text


def _write_view(actor: str, view: str, svg: str, base_rig: dict,
                orientation: str, orientation_deg: int,
                expressions: list[str]) -> dict:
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
    model = ActorRig.model_validate(rig)
    errors = validate_rig(svg, model)
    if errors:
        raise SystemExit(f"{name}: {errors}")
    return {
        "schema_version": "vp-02-actor-view/0.1",
        "actor_id": base_rig["actor_id"],
        "view_id": name,
        "orientation": orientation,
        "orientation_deg": orientation_deg,
        "svg": f"characters/{name}.svg",
        "rig": f"characters/{name}-rig.json",
        "source_digest": sha256_text(svg),
        "joint_count": len(model.joints),
        "ground_anchor": [256, 470],
        "hand_anchors": {"left": [164, 322], "right": [348, 322]},
        "supported_expressions": expressions,
        "supported_motions": ["idle", "walk", "step_back", "turn"],
    }


def build_views() -> dict:
    views = []
    for actor, builder, palette in (
            ("patrick", build_patrick,
             dict(hair="#4A3428", hair_dark="#2A1C14", suit="#4A4F55",
                  suit_dark="#2F343A", skin="#D2A57E", skin_dark="#7A5230",
                  accent="#8A8F95")),
            ("sheila", build_sheila,
             dict(hair="#6B3A2A", hair_dark="#3A1E14", suit="#3E5A52",
                  suit_dark="#253832", skin="#D8A47C", skin_dark="#7A4F34",
                  accent="#C7A36B"))):
        svg = builder()
        _svg, rig = _base(actor)
        rig["actor_id"] = f"CHAR-VP02-{actor.upper()}"
        views.append(_write_view(actor, "front", svg, rig, "front", 0,
                                 ["neutral", "concerned", "surprised",
                                  "speaking", "tense"]))
        rear = _rear(svg, palette["hair"], palette["hair_dark"],
                     palette["suit"], palette["suit_dark"],
                     palette["accent"])
        views.append(_write_view(actor, "rear-three-quarter",
                                 _rear_three_quarter(
                                     rear, palette["skin"],
                                     palette["skin_dark"]),
                                 rig, "rear-three-quarter", 145, ["none"]))
        views.append(_write_view(actor, "rear", rear, rig, "rear", 180,
                                 ["none"]))
    contact = CHARS / "view-contact.png"
    sheet = Image.new("RGB", (3 * 340, 2 * 390 + 50), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 16)
    draw.text((14, 12), "VP-02 persistent actors — front / rear ¾ / rear",
              fill=(232, 238, 244), font=font)
    for index, view in enumerate(views):
        path = CHARS / f"{view['view_id']}-rest.png"
        posed = evaluate_pose(
            (CHARS / f"{view['view_id']}.svg").read_text(encoding="utf-8"),
            ActorRig.model_validate_json(
                (CHARS / f"{view['view_id']}-rig.json").read_text(
                    encoding="utf-8")),
            VectorPose())
        write_svg_text(path.with_suffix(".svg"), posed)
        render_svg(path.with_suffix(".svg"), path, size=(300, 300))
        image = Image.open(path).convert("RGBA")
        x = 10 + (index % 3) * 340
        y = 48 + (index // 3) * 390
        sheet.paste(image, (x, y), image)
        draw.text((x, y + 306), view["view_id"], fill=(232, 238, 244),
                  font=font)
    sheet.save(contact)
    return {"views": views, "contact_sheet": "characters/view-contact.png",
            "contact_sha256": sha(contact)}


def build_kitchen() -> dict:
    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": str(WIDTH), "height": str(HEIGHT),
        "viewBox": f"0 0 {WIDTH} {HEIGHT}", "role": "img",
        "aria-label": "Patrick's kitchen before dawn"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = "The kitchen"
    defs = ET.SubElement(root, f"{{{SVG_NS}}}defs")
    for gid, stops in {
        "wall": [("0", "#1B2935"), ("1", "#111A23")],
        "floor": [("0", "#2B3035"), ("1", "#10151A")],
        "rain": [("0", "#344B5D"), ("1", "#111A23")],
    }.items():
        grad = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {
            "id": f"{gid}-gradient", "x1": "0", "y1": "0", "x2": "0",
            "y2": "1"})
        for offset, color in stops:
            ET.SubElement(grad, f"{{{SVG_NS}}}stop", {
                "offset": offset, "stop-color": color})
    _add(root, "rect", id="background", x="0", y="0", width=WIDTH,
         height=HEIGHT, fill="#080B0F")
    _add(root, "rect", id="wall", x="0", y="0", width=WIDTH, height="1124",
         fill="url(#wall-gradient)")
    _add(root, "rect", id="floor", x="0", y="1124", width=WIDTH,
         height="316", fill="url(#floor-gradient)")
    _add(root, "path", id="floor-line", d="M0 1124 L2560 1124",
         stroke="#3A424A", stroke_width="4", fill="none")
    # Window with rain.
    _add(root, "rect", id="window-frame", x="120", y="180", width="820",
         height="650", fill="#0A1118", stroke="#3C4A55", stroke_width="10")
    _add(root, "rect", id="window-glass", x="145", y="205", width="770",
         height="600", fill="url(#rain-gradient)")
    for index, x in enumerate((370, 620)):
        _add(root, "rect", id=f"window-mullion-{index}", x=x, y="205",
             width="10", height="600", fill="#2D3A44")
    for index, (x1, y1, x2, y2) in enumerate((
            (180, 250, 210, 520), (260, 230, 280, 620), (450, 300, 430, 700),
            (700, 240, 720, 640), (840, 320, 820, 760))):
        _add(root, "path", id=f"rain-streak-{index}",
             d=f"M{x1} {y1} L{x2} {y2}", stroke="#A8C2D0",
             stroke_width="3", opacity="0.35", fill="none")
    _add(root, "path", id="window-sill", d="M100 830 L960 830",
         stroke="#4A5863", stroke_width="16", fill="none")
    # Fridge on the right.
    _add(root, "rect", id="fridge", x="2040", y="260", width="440",
         height="864", rx="10", fill="#D8D5C8", stroke="#8A887C",
         stroke_width="8")
    _add(root, "path", id="fridge-divider", d="M2040 560 L2480 560",
         stroke="#9A988C", stroke_width="4", fill="none")
    _add(root, "rect", id="fridge-handle", x="2410", y="420", width="18",
         height="150", rx="8", fill="#7D7B70")
    _add(root, "rect", id="fridge-handle-2", x="2410", y="650", width="18",
         height="150", rx="8", fill="#7D7B70")
    # Sheep magnet and envelope zone.
    _add(root, "ellipse", id="sheep-body", cx="2160", cy="420", rx="46",
         ry="28", fill="#F2EDE0", stroke="#8C8778", stroke_width="3")
    _add(root, "circle", id="sheep-head", cx="2206", cy="402", r="18",
         fill="#D8D2C0", stroke="#8C8778", stroke_width="3")
    _add(root, "circle", id="sheep-eye", cx="2212", cy="398", r="2.5",
         fill="#222222")
    _add(root, "rect", id="fridge-note", x="2090", y="470", width="160",
         height="110", fill="#E8DDBB", stroke="#A89A78", stroke_width="3")
    # Counter along the back.
    _add(root, "rect", id="counter", x="940", y="790", width="1000",
         height="40", fill="#6B5A46", stroke="#2E251C", stroke_width="4")
    _add(root, "rect", id="counter-front", x="940", y="830", width="1000",
         height="294", fill="#2A2119", stroke="#15100C", stroke_width="4")
    _add(root, "rect", id="sink", x="1120", y="760", width="260", height="34",
         rx="10", fill="#4A5863", stroke="#2A333A", stroke_width="4")
    _add(root, "rect", id="kettle", x="1460", y="700", width="94",
         height="94", rx="24", fill="#8A8F95", stroke="#4A4F55",
         stroke_width="4")
    _add(root, "path", id="kettle-spout", d="M1554 730 L1590 716",
         stroke="#8A8F95", stroke_width="12", fill="none")
    _add(root, "rect", id="mug", x="1640", y="744", width="58", height="50",
         rx="8", fill="#D8D5C8", stroke="#8A887C", stroke_width="3")
    _add(root, "path", id="mug-handle", d="M1698 756 Q1720 756 1720 774 "
         "Q1720 790 1698 790", stroke="#D8D5C8", stroke_width="8",
         fill="none")
    _add(root, "rect", id="paper-bag", x="1840", y="720", width="90",
         height="74", fill="#B38B5A", stroke="#6E4A2B", stroke_width="3")
    # Table and chairs.
    _add(root, "rect", id="table-top", x="260", y="880", width="760",
         height="44", rx="8", fill="#6B4A32", stroke="#2E1E12",
         stroke_width="6")
    for index, x in enumerate((320, 900)):
        _add(root, "rect", id=f"table-leg-{index}", x=x, y="924",
             width="30", height="200", fill="#3A281C")
    _add(root, "rect", id="chair-left", x="200", y="760", width="160",
         height="360", rx="10", fill="#4A3828", stroke="#241A12",
         stroke_width="5")
    _add(root, "rect", id="chair-right", x="900", y="760", width="160",
         height="360", rx="10", fill="#4A3828", stroke="#241A12",
         stroke_width="5")
    # Radiator and dog bed.
    _add(root, "rect", id="radiator", x="60", y="860", width="300",
         height="180", rx="8", fill="#4A5863", stroke="#2A333A",
         stroke_width="4")
    for index in range(6):
        _add(root, "path", id=f"radiator-fin-{index}",
             d=f"M80 {880 + index * 24} L340 {880 + index * 24}",
             stroke="#2A333A", stroke_width="3", fill="none")
    _add(root, "ellipse", id="dog-bed", cx="180", cy="1080", rx="170",
         ry="50", fill="#5A3A2A", stroke="#2A1A10", stroke_width="4")
    _add(root, "path", id="leads", d="M1040 760 Q1080 720 1120 760",
         stroke="#2A1A10", stroke_width="5", fill="none")
    _add(root, "path", id="coat", d="M980 760 L1040 760 L1060 1040 L960 "
         "1040 Z", fill="#3E4A4E", stroke="#1E2A2E", stroke_width="4")
    # Pendant light and warm pool.
    _add(root, "path", id="lamp-cord", d="M640 0 L640 150",
         stroke="#1A1A1A", stroke_width="4", fill="none")
    _add(root, "path", id="lamp-shade", d="M560 150 L720 150 L680 210 L600 "
         "210 Z", fill="#C7A36B", stroke="#6E4A2B", stroke_width="4")
    _add(root, "ellipse", id="lamp-glow", cx="640" , cy="210", rx="220",
         ry="80", fill="#E8DDBB", opacity="0.10")
    _add(root, "path", id="light-pool", d="M420 1124 L980 1124 L1080 1440 "
         "L260 1440 Z", fill="#E8DDBB", opacity="0.06")
    text = ET.tostring(root, encoding="unicode")
    if not validate_svg_text(text).ok:
        raise SystemExit("kitchen invalid")
    write_svg_text(ASSETS / "kitchen.svg", text)
    render_svg(ASSETS / "kitchen.svg", ASSETS / "kitchen.png",
               size=(WIDTH, HEIGHT))
    # Foreground table/chair mask.
    fg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
    <rect id="fg-table" x="240" y="880" width="800" height="560" rx="10" fill="#6B4A32" stroke="#2E1E12" stroke-width="8"/>
    <rect id="fg-chair-left" x="180" y="740" width="200" height="700" rx="12" fill="#4A3828" stroke="#241A12" stroke-width="6"/>
    <rect id="fg-chair-right" x="880" y="740" width="200" height="700" rx="12" fill="#4A3828" stroke="#241A12" stroke-width="6"/>
    </svg>"""
    write_svg_text(ASSETS / "kitchen-foreground.svg", fg)
    render_svg(ASSETS / "kitchen-foreground.svg",
               ASSETS / "kitchen-foreground.png", size=(WIDTH, HEIGHT))
    return {"svg": "assets/kitchen.svg", "png": "assets/kitchen.png",
            "foreground_svg": "assets/kitchen-foreground.svg",
            "foreground_png": "assets/kitchen-foreground.png",
            "sha256": sha(ASSETS / "kitchen.svg"),
            "png_sha256": sha(ASSETS / "kitchen.png"),
            "foreground_sha256": sha(ASSETS / "kitchen-foreground.png"),
            "resolution": [WIDTH, HEIGHT], "ground_y": GROUND}


def build_envelope(written: bool) -> dict:
    image = Image.new("RGBA", (720, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((10, 10, 710, 410), radius=12, fill="#E8DDBB",
                           outline="#A89A78", width=6)
    draw.line((10, 80, 710, 80), fill="#C8B98E", width=4)
    draw.text((40, 30), "BILL", fill="#8C7B62", font=ImageFont.truetype(
        "arial.ttf", 28))
    if written:
        draw.text((50, 120), "ONE GOOD DAY", fill="#2A2119",
                  font=ImageFont.truetype("arial.ttf", 58))
        lines = ["eat", "walk", "stay in the day",
                 "if I say your name twice come back"]
        for index, line in enumerate(lines):
            draw.text((60, 205 + index * 42), line, fill="#3A2E22",
                      font=ImageFont.truetype("arial.ttf", 30))
    path = ASSETS / f"envelope-{'written' if written else 'blank'}.png"
    image.save(path)
    return {"path": f"assets/{path.name}", "sha256": sha(path)}


def build_props() -> dict:
    blank = build_envelope(False)
    written = build_envelope(True)
    pen = Image.new("RGBA", (240, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pen)
    draw.rounded_rectangle((8, 16, 212, 32), radius=8, fill="#2F3A44",
                           outline="#11171D", width=3)
    draw.polygon([(212, 16), (240, 24), (212, 32)], fill="#C7A36B",
                 outline="#7A6448")
    draw.rectangle((24, 19, 60, 29), fill="#8A8F95")
    pen_path = ASSETS / "pen.png"
    pen.save(pen_path)
    return {"envelope_blank": blank, "envelope_written": written,
            "pen": {"path": "assets/pen.png", "sha256": sha(pen_path)}}


def synth_line(line_id: str, speaker: str, text: str, voice: str,
               rate: int) -> dict:
    raw = AUDIO / f"{line_id}.raw.wav"
    out = AUDIO / f"{line_id}.wav"
    script = AUDIO / f"{line_id}.ps1"
    safe = text.replace("'", "''")
    script.write_text(
        "Add-Type -AssemblyName System.Speech\n"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
        f"$s.SelectVoice('{voice}')\n"
        f"$s.Rate = {rate}\n"
        f"$s.SetOutputToWaveFile('{raw}')\n"
        f"$s.Speak('{safe}')\n"
        "$s.Dispose()\n", encoding="utf-8")
    process = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy",
                              "Bypass", "-File", str(script)],
                             capture_output=True, text=True)
    if process.returncode != 0 or not raw.exists():
        raise SystemExit(f"SAPI failed {line_id}: {process.stderr[-400:]}")
    with wave.open(str(raw), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        source_rate = handle.getframerate()
        frames = handle.getnframes()
        payload = handle.readframes(frames)
    values = np.frombuffer(payload, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        values = values.reshape(-1, channels).mean(axis=1)
    if source_rate != RATE:
        target = np.linspace(0, len(values) / source_rate,
                             int(len(values) * RATE / source_rate),
                             endpoint=False)
        values = np.interp(target,
                           np.linspace(0, len(values) / source_rate,
                                       len(values), endpoint=False),
                           values).astype(np.float32)
    silence = np.zeros(int(0.15 * RATE), dtype=np.float32)
    values = np.concatenate([silence, values, silence])
    peak = float(np.max(np.abs(values))) if values.size else 0.0
    if peak > 0.92:
        values *= 0.92 / peak
    with wave.open(str(out), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((np.clip(values, -1, 1) * 32767).astype(
            "<i2").tobytes())
    raw.unlink()
    return {"id": line_id, "speaker": speaker, "text": text, "voice": voice,
            "rate": rate, "duration_s": round(len(values) / RATE, 3),
            "wav": f"audio/{line_id}.wav", "sha256": sha(out)}


def build_audio(narrative: dict) -> dict:
    AUDIO.mkdir(parents=True, exist_ok=True)
    chars = {c["id"]: c for c in narrative["characters"]}
    lines = []
    for beat in narrative["scenes"][0]["beats"]:
        if beat["kind"] != "dialogue":
            continue
        speaker = beat["dialogue"]["speaker"]
        c = chars[speaker]
        lines.append(synth_line(beat["id"], speaker, beat["dialogue"]["text"],
                                c["voice"], c.get("rate", 0)))
    (AUDIO / "dialogue.json").write_text(json.dumps(
        {"lines": lines, "total_speech_s": round(sum(
            line["duration_s"] for line in lines), 3)}, indent=2) + "\n",
        encoding="utf-8")
    return {"lines": lines, "total_speech_s": round(sum(
        line["duration_s"] for line in lines), 3)}


def main() -> int:
    for directory in (CHARS, ASSETS, AUDIO):
        directory.mkdir(parents=True, exist_ok=True)
    narrative = json.loads((PROD / "narrative.json").read_text(
        encoding="utf-8"))
    views = build_views()
    kitchen = build_kitchen()
    props = build_props()
    audio = build_audio(narrative)
    record = {
        "schema_version": "vp-02-assets/0.1",
        "views": views,
        "environment": kitchen,
        "props": props,
        "audio": audio,
        "actors": {
            "patrick": {"scale": 0.92, "voice": "Microsoft David Desktop"},
            "sheila": {"scale": 0.84, "voice": "Microsoft Zira Desktop"},
        },
    }
    (ASSETS / "assets.json").write_text(json.dumps(record, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps({"views": len(views["views"]),
                      "speech_s": audio["total_speech_s"],
                      "lines": [(line["id"], line["duration_s"])
                                for line in audio["lines"]]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
