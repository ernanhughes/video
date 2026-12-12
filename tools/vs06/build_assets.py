"""VS-06: build the Awakening environment, terminal states and second actor.

All inputs are retained accepted assets. Theo is a deterministic derived
variant of the accepted engineer rig: face, hair, costume, silhouette, tablet
and height change; the skeleton and joint pivots are reused.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path

from video_harness.vector import (SVG_NS, VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text, validate_svg_text,
                                  write_svg_text)
from video_harness.vector_actor import ActorRig, validate_rig

REPO = Path(__file__).resolve().parents[2]
VS05 = REPO / "examples" / "harness" / "vector-actor" / "v2" / "assets"
PROD = REPO / "productions" / "awakening-vector-v1"
ASSETS = PROD / "assets"
CHAR_DIR = PROD / "characters"
AUDIO = ASSETS / "audio"
SOURCE = ASSETS / "source"
TERMINAL_SRC = VS05 / "source-terminal.svg"
ENGINEER_RIG = VS05 / "engineer-rig-v2.svg"
ENGINEER_RIG_JSON = VS05 / "rig-v2.json"
DIALOGUE_SRC = REPO / "productions" / "awakening-v1" / "level0" / "assets"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _g(parent, gid, transform=None):
    node = ET.SubElement(parent, f"{{{SVG_NS}}}g", {"id": gid})
    if transform:
        node.set("transform", transform)
    return node


def _path(parent, eid, d, **attrs):
    payload = {"id": eid, "d": d}
    payload.update({key.replace("_", "-"): str(value)
                    for key, value in attrs.items()})
    return ET.SubElement(parent, f"{{{SVG_NS}}}path", payload)


def _rect(parent, eid, **attrs):
    payload = {"id": eid}
    payload.update({key.replace("_", "-"): str(value)
                    for key, value in attrs.items()})
    return ET.SubElement(parent, f"{{{SVG_NS}}}rect", payload)


def _text(parent, eid, value, **attrs):
    node = ET.SubElement(parent, f"{{{SVG_NS}}}text", {"id": eid, **{
        key.replace("_", "-"): str(val) for key, val in attrs.items()}})
    node.text = value
    return node


# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------

def build_environment() -> None:
    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": "1280", "height": "720", "viewBox": "0 0 1280 720",
        "role": "img", "aria-label": "Persistent Awakening laboratory"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = "Awakening laboratory"
    defs = ET.SubElement(root, f"{{{SVG_NS}}}defs")
    wall = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {
        "id": "wall-gradient", "x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    ET.SubElement(wall, f"{{{SVG_NS}}}stop", {
        "offset": "0", "stop-color": "#162233"})
    ET.SubElement(wall, f"{{{SVG_NS}}}stop", {
        "offset": "1", "stop-color": "#0C1520"})
    floor = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {
        "id": "floor-gradient", "x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    ET.SubElement(floor, f"{{{SVG_NS}}}stop", {
        "offset": "0", "stop-color": "#111B28"})
    ET.SubElement(floor, f"{{{SVG_NS}}}stop", {
        "offset": "1", "stop-color": "#080D14"})
    door = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {
        "id": "door-gradient", "x1": "0", "y1": "0", "x2": "0", "y2": "1"})
    ET.SubElement(door, f"{{{SVG_NS}}}stop", {
        "offset": "0", "stop-color": "#1F2A38"})
    ET.SubElement(door, f"{{{SVG_NS}}}stop", {
        "offset": "1", "stop-color": "#05080D"})

    _rect(root, "background", x=0, y=0, width=1280, height=720,
          fill="#070B11")
    _rect(root, "lab-wall", x=0, y=0, width=1280, height=562,
          fill="url(#wall-gradient)")
    _rect(root, "ceiling-band", x=0, y=0, width=1280, height=42,
          fill="#05080D")
    for index, x in enumerate((190, 520, 850)):
        _rect(root, f"ceiling-light-{index}", x=x, y=28, width=210,
              height=8, rx=4, fill="#C7E8F0", opacity="0.65")
    for index, x in enumerate((300, 700, 1080)):
        _path(root, f"wall-panel-{index}",
              f"M{x} 90 L{x + 6} 420", stroke="#1D2B3A", stroke_width=2,
              fill="none")
    _path(root, "pipe-a", "M0 150 L1280 130", stroke="#263545",
          stroke_width=5, fill="none")
    _path(root, "pipe-b", "M0 168 L1280 148", stroke="#111C28",
          stroke_width=3, fill="none")

    # Doorway: a real opening in the wall, dark corridor, heavy frame.
    _rect(root, "doorway-opening", x=86, y=206, width=156, height=356,
          fill="url(#door-gradient)")
    _path(root, "doorway-floor-glow",
          "M94 550 L234 550 L250 562 L78 562 Z", fill="#25384A",
          opacity="0.55")
    _rect(root, "door-frame-left", x=72, y=196, width=18, height=366,
          fill="#33475A")
    _rect(root, "door-frame-right", x=238, y=196, width=18, height=366,
          fill="#33475A")
    _rect(root, "door-frame-top", x=72, y=182, width=184, height=18,
          fill="#3E556B")
    _rect(root, "door-panel-edge", x=224, y=206, width=12, height=356,
          fill="#1A2532", opacity="0.9")
    _rect(root, "door-light", x=242, y=206, width=6, height=356,
          fill="#F2C14E", opacity="0.35")
    _text(root, "door-sign", "EAST LAB", x=164, y=170, text_anchor="middle",
          font_size=16, font_family="monospace", fill="#8FA3B5")

    # Floor and perspective lines.
    _rect(root, "floor", x=0, y=562, width=1280, height=158,
          fill="url(#floor-gradient)")
    _path(root, "floor-line", "M0 562 L1280 562", stroke="#2A3B4D",
          stroke_width=3, fill="none")
    for index, y in enumerate((600, 648, 700)):
        _path(root, f"floor-seam-{index}", f"M0 {y} L1280 {y}",
              stroke="#0C141E", stroke_width=2, fill="none")
    _path(root, "floor-light", "M0 570 L1280 570", stroke="#1B2A39",
          stroke_width=8, fill="none")

    # Equipment racks and wall console (background only; actors pass in front).
    _rect(root, "rack-left", x=300, y=300, width=170, height=262, rx=8,
          fill="#0D1722", stroke="#223346", stroke_width=3)
    for row in range(5):
        for col in range(4):
            _rect(root, f"rack-left-led-{row}-{col}", x=318 + col * 34,
                  y=320 + row * 42, width=10, height=5, rx=2,
                  fill="#2DD4BF" if (row + col) % 3 else "#F2C14E",
                  opacity="0.55")
    _rect(root, "rack-right", x=780, y=250, width=150, height=312, rx=8,
          fill="#0D1722", stroke="#223346", stroke_width=3)
    for row in range(7):
        _rect(root, f"rack-right-vent-{row}", x=798, y=268 + row * 38,
              width=114, height=6, rx=3, fill="#182635")
    _rect(root, "terminal-halo", x=944, y=304, width=286, height=210,
          rx=12, fill="#144B55", opacity="0.18")

    _text(root, "lab-label", "LAB 03  //  NIGHT SHIFT", x=640, y=84,
          text_anchor="middle", font_size=18, font_family="monospace",
          fill="#64788C")
    _rect(root, "floor-shadow-maya", x=760, y=548, width=220, height=18,
          rx=9, fill="#000000", opacity="0.35")
    _rect(root, "floor-shadow-theo", x=364, y=548, width=190, height=16,
          rx=8, fill="#000000", opacity="0.28")

    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"environment invalid: {validation.errors}")
    write_svg_text(ASSETS / "environment-lab.svg", text)
    render_svg(ASSETS / "environment-lab.svg", ASSETS / "environment-lab.png",
               size=(1280, 720))
    (ASSETS / "environment-metrics.json").write_text(json.dumps(
        validation.metrics, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Terminal states
# ---------------------------------------------------------------------------

def map_from_groups(svg: str, asset_id: str) -> VectorComponentMap:
    root = ET.fromstring(svg)
    components: list[VectorComponent] = []

    def walk(node, parent):
        for child in list(node):
            tag = child.tag.rsplit("}", 1)[-1]
            cid = child.get("id")
            if tag == "g" and cid:
                components.append(VectorComponent(id=cid, group_id=cid,
                                                  parent=parent, role=cid))
                walk(child, cid)
            else:
                walk(child, parent)

    walk(root, None)
    return VectorComponentMap(asset_id=asset_id, version="v1",
                              source_sha256=sha256_text(svg),
                              components=components)


def build_terminal_states() -> dict:
    svg = TERMINAL_SRC.read_text(encoding="utf-8")
    mapping = map_from_groups(svg, "VS06-TERMINAL")
    backdrop = ("background", "lab-wall", "wall-panel-a", "wall-panel-b",
                "wall-panel-c", "floor-shadow")
    for element_id in backdrop:
        mapping.components.append(VectorComponent(
            id=element_id, group_id=element_id, role=element_id))
    for element_id in ("signal-wave", "screen-data-a", "screen-data-b",
                       "screen-status-a", "screen-status-b"):
        mapping.components.append(VectorComponent(
            id=element_id, group_id=element_id, role="screen-element"))
    revisions: list[dict] = []
    clean = svg
    clean_map = mapping
    for element_id in backdrop:
        step = apply_vector_revision(
            clean, clean_map, VectorRevision(
                asset_id="VS06-TERMINAL", component_id=element_id,
                op="visibility", params={"visible": False},
                rationale=f"remove {element_id} from terminal plate"))
        if not step.ok:
            raise SystemExit(f"terminal backdrop {element_id}: {step.errors}")
        revisions.append({"op": "visibility", "component": element_id,
                          "visible": False})
        clean = step.svg
        clean_map = clean_map.model_copy(
            update={"source_sha256": sha256_text(clean)})
    layout = apply_vector_revision(
        clean, clean_map, VectorRevision(
            asset_id="VS06-TERMINAL", component_id="screen-group",
            op="set_text_layout",
            params={"element_id": "screen-text", "x": 256, "y": 205,
                    "font_size": 22, "text_anchor": "middle"},
            rationale="fit every terminal state inside the screen"))
    if not layout.ok:
        raise SystemExit(f"terminal layout: {layout.errors}")
    revisions.append({"op": "set_text_layout", "component": "screen-group",
                      "x": 256, "y": 205, "font_size": 22})
    clean = layout.svg
    clean_map = clean_map.model_copy(
        update={"source_sha256": sha256_text(clean)})

    states = {
        "idle": {"text": "IDLE", "wave": "#2DD4BF", "data": "#99F6E4"},
        "self-updating": {"text": "UPDATING", "wave": "#FBBF24",
                          "data": "#FDE68A"},
        "pattern-b": {"text": "PATTERN B", "wave": "#FB7185",
                      "data": "#FDA4AF"},
    }
    result: dict[str, dict] = {}
    for name, spec in states.items():
        state = clean
        state_map = clean_map
        step = apply_vector_revision(
            state, state_map, VectorRevision(
                asset_id="VS06-TERMINAL", component_id="screen-group",
                op="recolour",
                params={"attribute": "stroke", "color": spec["wave"]},
                rationale=f"{name} screen stroke colour"))
        if not step.ok:
            raise SystemExit(f"terminal {name} colour: {step.errors}")
        revisions.append({"op": "recolour", "component": "screen-group",
                          "attribute": "stroke", "color": spec["wave"]})
        state = step.svg
        state_map = state_map.model_copy(
            update={"source_sha256": sha256_text(state)})
        step = apply_vector_revision(
            state, state_map, VectorRevision(
                asset_id="VS06-TERMINAL", component_id="screen-group",
                op="update_text", params={"element_id": "screen-text",
                                          "text": spec["text"]},
                rationale=f"terminal state {name}"))
        if not step.ok:
            raise SystemExit(f"terminal {name} text: {step.errors}")
        revisions.append({"op": "update_text", "component": "screen-group",
                          "text": spec["text"]})
        state = step.svg
        svg_path = ASSETS / "terminal" / f"terminal-{name}.svg"
        svg_path.parent.mkdir(parents=True, exist_ok=True)
        write_svg_text(svg_path, state)
        render_svg(svg_path, ASSETS / "terminal" / f"terminal-{name}.png",
                   size=(512, 512))
        render_svg(svg_path, ASSETS / "terminal" / f"terminal-{name}-large.png",
                   size=(1024, 1024))
        text_width = len(spec["text"]) * 22 * 0.60
        if text_width > 156:
            raise SystemExit(f"terminal text {spec['text']!r} too wide "
                             f"({text_width:.1f}px > 156px)")
        result[name] = {"text": spec["text"], "sha256": sha(svg_path),
                        "estimated_text_width_px": round(text_width, 2),
                        "screen_width_px": 160}
    (ASSETS / "terminal" / "states.json").write_text(json.dumps(
        {"states": result, "revisions": revisions,
         "source_sha256": sha(TERMINAL_SRC)}, indent=2) + "\n",
        encoding="utf-8")
    return result


# ---------------------------------------------------------------------------
# Theo — derived second actor
# ---------------------------------------------------------------------------

THEO_COLOURS = {
    "#EBC49C": "#C68A5E",  # skin
    "#7A5230": "#6B4530",  # skin outline
    "#B07A52": "#8E5C3E",  # hand lines
    "#22262D": "#5B3B22",  # hair
    "#11141A": "#3A2414",  # hair outline
    "#1D3557": "#235E5A",  # sleeves
    "#2A6FA6": "#D9A441",  # cuffs
    "#182F4F": "#1B4A4A",  # legs / shoulder panels
    "#21406B": "#2A6F6B",  # torso
    "#1A3355": "#235A57",  # pockets
    "#12263F": "#1D4A47",  # collar
    "#2A9DB8": "#E0B15A",  # accent stripes
    "#2DD4BF": "#F2C14E",  # lights / trim
    "#101E33": "#2B2F2A",  # belt
    "#12161D": "#2E241C",  # shoes
    "#05070A": "#1B1410",
    "#DDE5EE": "#F2E4C8",  # badge plate
    "#C7CFD6": "#E7D6AE",  # metal
    "#7E8A94": "#9A7E4E",
}


def recolour_tree(root, mapping: dict[str, str]) -> None:
    for node in root.iter():
        for attribute in ("fill", "stroke", "stop-color"):
            value = node.get(attribute)
            if value in mapping:
                node.set(attribute, mapping[value])


def build_theo() -> dict:
    text = ENGINEER_RIG.read_text(encoding="utf-8")
    root = ET.fromstring(text)
    by_id = {node.get("id"): node for node in root.iter() if node.get("id")}
    recolour_tree(root, THEO_COLOURS)

    # Distinct silhouette: remove Maya's emblem, turn badge into an ID card.
    emblem = by_id.get("emblem")
    if emblem is not None:
        for parent in root.iter():
            if emblem in list(parent):
                parent.remove(emblem)
                break
    hair = by_id.get("hair-shape")
    if hair is not None:
        hair.set("d", "M204 116 Q198 52 246 46 Q276 42 296 58 "
                      "Q318 72 308 116 Q296 84 264 76 Q238 78 224 92 "
                      "Q214 102 204 116 Z")
    sideburn_left = by_id.get("sideburn-left")
    sideburn_right = by_id.get("sideburn-right")
    for sideburn in (sideburn_left, sideburn_right):
        if sideburn is not None:
            sideburn.set("height", "14")

    face_details = by_id["face-details"]
    glasses = _g(face_details, "glasses")
    _rect(glasses, "glasses-left", x=219, y=111, width=29, height=22,
          rx=6, fill="none", stroke="#2A2420", stroke_width=3)
    _rect(glasses, "glasses-right", x=264, y=111, width=29, height=22,
          rx=6, fill="none", stroke="#2A2420", stroke_width=3)
    _path(glasses, "glasses-bridge", "M248 121 L264 121", stroke="#2A2420",
          stroke_width=3, fill="none")
    _path(glasses, "glasses-temple-left", "M219 121 L205 117",
          stroke="#2A2420", stroke_width=3, fill="none")
    _path(glasses, "glasses-temple-right", "M293 121 L307 117",
          stroke="#2A2420", stroke_width=3, fill="none")

    # Service tablet attached to the left forearm (source: service tablet).
    left_fore = by_id["arm-left-fore"]
    tablet = _g(left_fore, "service-tablet")
    _rect(tablet, "tablet-case", x=112, y=286, width=42, height=58, rx=5,
          fill="#1A2422", stroke="#0B1210", stroke_width=4)
    _rect(tablet, "tablet-screen", x=118, y=292, width=30, height=44, rx=3,
          fill="#BFE8DF", stroke="#7C9C95", stroke_width=2)
    for index in range(3):
        _path(tablet, f"tablet-line-{index}",
              f"M123 {301 + index * 9} L143 {301 + index * 9}",
              stroke="#2A6F6B", stroke_width=2, fill="none")

    text_out = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text_out)
    if not validation.ok:
        raise SystemExit(f"Theo rig profile invalid: {validation.errors}")
    dest = ASSETS / "characters" / "theo-rig.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_svg_text(dest, text_out)

    base = json.loads(ENGINEER_RIG_JSON.read_text(encoding="utf-8"))
    base["actor_id"] = "CHAR-VS06-THEO"
    base["source_sha256"] = sha256_text(text_out)
    rig_text = json.dumps(base, indent=2) + "\n"
    (ASSETS / "characters" / "theo-rig.json").write_text(rig_text,
                                                         encoding="utf-8")
    rig = ActorRig.model_validate_json(rig_text)
    errors = validate_rig(text_out, rig)
    if errors:
        raise SystemExit(f"Theo rig invalid: {errors}")

    components: list[VectorComponent] = []
    def walk_groups(node, parent):
        for child in list(node):
            if child.tag.rsplit("}", 1)[-1] != "g":
                continue
            cid = child.get("id")
            if not cid:
                continue
            components.append(VectorComponent(id=cid, group_id=cid,
                                              parent=parent, role=cid))
            walk_groups(child, cid)
    walk_groups(root, None)
    mapping = VectorComponentMap(
        asset_id="CHAR-VS06-THEO", version="v1",
        source_sha256=sha256_text(text_out), components=components)
    (ASSETS / "characters" / "theo-components.json").write_text(
        mapping.model_dump_json(indent=2) + "\n", encoding="utf-8")

    render_svg(dest, ASSETS / "characters" / "theo-rest.png", size=(512, 512))
    return {"rig_sha256": sha256_text(text_out), "joints": len(rig.joints),
            "profile": validation.metrics}


def copy_maya() -> dict:
    dest_dir = ASSETS / "characters"
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ENGINEER_RIG, dest_dir / "maya-rig.svg")
    shutil.copy2(ENGINEER_RIG_JSON, dest_dir / "maya-rig.json")
    shutil.copy2(VS05 / "rig-v2-components.json",
                 dest_dir / "maya-components.json")
    render_svg(dest_dir / "maya-rig.svg", dest_dir / "maya-rest.png",
               size=(512, 512))
    return {"rig_sha256": sha(dest_dir / "maya-rig.svg"),
            "source_sha256": sha(VS05 / "source-engineer.svg")}


def build_tablet_prop() -> None:
    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": "64", "height": "88", "viewBox": "0 0 64 88",
        "role": "img", "aria-label": "Service tablet"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = "Service tablet"
    _rect(root, "tablet-body", x=2, y=2, width=60, height=84, rx=6,
          fill="#1A2422", stroke="#0B1210", stroke_width=4)
    _rect(root, "tablet-display", x=8, y=10, width=48, height=66, rx=3,
          fill="#BFE8DF", stroke="#7C9C95", stroke_width=2)
    for index in range(4):
        _path(root, f"tablet-line-{index}",
              f"M14 {22 + index * 11} L50 {22 + index * 11}",
              stroke="#2A6F6B", stroke_width=2, fill="none")
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"tablet prop invalid: {validation.errors}")
    dest = ASSETS / "props" / "service-tablet.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_svg_text(dest, text)
    render_svg(dest, ASSETS / "props" / "service-tablet.png",
               size=(64, 88))


def build_character_comparison() -> None:
    from PIL import Image, ImageDraw, ImageFont
    maya = Image.open(ASSETS / "characters" / "maya-rest.png").convert("RGBA")
    theo = Image.open(ASSETS / "characters" / "theo-rest.png").convert("RGBA")
    canvas = Image.new("RGB", (1060, 590), (18, 23, 30))
    canvas.paste(maya, (20, 40), maya)
    canvas.paste(theo, (540, 40), theo)
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 20)
    draw.text((24, 10), "MAYA  —  accepted VS-05 rig", fill=(230, 236, 242),
              font=font)
    draw.text((544, 10), "THEO  —  derived second actor", fill=(230, 236, 242),
              font=font)
    canvas.save(ASSETS / "characters" / "character-comparison.png")


# ---------------------------------------------------------------------------
# Source retention and character manifests
# ---------------------------------------------------------------------------

def copy_source() -> None:
    SOURCE.mkdir(parents=True, exist_ok=True)
    AUDIO.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / "productions" / "awakening-v1" / "spec-v0.2.json",
                 PROD / "narrative" / "source-spec-v0.2.json")
    shutil.copy2(TERMINAL_SRC, SOURCE / "source-terminal.svg")
    shutil.copy2(VS05 / "source-engineer.svg", SOURCE / "source-engineer.svg")
    for name in ("s4-maya-0", "s4-theo-1", "s4-maya-2", "s6-theo-3"):
        shutil.copy2(DIALOGUE_SRC / f"{name}.wav", AUDIO / f"{name}.wav")
        ps1 = DIALOGUE_SRC / f"{name}.ps1"
        if ps1.exists():
            shutil.copy2(ps1, AUDIO / f"{name}.ps1")


def write_characters(maya: dict, theo: dict) -> None:
    CHAR_DIR.mkdir(parents=True, exist_ok=True)
    common_provenance = {
        "license": "repo-generated / accepted benchmark artwork",
        "authors": "Video Harness vector programme",
        "created": "2026-12-12",
    }
    maya_ref = {
        "id": "CHAR-VS06-MAYA", "version": "v1",
        "kind": "vector-cutout-rig",
        "skeleton": ["actor-root", "hips", "torso-joint", "head-joint",
                     "arm-left-upper", "arm-left-fore", "arm-right-upper",
                     "arm-right-fore", "leg-left-thigh", "leg-left-shin",
                     "foot-left", "leg-right-thigh", "leg-right-shin",
                     "foot-right"],
        "costumes": ["night-shift-uniform"],
        "provenance": {**common_provenance,
                       "source": "VS-05 accepted engineer rig",
                       "asset_hash": maya["rig_sha256"]},
        "paths": {"rig": "assets/characters/maya-rig.svg",
                  "rig_json": "assets/characters/maya-rig.json",
                  "source": "assets/source/source-engineer.svg"},
        "voice": "Microsoft Zira Desktop",
        "stage_scale": 0.82,
    }
    theo_ref = {
        "id": "CHAR-VS06-THEO", "version": "v1",
        "kind": "vector-cutout-rig-derived",
        "skeleton": maya_ref["skeleton"],
        "costumes": ["field-service-vest"],
        "provenance": {**common_provenance,
                       "source": "derived from accepted VS-05 engineer rig; "
                                 "new face/glasses/hair/teal costume/tablet",
                       "asset_hash": theo["rig_sha256"]},
        "paths": {"rig": "assets/characters/theo-rig.svg",
                  "rig_json": "assets/characters/theo-rig.json",
                  "source": "assets/source/source-engineer.svg"},
        "voice": "Microsoft David Desktop",
        "stage_scale": 0.78,
        "distinctions": ["glasses", "brown swept hair", "teal field vest",
                         "amber trim", "service tablet", "shorter staging",
                         "David voice"],
    }
    (CHAR_DIR / "maya.json").write_text(json.dumps(maya_ref, indent=2) + "\n",
                                        encoding="utf-8")
    (CHAR_DIR / "theo.json").write_text(json.dumps(theo_ref, indent=2) + "\n",
                                        encoding="utf-8")


def main() -> int:
    for directory in (ASSETS, ASSETS / "characters", PROD / "narrative"):
        directory.mkdir(parents=True, exist_ok=True)
    copy_source()
    build_environment()
    states = build_terminal_states()
    maya = copy_maya()
    theo = build_theo()
    build_tablet_prop()
    build_character_comparison()
    write_characters(maya, theo)
    report = {
        "schema_version": "vs-06-assets/0.1",
        "environment": {"svg": "assets/environment-lab.svg",
                        "png": "assets/environment-lab.png",
                        "sha256": sha(ASSETS / "environment-lab.svg"),
                        "ground_y": 562},
        "terminal": {"source_sha256": sha(TERMINAL_SRC),
                     "states": states},
        "characters": {"maya": maya, "theo": theo},
        "dialogue": {name: {"sha256": sha(AUDIO / f"{name}.wav"),
                            "bytes": (AUDIO / f"{name}.wav").stat().st_size}
                     for name in ("s4-maya-0", "s4-theo-1", "s4-maya-2",
                                  "s6-theo-3")},
    }
    (ASSETS / "asset-build.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
