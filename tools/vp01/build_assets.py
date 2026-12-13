"""VP-01 assets: new persistent actors, corridor environment and dialogue.

The actors reuse the accepted VS-05/VS-06 cutout rig contract and joints but
replace artwork, silhouette, palette, hair, costume and accessories.  The
environment is new vector artwork at 2560x1440, independent of the Awakening
laboratory.  Dialogue is synthesised with the existing offline Windows SAPI
path; no model inference is used.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (SVG_NS, render_svg, sha256_text,
                                  validate_svg_text, write_svg_text)
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose, validate_rig

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
CHARS = PROD / "characters"
ASSETS = PROD / "assets"
AUDIO = PROD / "audio"
BASE = REPO / "productions" / "awakening-vector-v1" / "assets" / "characters"
FPS = 30
WIDTH = 2560
HEIGHT = 1440
GROUND = 1124.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _find(root: ET.Element, element_id: str) -> ET.Element | None:
    for node in root.iter():
        if node.get("id") == element_id:
            return node
    return None


def _set(root: ET.Element, element_id: str, **attrs: str) -> None:
    node = _find(root, element_id)
    if node is None:
        raise SystemExit(f"missing SVG element {element_id}")
    for key, value in attrs.items():
        node.set(key.replace("_", "-"), value)


def _add(parent: ET.Element, tag: str, **attrs: str) -> ET.Element:
    return ET.SubElement(parent, f"{{{SVG_NS}}}{tag}",
                         {key.replace("_", "-"): str(value)
                          for key, value in attrs.items()})


def _replace_hair(root: ET.Element, d: str, fill: str, stroke: str) -> None:
    node = _find(root, "hair-shape")
    if node is None:
        raise SystemExit("hair-shape missing")
    node.set("d", d)
    node.set("fill", fill)
    node.set("stroke", stroke)


def _append(parent: ET.Element, tag: str, **attrs: str) -> ET.Element:
    return ET.SubElement(parent, f"{{{SVG_NS}}}{tag}",
                         {key.replace("_", "-"): str(value)
                          for key, value in attrs.items()})


def build_julia() -> dict:
    svg_text = (BASE / "maya-rig.svg").read_text(encoding="utf-8")
    root = ET.fromstring(svg_text)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = "Julia Chen — corridor production"
    root.set("aria-label", "Julia Chen, articulated vector actor")
    # Palette: warm skin, black bob, plum blazer, brass scarf.
    for element_id in ("face", "ear-left", "ear-right", "hand-left",
                       "hand-right", "neck-shape"):
        _set(root, element_id, fill="#D8A47C", stroke="#7A4F34")
    _replace_hair(
        root,
        "M200 118 Q200 50 256 46 Q312 50 312 118 L306 154 Q300 168 290 168 "
        "L286 124 Q280 98 256 98 Q232 98 226 124 L222 168 Q212 168 206 154 Z",
        "#17171D", "#0A0A0D")
    _set(root, "sideburn-left", fill="#17171D", height="34")
    _set(root, "sideburn-right", fill="#17171D", height="34")
    for element_id in ("thigh-left", "thigh-right", "shin-left", "shin-right"):
        _set(root, element_id, fill="#2C2730", stroke="#151219")
    for element_id in ("thigh-stripe-left", "thigh-stripe-right",
                       "shin-stripe-left", "shin-stripe-right"):
        _set(root, element_id, stroke="#B06A78")
    for element_id in ("upper-left", "upper-right", "fore-left", "fore-right"):
        _set(root, element_id, fill="#3D2D38", stroke="#171219")
    _set(root, "torso-uniform", fill="#4C2E3B", stroke="#21141B")
    _set(root, "shoulder-panel-left", fill="#34202A")
    _set(root, "shoulder-panel-right", fill="#34202A")
    _set(root, "collar-shape", fill="#2B1922")
    _set(root, "collar-trim", stroke="#C7A36B")
    _set(root, "zipper", stroke="#D8C6A8")
    _set(root, "zipper-pull", fill="#D8C6A8", stroke="#7A6448")
    _set(root, "pocket-left", fill="#412733")
    _set(root, "pocket-right", fill="#412733")
    _set(root, "belt-band", fill="#1D171C")
    _set(root, "belt-buckle", fill="#C7A36B", stroke="#7A6448")
    _set(root, "shoe-left", fill="#17141A")
    _set(root, "shoe-right", fill="#17141A")
    _set(root, "badge-plate", fill="#E9DFC9")
    _set(root, "badge-dot", fill="#B06A78")
    _set(root, "emblem-disc", fill="#D8C6A8")
    _set(root, "emblem-diamond", fill="#8C3D4E")
    _set(root, "emblem-center", fill="#F3EBDD")
    torso = _find(root, "torso")
    if torso is not None:
        scarf = _add(torso, "path", id="scarf", fill="#B98A4E",
                     stroke="#6E4A2B", stroke_width="3",
                     d="M226 178 L256 210 L286 178 L296 190 L256 236 L216 190 Z")
        scarf.set("stroke-linejoin", "round")
    fore = _find(root, "arm-left-fore")
    if fore is not None:
        book = _add(fore, "g", id="notebook")
        _add(book, "rect", id="notebook-cover", x="112", y="282", width="54",
             height="68", rx="4", fill="#7A5A3A", stroke="#3A2818",
             stroke_width="4")
        _add(book, "rect", id="notebook-page", x="118", y="286", width="44",
             height="60", rx="2", fill="#E7DDC7", stroke="#9C8B70",
             stroke_width="2")
        for row in range(4):
            _add(book, "path", id=f"notebook-line-{row}",
                 d=f"M124 {298 + row * 10} L156 {298 + row * 10}",
                 stroke="#8C7B62", stroke_width="2", fill="none")
    head = _find(root, "head")
    if head is not None:
        for side, cx in (("left", 200), ("right", 312)):
            _add(head, "circle", id=f"earring-{side}", cx=str(cx), cy="132",
                 r="5", fill="#C7A36B", stroke="#7A6448", stroke_width="2")
    new_svg = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(new_svg)
    if not validation.ok:
        raise SystemExit(f"Julia SVG invalid: {validation.errors}")
    (CHARS / "julia-rig.svg").write_text(new_svg, encoding="utf-8")
    rig = json.loads((BASE / "maya-rig.json").read_text(encoding="utf-8"))
    rig["actor_id"] = "CHAR-VP01-JULIA"
    rig["source_sha256"] = sha256_text(new_svg)
    (CHARS / "julia-rig.json").write_text(json.dumps(rig, indent=2) + "\n",
                                          encoding="utf-8")
    return {"id": "julia", "name": "Julia Chen", "scale": 0.80,
            "rig": "characters/julia-rig.json", "svg": "characters/julia-rig.svg",
            "sha256": sha(CHARS / "julia-rig.svg"),
            "distinction": "shorter; black bob; plum blazer; brass scarf; notebook"}


def build_volker() -> dict:
    svg_text = (BASE / "theo-rig.svg").read_text(encoding="utf-8")
    root = ET.fromstring(svg_text)
    title = root.find(f"{{{SVG_NS}}}title")
    if title is not None:
        title.text = "Victor Volker — corridor production"
    root.set("aria-label", "Victor Volker, articulated vector actor")
    for element_id in ("face", "ear-left", "ear-right", "hand-left",
                       "hand-right", "neck-shape"):
        _set(root, element_id, fill="#D6B08D", stroke="#7B5A3C")
    _replace_hair(
        root,
        "M202 118 Q200 52 252 44 Q304 38 314 88 Q320 106 308 118 Q296 82 264 "
        "76 Q236 78 222 94 Q212 104 202 118 Z",
        "#C4C9CF", "#7A818A")
    _set(root, "sideburn-left", fill="#C4C9CF", height="16")
    _set(root, "sideburn-right", fill="#C4C9CF", height="16")
    for element_id in ("thigh-left", "thigh-right", "shin-left", "shin-right"):
        _set(root, element_id, fill="#242830", stroke="#111419")
    for element_id in ("thigh-stripe-left", "thigh-stripe-right",
                       "shin-stripe-left", "shin-stripe-right"):
        _set(root, element_id, stroke="#7D858F")
    for element_id in ("upper-left", "upper-right", "fore-left", "fore-right"):
        _set(root, element_id, fill="#303640", stroke="#111419")
    _set(root, "torso-uniform", fill="#2B3038", stroke="#111419")
    _set(root, "shoulder-panel-left", fill="#1B1F25")
    _set(root, "shoulder-panel-right", fill="#1B1F25")
    _set(root, "collar-shape", fill="#1B1F25")
    _set(root, "collar-trim", stroke="#8C949E")
    _set(root, "zipper", stroke="#8C949E")
    _set(root, "zipper-pull", fill="#8C949E", stroke="#5A616A")
    _set(root, "pocket-left", fill="#242A32")
    _set(root, "pocket-right", fill="#242A32")
    _set(root, "belt-band", fill="#15181D")
    _set(root, "belt-buckle", fill="#8C949E", stroke="#5A616A")
    _set(root, "shoe-left", fill="#111419")
    _set(root, "shoe-right", fill="#111419")
    _set(root, "badge-plate", fill="#DDE2E8")
    _set(root, "badge-dot", fill="#8C2F39")
    # Remove the Awakening service tablet and Theo's glasses from the accepted
    # rig; Volker's silhouette and face must not read as the old actor.
    for element_id in ("service-tablet", "glasses"):
        node = _find(root, element_id)
        if node is not None:
            parent = None
            for candidate in root.iter():
                if node in list(candidate):
                    parent = candidate
                    break
            if parent is not None:
                parent.remove(node)
    torso = _find(root, "torso")
    if torso is not None:
        _add(torso, "path", id="shirt-front", fill="#DDE2E8",
             d="M232 178 L256 210 L280 178 Z")
        _add(torso, "path", id="tie", fill="#5A1F26",
             stroke="#2B0E12", stroke_width="2",
             d="M256 190 L265 208 L258 250 L249 208 Z")
        _add(torso, "path", id="lapel-left", fill="none", stroke="#16191E",
             stroke_width="4", d="M232 178 L256 210 L244 292")
        _add(torso, "path", id="lapel-right", fill="none", stroke="#16191E",
             stroke_width="4", d="M280 178 L256 210 L268 292")
        _add(torso, "path", id="pocket-square", fill="#8C2F39",
             d="M270 244 L292 244 L286 258 L274 258 Z")
        _add(torso, "circle", id="lapel-pin", cx="302", cy="212", r="6",
             fill="#C7A36B", stroke="#7A6448", stroke_width="2")
    details = _find(root, "face-details")
    if details is not None:
        _add(details, "path", id="age-line-left", fill="none",
             stroke="#A77C5A", stroke_width="2",
             d="M216 142 Q222 146 228 142")
        _add(details, "path", id="age-line-right", fill="none",
             stroke="#A77C5A", stroke_width="2",
             d="M284 142 Q290 146 296 142")
        _add(details, "path", id="forehead-line", fill="none",
             stroke="#B58A66", stroke_width="2", d="M230 82 L282 80")
    new_svg = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(new_svg)
    if not validation.ok:
        raise SystemExit(f"Volker SVG invalid: {validation.errors}")
    (CHARS / "volker-rig.svg").write_text(new_svg, encoding="utf-8")
    rig = json.loads((BASE / "theo-rig.json").read_text(encoding="utf-8"))
    rig["actor_id"] = "CHAR-VP01-VOLKER"
    rig["source_sha256"] = sha256_text(new_svg)
    (CHARS / "volker-rig.json").write_text(json.dumps(rig, indent=2) + "\n",
                                           encoding="utf-8")
    return {"id": "volker", "name": "Victor Volker", "scale": 0.90,
            "rig": "characters/volker-rig.json",
            "svg": "characters/volker-rig.svg",
            "sha256": sha(CHARS / "volker-rig.svg"),
            "distinction": "taller; silver swept hair; charcoal suit; tie; lapel pin"}


# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------

def build_environment() -> dict:
    root = ET.Element(f"{{{SVG_NS}}}svg", {
        "width": str(WIDTH), "height": str(HEIGHT),
        "viewBox": f"0 0 {WIDTH} {HEIGHT}", "role": "img",
        "aria-label": "University corridor outside a lecture hall"})
    ET.SubElement(root, f"{{{SVG_NS}}}title").text = "Corridor outside Lecture Hall 3"
    defs = ET.SubElement(root, f"{{{SVG_NS}}}defs")
    for gid, stops in {
        "wall": [("0", "#202A36"), ("1", "#101720")],
        "floor": [("0", "#2A3038"), ("1", "#11151B")],
        "sky": [("0", "#BFD3D0"), ("0.55", "#DCE3D2"), ("1", "#8FA77C")],
        "glass": [("0", "#DDE9E7"), ("1", "#9DB9B4")],
    }.items():
        grad = ET.SubElement(defs, f"{{{SVG_NS}}}linearGradient", {
            "id": f"{gid}-gradient", "x1": "0", "y1": "0",
            "x2": "0", "y2": "1"})
        for offset, color in stops:
            ET.SubElement(grad, f"{{{SVG_NS}}}stop", {
                "offset": offset, "stop-color": color})
    # Background shell.
    _add(root, "rect", id="background", x="0", y="0", width=WIDTH,
         height=HEIGHT, fill="#080B0F")
    _add(root, "rect", id="corridor-wall", x="0", y="0", width=WIDTH,
         height="1124", fill="url(#wall-gradient)")
    _add(root, "rect", id="ceiling", x="0", y="0", width=WIDTH, height="96",
         fill="#0A0E13")
    for index, x in enumerate((260, 760, 1260, 1760, 2260)):
        _add(root, "rect", id=f"ceiling-light-{index}", x=x, y="72",
             width="190", height="10", rx="5", fill="#E8E1C9",
             opacity="0.75")
        _add(root, "rect", id=f"ceiling-glow-{index}", x=x - 20, y="82",
             width="230", height="28", rx="14", fill="#E8E1C9",
             opacity="0.08")
    # Floor.
    _add(root, "rect", id="floor", x="0", y="1124", width=WIDTH,
         height="316", fill="url(#floor-gradient)")
    for index, y in enumerate((1180, 1248, 1320, 1392)):
        _add(root, "path", id=f"floor-seam-{index}", d=f"M0 {y} L{WIDTH} {y}",
             stroke="#1A1F26", stroke_width="3", fill="none")
    for index, x in enumerate((320, 760, 1200, 1640, 2080, 2520)):
        _add(root, "path", id=f"floor-perspective-{index}",
             d=f"M{x} 1124 L{x + (x - 1280) * 0.45:.1f} 1440",
             stroke="#3A4149", stroke_width="2", fill="none",
             opacity="0.55")
    _add(root, "path", id="floor-highlight", d="M0 1124 L2560 1124",
         stroke="#59636E", stroke_width="5", fill="none", opacity="0.6")
    # Late-afternoon window light falling across the corridor floor.
    _add(root, "path", id="window-light-a",
         d="M1452 1018 L2368 1018 L2180 1440 L1080 1440 Z",
         fill="#F2E8C9", opacity="0.07")
    _add(root, "path", id="window-light-b",
         d="M1660 1018 L2050 1018 L1920 1440 L1450 1440 Z",
         fill="#F2E8C9", opacity="0.05")
    _add(root, "path", id="window-light-edge",
         d="M1452 1018 L1080 1440", stroke="#F2E8C9", stroke_width="4",
         fill="none", opacity="0.10")
    # Soft wall/bench shadows anchor the set.
    _add(root, "ellipse", id="bench-shadow", cx="315", cy="1118", rx="250",
         ry="22", fill="#05070A", opacity="0.45")
    _add(root, "path", id="wall-shadow", d="M0 1040 L1420 1040 L1420 1124 "
         "L0 1124 Z", fill="#05070A", opacity="0.18")
    # Left wall doors and signs.
    for index, (x, label) in enumerate(((120, "LECTURE HALL 3"),
                                        (650, "SEMINAR 2"))):
        _add(root, "rect", id=f"door-{index}", x=x, y="300", width="300",
             height="700", rx="4", fill="#151C24", stroke="#39434E",
             stroke_width="8")
        _add(root, "rect", id=f"door-inset-{index}", x=x + 24, y="324",
             width="252", height="652", fill="#0B1015",
             stroke="#2A333D", stroke_width="4")
        _add(root, "rect", id=f"door-handle-{index}", x=x + 238, y="650",
             width="18", height="54", rx="8", fill="#B8A77E",
             stroke="#6E6045", stroke_width="3")
        _add(root, "text", id=f"door-label-{index}", x=x + 150, y="270",
             text_anchor="middle", font_size="22", font_family="monospace",
             fill="#B7C2CC")
        _find(root, f"door-label-{index}").text = label
    # Window overlooking eucalyptus and lawn.
    _add(root, "rect", id="window-recess", x="1420", y="150", width="980",
         height="900", rx="6", fill="#0A0E12", stroke="#4A5560",
         stroke_width="12")
    _add(root, "rect", id="window-sky", x="1452", y="182", width="916",
         height="836", fill="url(#sky-gradient)")
    _add(root, "path", id="lawn", d="M1452 760 Q1740 700 1900 760 T2368 740 "
         "L2368 1018 L1452 1018 Z", fill="#6F8A58")
    _add(root, "path", id="lawn-shadow", d="M1452 850 Q1740 800 1950 860 T2368 "
         "830 L2368 1018 L1452 1018 Z", fill="#4F673F", opacity="0.55")
    for index, (x, h) in enumerate(((1580, 470), (1730, 560), (1900, 500),
                                    (2080, 590), (2250, 470))):
        _add(root, "path", id=f"eucalyptus-trunk-{index}",
             d=f"M{x} 1018 Q{x - 18} {1018 - h * 0.55} {x + 6} {1018 - h}",
             stroke="#8B8370", stroke_width="18", fill="none",
             stroke_linecap="round")
        for branch in range(4):
            bx = x + (branch - 1.5) * 46
            by = 1018 - h * (0.55 + branch * 0.1)
            _add(root, "ellipse", id=f"eucalyptus-leaf-{index}-{branch}",
                 cx=str(bx), cy=str(by), rx="70", ry="38",
                 fill="#7C9665" if branch % 2 else "#8DA477",
                 opacity="0.85")
    _add(root, "path", id="window-haze", d="M1452 182 L2368 182 L2368 480 "
         "L1452 640 Z", fill="#F2F0DD", opacity="0.18")
    for index, x in enumerate((1700, 1950, 2200)):
        _add(root, "rect", id=f"window-mullion-{index}", x=x, y="182",
             width="14", height="836", fill="#2C343D")
    _add(root, "rect", id="window-transom", x="1452", y="560", width="916",
         height="14", fill="#2C343D")
    for index, (x1, y1, x2, y2) in enumerate(((1500, 240, 1740, 470),
                                              (1980, 240, 2180, 420),
                                              (2220, 620, 2360, 760))):
        _add(root, "path", id=f"glass-reflection-{index}",
             d=f"M{x1} {y1} L{x2} {y2}", stroke="#FFFFFF",
             stroke_width="10", opacity="0.10", fill="none")
    # Bench and wall detail.
    _add(root, "rect", id="bench-seat", x="100", y="980", width="430",
         height="34", rx="8", fill="#6B5A46", stroke="#2E251C",
         stroke_width="5")
    _add(root, "rect", id="bench-back", x="100", y="850", width="430",
         height="140", rx="8", fill="#5A4A39", stroke="#2E251C",
         stroke_width="5")
    for index, x in enumerate((140, 470)):
        _add(root, "rect", id=f"bench-leg-{index}", x=x, y="1014",
             width="20", height="110", fill="#2B2118")
    for index, y in enumerate((210, 520, 830)):
        _add(root, "path", id=f"wall-joint-{index}", d=f"M0 {y} L1420 {y}",
             stroke="#2A3540", stroke_width="3", fill="none")
    _add(root, "rect", id="wall-panel", x="1020", y="260", width="330",
         height="560", rx="8", fill="#161E27", stroke="#34404C",
         stroke_width="4")
    _add(root, "text", id="corridor-label", x="1185", y="310",
         text_anchor="middle", font_size="20", font_family="monospace",
         fill="#8D9BA8")
    _find(root, "corridor-label").text = "HUMANITIES / EAST WING"
    # Foreground pillar (left edge) for occlusion depth.
    _add(root, "rect", id="foreground-pillar", x="0", y="0", width="76",
         height="1440", fill="#0B0F14")
    _add(root, "rect", id="foreground-pillar-edge", x="76", y="0", width="8",
         height="1440", fill="#39434E", opacity="0.7")
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"environment invalid: {validation.errors}")
    write_svg_text(ASSETS / "corridor.svg", text)
    render_svg(ASSETS / "corridor.svg", ASSETS / "corridor.png",
               size=(WIDTH, HEIGHT))
    (ASSETS / "corridor-metrics.json").write_text(
        json.dumps(validation.metrics, indent=2) + "\n", encoding="utf-8")
    return {"svg": "assets/corridor.svg", "png": "assets/corridor.png",
            "sha256": sha(ASSETS / "corridor.svg"),
            "png_sha256": sha(ASSETS / "corridor.png"),
            "resolution": [WIDTH, HEIGHT], "ground_y": GROUND}


# ---------------------------------------------------------------------------
# Dialogue
# ---------------------------------------------------------------------------

def synth_line(line_id: str, speaker: str, text: str, voice: str,
               rate: int) -> dict:
    raw = AUDIO / f"{line_id}.raw.wav"
    out = AUDIO / f"{line_id}.wav"
    script = AUDIO / f"{line_id}.ps1"
    safe_text = text.replace("'", "''")
    script.write_text(
        "Add-Type -AssemblyName System.Speech\n"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
        f"$s.SelectVoice('{voice}')\n"
        f"$s.Rate = {rate}\n"
        f"$s.SetOutputToWaveFile('{raw}')\n"
        f"$s.Speak('{safe_text}')\n"
        "$s.Dispose()\n", encoding="utf-8")
    process = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy",
                              "Bypass", "-File", str(script)],
                             capture_output=True, text=True)
    if process.returncode != 0 or not raw.exists():
        raise SystemExit(f"SAPI failed for {line_id}: {process.stderr[-500:]}")
    # Normalise to 44.1 kHz mono 16-bit with 0.15 s lead/tail silence.
    import numpy as np
    import wave
    with wave.open(str(raw), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        source_rate = handle.getframerate()
        frames = handle.getnframes()
        payload = handle.readframes(frames)
    if width != 2:
        raise SystemExit(f"{raw} is not 16-bit PCM")
    values = np.frombuffer(payload, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        values = values.reshape(-1, channels).mean(axis=1)
    if source_rate != 44100:
        target = np.linspace(0, len(values) / source_rate,
                             int(len(values) * 44100 / source_rate),
                             endpoint=False)
        values = np.interp(target,
                           np.linspace(0, len(values) / source_rate,
                                       len(values), endpoint=False),
                           values).astype(np.float32)
    silence = np.zeros(int(0.15 * 44100), dtype=np.float32)
    values = np.concatenate([silence, values, silence])
    peak = float(np.max(np.abs(values))) if values.size else 0.0
    if peak > 0.92:
        values = values * (0.92 / peak)
    with wave.open(str(out), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(44100)
        handle.writeframes((np.clip(values, -1, 1) * 32767).astype("<i2").tobytes())
    raw.unlink()
    duration = len(values) / 44100
    return {"id": line_id, "speaker": speaker, "text": text,
            "voice": voice, "rate": rate, "duration_s": round(duration, 3),
            "wav": f"audio/{line_id}.wav", "sha256": sha(out)}


def build_audio(narrative: dict) -> dict:
    AUDIO.mkdir(parents=True, exist_ok=True)
    by_id = {character["id"]: character for character in narrative["characters"]}
    lines = []
    for beat in narrative["scenes"][0]["beats"]:
        if beat["kind"] != "dialogue":
            continue
        speaker = beat["dialogue"]["speaker"]
        character = by_id[speaker]
        lines.append(synth_line(beat["id"], speaker, beat["dialogue"]["text"],
                                character["voice"], character.get("rate", 0)))
    (AUDIO / "dialogue.json").write_text(json.dumps(
        {"schema_version": "vp-01-dialogue/0.1", "lines": lines,
         "total_speech_s": round(sum(line["duration_s"] for line in lines), 3)},
        indent=2) + "\n", encoding="utf-8")
    return {"lines": lines,
            "total_speech_s": round(sum(line["duration_s"] for line in lines), 3)}


def build_actor_sheet(actors: list[dict]) -> dict:
    sheet = Image.new("RGB", (1200, 700), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 18)
    small = ImageFont.truetype("arial.ttf", 14)
    draw.text((20, 16), "VP-01 persistent actors — rest pose and expression probes",
              fill=(232, 238, 244), font=font)
    for index, actor in enumerate(actors):
        rig = ActorRig.model_validate_json(
            (PROD / actor["rig"]).read_text(encoding="utf-8"))
        svg = (PROD / actor["svg"]).read_text(encoding="utf-8")
        for pose_index, (label, pose) in enumerate((
                ("neutral", VectorPose()),
                ("speaking", VectorPose(expression="speaking", mouth_open=0.55,
                                        gaze=[2.0, 0.0])),
                ("concerned", VectorPose(expression="concerned",
                                         gaze=[-2.0, 0.5])))):
            posed = evaluate_pose(svg, rig, pose)
            path = CHARS / f"{actor['id']}-{pose_index}.svg"
            write_svg_text(path, posed)
            png = CHARS / f"{actor['id']}-{pose_index}.png"
            render_svg(path, png, size=(320, 320))
            image = Image.open(png).convert("RGBA")
            x = 20 + index * 590 + pose_index * 190
            sheet.paste(image, (x, 80), image)
            draw.text((x, 410), label, fill=(190, 202, 214), font=small)
        draw.text((20 + index * 590, 440), actor["name"],
                  fill=(232, 238, 244), font=font)
        draw.text((20 + index * 590, 470), actor["distinction"],
                  fill=(160, 174, 188), font=small)
    sheet.save(PROD / "reports" / "actor-sheet.png")
    return {"path": "reports/actor-sheet.png", "sha256": sha(
        PROD / "reports" / "actor-sheet.png")}


def main() -> int:
    for directory in (CHARS, ASSETS, AUDIO, PROD / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    narrative = json.loads((PROD / "narrative.json").read_text(encoding="utf-8"))
    julia = build_julia()
    volker = build_volker()
    for actor in (julia, volker):
        rig = ActorRig.model_validate_json(
            (PROD / actor["rig"]).read_text(encoding="utf-8"))
        svg = (PROD / actor["svg"]).read_text(encoding="utf-8")
        errors = validate_rig(svg, rig)
        if errors:
            raise SystemExit(f"{actor['id']} rig invalid: {errors}")
    environment = build_environment()
    audio = build_audio(narrative)
    sheet = build_actor_sheet([julia, volker])
    record = {
        "schema_version": "vp-01-assets/0.1",
        "actors": [julia, volker],
        "environment": environment,
        "audio": audio,
        "actor_sheet": sheet,
        "rig_contract": "vs04-rig/0.1 (accepted 2D cutout rig)",
        "note": "artwork and palette are new; joint pivots and rig contract "
                "are reused; no mesh, UV, skinning or normal map",
    }
    (PROD / "assets" / "assets.json").write_text(json.dumps(record, indent=2) +
                                                "\n", encoding="utf-8")
    print(json.dumps({"actors": [julia["id"], volker["id"]],
                      "environment": environment["png"],
                      "speech_s": audio["total_speech_s"],
                      "lines": [(line["id"], line["duration_s"])
                                for line in audio["lines"]]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
