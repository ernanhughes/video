"""VS-03 deterministic production demo from graphical operations.

No language model is executed. This proves the operation -> safe SVG ->
component map -> raster preview -> VideoProject -> MP4 path, including
independent component rotation and two object-state transitions.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (VectorRevision, apply_vector_revision,
                                  render_svg, write_svg_text)
from video_harness.vector_ops import GraphicalOperation, compile_operations
from video_runtime.models import (Animation, Canvas, Layer, LayerKind, Scene,
                                  VideoProject)
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "examples" / "harness" / "vector-operations"
ASSETS = OUT / "assets"
PREVIEWS = OUT / "previews"
REVISIONS = OUT / "revisions"
VS01 = REPO / "examples" / "harness" / "vector-synthesis"


def ops(items: list[dict]) -> list[GraphicalOperation]:
    return [GraphicalOperation.model_validate(item) for item in items]


CHARACTER_OPS = [
    {"op": "create_group", "params": {"id": "character", "role": "root"}},
    {"op": "create_group", "params": {"id": "legs", "parent": "character", "role": "legs"}},
    {"op": "create_group", "params": {"id": "torso", "parent": "character", "role": "torso"}},
    {"op": "create_group", "params": {"id": "costume", "parent": "character", "role": "costume"}},
    {"op": "create_group", "params": {"id": "arm-left", "parent": "character", "role": "arm"}},
    {"op": "create_group", "params": {"id": "arm-right", "parent": "character", "role": "arm"}},
    {"op": "create_group", "params": {"id": "head", "parent": "character", "role": "head"}},
    {"op": "create_group", "params": {"id": "hair", "parent": "character", "role": "hair"}},
    {"op": "create_group", "params": {"id": "emblem", "parent": "character", "role": "emblem"}},
    {"op": "add_rect", "params": {"id": "leg-l", "group": "legs", "x": 128, "y": 330,
                                  "width": 28, "height": 110, "fill": "#2F3B4A"}},
    {"op": "add_rect", "params": {"id": "leg-r", "group": "legs", "x": 168, "y": 330,
                                  "width": 28, "height": 110, "fill": "#2F3B4A"}},
    {"op": "add_rect", "params": {"id": "torso-shape", "group": "torso", "x": 120,
                                  "y": 150, "width": 84, "height": 190,
                                  "fill": "#5878A0", "stroke": "#2C405A"}},
    {"op": "add_path", "params": {"id": "coat", "group": "costume",
                                  "d": "M110 158 L214 158 L222 350 L102 350 Z",
                                  "fill": "#2F4C6A", "stroke": "#1B2E42"}},
    {"op": "add_rect", "params": {"id": "arm-l", "group": "arm-left", "x": 96,
                                  "y": 170, "width": 26, "height": 140,
                                  "fill": "#5878A0"}},
    {"op": "add_rect", "params": {"id": "arm-r", "group": "arm-right", "x": 202,
                                  "y": 170, "width": 26, "height": 140,
                                  "fill": "#5878A0"}},
    {"op": "add_ellipse", "params": {"id": "face", "group": "head", "cx": 162,
                                     "cy": 108, "rx": 48, "ry": 58,
                                     "fill": "#E8D2BE", "stroke": "#2C405A"}},
    {"op": "add_path", "params": {"id": "hair-shape", "group": "hair",
                                  "d": "M114 108 Q116 42 162 40 Q208 42 210 108 Q190 70 162 68 Q134 70 114 108 Z",
                                  "fill": "#3A2E28"}},
    {"op": "add_circle", "params": {"id": "emblem-disc", "group": "emblem",
                                    "cx": 162, "cy": 240, "r": 14,
                                    "fill": "#D8C84A", "stroke": "#6B5B2A"}},
    {"op": "add_text", "params": {"id": "label", "group": "character",
                                  "x": 162, "y": 470, "text": "AVERY",
                                  "font_size": 18, "fill": "#E8E8E8"}},
    {"op": "set_anchor", "params": {"component": "emblem", "name": "center",
                                    "x": 162, "y": 240}},
]

DOOR_OPS = [
    {"op": "create_group", "params": {"id": "door-root", "role": "root"}},
    {"op": "create_group", "params": {"id": "frame", "parent": "door-root", "role": "frame"}},
    {"op": "create_group", "params": {"id": "door", "parent": "door-root", "role": "door"}},
    {"op": "create_group", "params": {"id": "handle", "parent": "door", "role": "handle"}},
    {"op": "add_rect", "params": {"id": "frame-shape", "group": "frame", "x": 60,
                                  "y": 50, "width": 240, "height": 300,
                                  "fill": "#3A2E22", "stroke": "#221A12"}},
    {"op": "add_rect", "params": {"id": "door-panel", "group": "door", "x": 75,
                                  "y": 65, "width": 210, "height": 270,
                                  "fill": "#6B4A32", "stroke": "#3E2A1C"}},
    {"op": "add_circle", "params": {"id": "handle-knob", "group": "handle",
                                    "cx": 260, "cy": 200, "r": 9,
                                    "fill": "#D8C84A"}},
    {"op": "add_text", "params": {"id": "door-label", "group": "frame",
                                  "x": 180, "y": 380, "text": "ARCHIVE",
                                  "font_size": 18, "fill": "#D8D0C0"}},
    {"op": "set_anchor", "params": {"component": "door", "name": "hinge",
                                    "x": 75, "y": 335}},
]

TERMINAL_OPS = [
    {"op": "create_group", "params": {"id": "terminal", "role": "root"}},
    {"op": "create_group", "params": {"id": "screen", "parent": "terminal", "role": "screen"}},
    {"op": "create_group", "params": {"id": "terminal-text", "parent": "terminal", "role": "text"}},
    {"op": "add_rect", "params": {"id": "case", "group": "terminal", "x": 20,
                                  "y": 20, "width": 360, "height": 240,
                                  "fill": "#101820", "stroke": "#516A80"}},
    {"op": "add_rect", "params": {"id": "screen-bg", "group": "screen", "x": 40,
                                  "y": 40, "width": 320, "height": 160,
                                  "fill": "#163A4A"}},
    {"op": "add_text", "params": {"id": "screen-label", "group": "terminal-text",
                                  "x": 200, "y": 130, "text": "SIGNAL: LOCKED",
                                  "font_size": 24, "fill": "#6FD3C7"}},
    {"op": "set_anchor", "params": {"component": "screen", "name": "center",
                                    "x": 200, "y": 120}},
]

LAMP_OPS = [
    {"op": "create_group", "params": {"id": "lamp", "role": "root"}},
    {"op": "create_group", "params": {"id": "lamp-base", "parent": "lamp", "role": "base"}},
    {"op": "create_group", "params": {"id": "lens", "parent": "lamp", "role": "lens"}},
    {"op": "add_rect", "params": {"id": "base-shape", "group": "lamp-base", "x": 45,
                                  "y": 160, "width": 110, "height": 24,
                                  "fill": "#3A3F46"}},
    {"op": "add_circle", "params": {"id": "glass", "group": "lens", "cx": 100,
                                    "cy": 100, "r": 55, "fill": "#D8C84A",
                                    "stroke": "#6B5B2A"}},
    {"op": "add_circle", "params": {"id": "core", "group": "lens", "cx": 100,
                                    "cy": 100, "r": 26, "fill": "#F4E6A0"}},
    {"op": "set_anchor", "params": {"component": "lens", "name": "center",
                                    "x": 100, "y": 100}},
]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _save_asset(asset_id: str, operation_list: list[dict], name: str,
                width: int, height: int) -> tuple[Path, Path, dict]:
    compiled = compile_operations(ops(operation_list), asset_id=asset_id,
                                  width=width, height=height, title=name)
    if not compiled.ok or compiled.component_map is None:
        raise SystemExit(f"{asset_id} compile failed: {compiled.diagnostics}")
    svg_path = write_svg_text(ASSETS / f"{name}.svg", compiled.svg)
    map_path = write_svg_text(ASSETS / f"{name}.components.json",
                              compiled.component_map_json)
    return svg_path, map_path, compiled


def _font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def main() -> int:
    for directory in (ASSETS, PREVIEWS, REVISIONS):
        directory.mkdir(parents=True, exist_ok=True)
    started = time.time()

    char_svg, char_map_path, char = _save_asset(
        "CHAR-AVERY-OPS", CHARACTER_OPS, "character-avery-ops", 320, 480)
    door_svg, door_map_path, door = _save_asset(
        "PROP-DOOR-OPS", DOOR_OPS, "door", 360, 400)
    terminal_svg, terminal_map_path, terminal = _save_asset(
        "PROP-TERMINAL-OPS", TERMINAL_OPS, "terminal", 400, 280)
    lamp_svg, lamp_map_path, lamp = _save_asset(
        "PROP-LAMP-OPS", LAMP_OPS, "lamp", 200, 200)

    # Independent arm rotation (reuse the same character, new pose).
    char_rev = apply_vector_revision(
        char.svg, char.component_map, VectorRevision(
            asset_id="CHAR-AVERY-OPS", component_id="arm-left", op="transform",
            params={"transform": "rotate(-28 109 170)"},
            rationale="VS-03 independent arm rotation"))
    if not char_rev.ok:
        raise SystemExit(f"arm revision failed: {char_rev.errors}")
    char_pose_path = write_svg_text(REVISIONS / "character-arm-raised.svg",
                                    char_rev.svg)
    # Door open state.
    door_map = door.component_map
    door_rev = apply_vector_revision(
        door.svg, door_map, VectorRevision(
            asset_id="PROP-DOOR-OPS", component_id="door", op="transform",
            params={"transform": "rotate(-68 75 335)"},
            rationale="VS-03 door open state"))
    if not door_rev.ok:
        raise SystemExit(f"door revision failed: {door_rev.errors}")
    door_open_path = write_svg_text(REVISIONS / "door-open.svg", door_rev.svg)
    # Terminal label change.
    terminal_rev = apply_vector_revision(
        terminal.svg, terminal.component_map, VectorRevision(
            asset_id="PROP-TERMINAL-OPS", component_id="terminal-text",
            op="update_text",
            params={"element_id": "screen-label", "text": "SIGNAL: RECEIVED"},
            rationale="VS-03 terminal state label"))
    if not terminal_rev.ok:
        raise SystemExit(f"terminal revision failed: {terminal_rev.errors}")
    terminal_open_path = write_svg_text(
        REVISIONS / "terminal-received.svg", terminal_rev.svg)
    # Lamp off state.
    lamp_rev = apply_vector_revision(
        lamp.svg, lamp.component_map, VectorRevision(
            asset_id="PROP-LAMP-OPS", component_id="lens", op="recolour",
            params={"attribute": "fill", "color": "#6B6B6B"},
            rationale="VS-03 lamp off state"))
    if not lamp_rev.ok:
        raise SystemExit(f"lamp revision failed: {lamp_rev.errors}")
    lamp_off_path = write_svg_text(REVISIONS / "lamp-off.svg", lamp_rev.svg)

    # Raster previews for the existing VideoProject renderer.
    for source, name, size in (
            (char_svg, "character-avery-ops.png", (320, 480)),
            (char_pose_path, "character-arm-raised.png", (320, 480)),
            (door_svg, "door-closed.png", (260, 300)),
            (door_open_path, "door-open.png", (260, 300)),
            (terminal_svg, "terminal-locked.png", (300, 210)),
            (terminal_open_path, "terminal-received.png", (300, 210)),
            (lamp_svg, "lamp-on.png", (120, 120)),
            (lamp_off_path, "lamp-off.png", (120, 120))):
        render_svg(source, ASSETS / name, size=size)
    environment = VS01 / "assets" / "environment-lab.png"
    shutil.copy2(environment, ASSETS / "environment-lab.png")

    project = VideoProject(
        title="VS-03 Graphical Operations Demo",
        canvas=Canvas(width=1280, height=720, fps=30),
        scenes=[
            Scene(id="vs03-locked", duration=3.0, layers=[
                Layer(id="s1-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.png", fit="cover",
                      properties={"x": 0, "y": 0, "width": 1280, "height": 720}),
                Layer(id="s1-char", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/character-avery-ops.png", fit="contain",
                      properties={"x": 160, "y": 110, "width": 300, "height": 450},
                      animations=[Animation(property="x", from_value=160,
                                            to_value=480, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="s1-door", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/door-closed.png", fit="contain",
                      properties={"x": 820, "y": 250, "width": 260, "height": 300}),
                Layer(id="s1-terminal", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/terminal-locked.png", fit="contain",
                      properties={"x": 40, "y": 40, "width": 300, "height": 210}),
                Layer(id="s1-lamp", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/lamp-on.png", fit="contain",
                      properties={"x": 1120, "y": 470, "width": 110, "height": 110}),
                Layer(id="s1-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Operation-built asset set — door closed, signal locked, lamp on",
                      properties={"x": 640, "y": 670, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs03-received", duration=3.0, layers=[
                Layer(id="s2-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.png", fit="cover",
                      properties={"x": 0, "y": 0, "width": 1280, "height": 720}),
                Layer(id="s2-char", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/character-arm-raised.png", fit="contain",
                      properties={"x": 480, "y": 110, "width": 300, "height": 450},
                      animations=[Animation(property="x", from_value=480,
                                            to_value=780, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="s2-door", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/door-open.png", fit="contain",
                      properties={"x": 820, "y": 250, "width": 260, "height": 300}),
                Layer(id="s2-terminal", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/terminal-received.png", fit="contain",
                      properties={"x": 40, "y": 40, "width": 300, "height": 210}),
                Layer(id="s2-lamp", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/lamp-off.png", fit="contain",
                      properties={"x": 1120, "y": 470, "width": 110, "height": 110}),
                Layer(id="s2-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Same character reused — arm rotated, door open, signal received, lamp off",
                      properties={"x": 640, "y": 670, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
        ])
    project_path = OUT / "project.json"
    write_svg_text(project_path, project.model_dump_json(indent=2) + "\n")

    render_started = time.time()
    film = OUT / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=OUT)
    render_wall = round(time.time() - render_started, 2)
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-show_entries", "stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True).stdout)

    # Contact sheet.
    items = [(ASSETS / "character-avery-ops.png", "operation character"),
             (ASSETS / "character-arm-raised.png", "arm rotation revision"),
             (ASSETS / "door-open.png", "door open state"),
             (ASSETS / "lamp-off.png", "lamp off state")]
    cell = 300
    sheet = Image.new("RGB", (2 * cell + 24, 2 * (cell + 30) + 24),
                      (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    for index, (path, label) in enumerate(items):
        image = Image.open(path).convert("RGBA")
        image.thumbnail((cell - 20, cell - 20))
        bg = Image.new("RGBA", (cell - 20, cell - 20), (30, 37, 46, 255))
        bg.paste(image, ((cell - 20 - image.width) // 2,
                         (cell - 20 - image.height) // 2), image)
        x = 12 + (index % 2) * cell
        y = 12 + (index // 2) * (cell + 30)
        sheet.paste(bg.convert("RGB"), (x, y))
        draw.text((x + 4, y + cell - 12), label, fill=(225, 230, 238),
                  font=_font(16))
    sheet.save(OUT / "contact-sheet.png")

    manifest = {
        "schema_version": "vs-03-demo/0.1",
        "model_execution": "NOT_EVALUATED (no authorised text model executed)",
        "assets": {
            "character": {"svg": str(char_svg.relative_to(OUT).as_posix()),
                          "sha256": _sha(char_svg),
                          "operations": len(CHARACTER_OPS)},
            "door": {"svg": str(door_svg.relative_to(OUT).as_posix()),
                     "sha256": _sha(door_svg), "operations": len(DOOR_OPS)},
            "terminal": {"svg": str(terminal_svg.relative_to(OUT).as_posix()),
                         "sha256": _sha(terminal_svg),
                         "operations": len(TERMINAL_OPS)},
            "lamp": {"svg": str(lamp_svg.relative_to(OUT).as_posix()),
                     "sha256": _sha(lamp_svg), "operations": len(LAMP_OPS)},
        },
        "revisions": {
            "arm": {"path": str(char_pose_path.relative_to(OUT).as_posix()),
                    "sha256": _sha(char_pose_path)},
            "door-open": {"path": str(door_open_path.relative_to(OUT).as_posix()),
                          "sha256": _sha(door_open_path)},
            "terminal-received": {
                "path": str(terminal_open_path.relative_to(OUT).as_posix()),
                "sha256": _sha(terminal_open_path)},
            "lamp-off": {"path": str(lamp_off_path.relative_to(OUT).as_posix()),
                         "sha256": _sha(lamp_off_path)},
        },
        "project": {"path": "project.json", "sha256": _sha(project_path)},
        "film": {"path": "film.mp4", "sha256": _sha(film),
                 "size_bytes": film.stat().st_size, "probe": probe,
                 "render_wall_s": render_wall},
        "build_wall_s": round(time.time() - started, 2),
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"VS-03 demo built: {film} ({film.stat().st_size} bytes, "
          f"{render_wall}s render)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
