"""VS-03R production: generated engineer + terminal, animated and reused."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text, write_svg_text)
from video_harness.vector_arena import measure_editability
from video_runtime.models import (Animation, Canvas, Layer, LayerKind, Scene,
                                  VideoProject)
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
GEN = REPO / "build" / "vs03r" / "generated" / "constrained"
OUT = REPO / "examples" / "harness" / "vector-generated"
ASSETS = OUT / "assets"
REVISIONS = OUT / "revisions"
ENV = REPO / "examples" / "harness" / "vector-synthesis" / "assets" / "environment-lab.png"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def map_from_groups(svg: str, asset_id: str) -> VectorComponentMap:
    root = ET.fromstring(svg)
    components: list[VectorComponent] = []

    def walk(node, parent: str | None) -> None:
        for child in list(node):
            tag = child.tag.rsplit("}", 1)[-1]
            cid = child.get("id")
            if tag == "g" and cid:
                components.append(VectorComponent(
                    id=cid, group_id=cid, parent=parent, role=cid))
                walk(child, cid)
            else:
                walk(child, parent)

    walk(root, None)
    return VectorComponentMap(
        asset_id=asset_id, version="v1", source_sha256=sha256_text(svg),
        components=components)


def transparentize(path: Path) -> None:
    """Remove the connected near-white SVG background from a rendered PNG."""
    from collections import deque
    image = Image.open(path).convert("RGBA")
    pixels = image.load()
    width, height = image.size
    queue = deque()
    seen = set()
    for x in range(width):
        for y in (0, height - 1):
            queue.append((x, y))
    for y in range(height):
        for x in (0, width - 1):
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        r, g, b, a = pixels[x, y]
        if a == 0 or min(r, g, b) < 242:
            continue
        pixels[x, y] = (r, g, b, 0)
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                queue.append((nx, ny))
    image.save(path)


def main() -> int:
    for directory in (ASSETS, REVISIONS):
        directory.mkdir(parents=True, exist_ok=True)
    started = time.time()
    engineer_svg = (GEN / "engineer.svg").read_text(encoding="utf-8")
    terminal_svg = (GEN / "terminal.svg").read_text(encoding="utf-8")
    engineer_map = map_from_groups(engineer_svg, "VS03R-CONSTRAINED-ENGINEER")
    terminal_map = map_from_groups(terminal_svg, "VS03R-CONSTRAINED-TERMINAL")
    write_svg_text(ASSETS / "engineer.svg", engineer_svg)
    write_svg_text(ASSETS / "terminal.svg", terminal_svg)
    write_svg_text(ASSETS / "engineer.components.json",
                   engineer_map.model_dump_json(indent=2) + "\n")
    write_svg_text(ASSETS / "terminal.components.json",
                   terminal_map.model_dump_json(indent=2) + "\n")
    render_svg(ASSETS / "engineer.svg", ASSETS / "engineer.png", size=(512, 512))
    render_svg(ASSETS / "terminal.svg", ASSETS / "terminal.png", size=(512, 512))

    arm = apply_vector_revision(
        engineer_svg, engineer_map, VectorRevision(
            asset_id=engineer_map.asset_id, component_id="badge",
            op="transform", params={"transform": "rotate(15 222 223)"},
            rationale="VS-03R independent badge rotation on generated engineer"))
    if not arm.ok:
        raise SystemExit(f"arm revision failed: {arm.errors}")
    write_svg_text(REVISIONS / "engineer-badge-tilt.svg", arm.svg)
    render_svg(REVISIONS / "engineer-badge-tilt.svg",
               ASSETS / "engineer-badge-tilt.png", size=(512, 512))
    terminal_clean = apply_vector_revision(
        terminal_svg, terminal_map, VectorRevision(
            asset_id=terminal_map.asset_id, component_id="lab",
            op="visibility", params={"visible": False},
            rationale="remove generated lab backdrop from production asset"))
    if not terminal_clean.ok:
        raise SystemExit(f"terminal backdrop failed: {terminal_clean.errors}")
    write_svg_text(ASSETS / "terminal.svg", terminal_clean.svg)
    render_svg(ASSETS / "terminal.svg", ASSETS / "terminal.png", size=(512, 512))
    clean_map = terminal_map.model_copy(update={
        "source_sha256": sha256_text(terminal_clean.svg)})
    terminal_ready = apply_vector_revision(
        terminal_clean.svg, clean_map, VectorRevision(
            asset_id=clean_map.asset_id, component_id="screen-group",
            op="update_text",
            params={"element_id": "screen-text", "text": "OK"},
            rationale="VS-03R terminal state change"))
    if not terminal_ready.ok:
        raise SystemExit(f"terminal revision failed: {terminal_ready.errors}")
    write_svg_text(REVISIONS / "terminal-ready.svg", terminal_ready.svg)
    render_svg(REVISIONS / "terminal-ready.svg",
               ASSETS / "terminal-ready.png", size=(512, 512))
    shutil.copy2(ENV, ASSETS / "environment-lab.png")
    for name in ("engineer.png", "engineer-badge-tilt.png",
                 "terminal.png", "terminal-ready.png"):
        transparentize(ASSETS / name)

    locality = measure_editability(
        engineer_svg, engineer_map, [VectorRevision(
            asset_id=engineer_map.asset_id, component_id="badge",
            op="transform", params={"transform": "rotate(15 222 223)"})])

    project = VideoProject(
        title="VS-03R Generated Vector Production",
        canvas=Canvas(width=1280, height=720, fps=30),
        scenes=[
            Scene(id="vs03r-a", duration=3.0, layers=[
                Layer(id="a-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.png", fit="cover",
                      properties={"x": 0, "y": 0, "width": 1280, "height": 720}),
                Layer(id="a-engineer", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/engineer.png", fit="contain",
                      properties={"x": 140, "y": 100, "width": 360, "height": 540},
                      animations=[Animation(property="x", from_value=140,
                                            to_value=480, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="a-terminal", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/terminal.png", fit="contain",
                      properties={"x": 820, "y": 330, "width": 300, "height": 300}),
                Layer(id="a-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Model-constrained engineer approaches the terminal",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs03r-b", duration=3.0, layers=[
                Layer(id="b-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.png", fit="cover",
                      properties={"x": 0, "y": 0, "width": 1280, "height": 720}),
                Layer(id="b-engineer", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/engineer-badge-tilt.png", fit="contain",
                      properties={"x": 480, "y": 100, "width": 360, "height": 540},
                      animations=[Animation(property="x", from_value=480,
                                            to_value=700, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="b-terminal", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/terminal-ready.png", fit="contain",
                      properties={"x": 820, "y": 330, "width": 300, "height": 300}),
                Layer(id="b-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Same character reused — badge rotated, terminal OK",
                      properties={"x": 640, "y": 665, "align": "center",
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

    # Contact sheet of source assets.
    items = [(ASSETS / "engineer.png", "engineer (constrained)"),
             (ASSETS / "engineer-badge-tilt.png", "badge tilt revision"),
             (ASSETS / "terminal.png", "terminal (constrained)"),
             (ASSETS / "terminal-ready.png", "terminal OK revision")]
    sheet = Image.new("RGB", (2 * 320 + 24, 2 * 350 + 24), (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for index, (path, label) in enumerate(items):
        image = Image.open(path).convert("RGBA")
        image.thumbnail((300, 300))
        bg = Image.new("RGBA", (300, 300), (255, 255, 255, 255))
        bg.paste(image, ((300 - image.width) // 2,
                         (300 - image.height) // 2), image)
        x = 12 + (index % 2) * 320
        y = 12 + (index // 2) * 350
        sheet.paste(bg.convert("RGB"), (x, y))
        draw.text((x + 4, y + 310), label, fill=(225, 230, 238), font=font)
    sheet.save(OUT / "contact-sheet.png")

    manifest = {
        "schema_version": "vs-03r-production/0.1",
        "model": "opencode/muse-ember-1.1-free",
        "source": "constrained SVG outputs from the nine-cell benchmark",
        "assets": {
            "engineer": {"svg": "assets/engineer.svg", "sha256": sha(ASSETS / "engineer.svg")},
            "engineer-head": {"svg": "revisions/engineer-badge-tilt.svg", "sha256": sha(REVISIONS / "engineer-arm-raised.svg")},
            "terminal": {"svg": "assets/terminal.svg", "sha256": sha(ASSETS / "terminal.svg")},
            "terminal-ready": {"svg": "revisions/terminal-ready.svg", "sha256": sha(REVISIONS / "terminal-ready.svg")},
        },
        "locality": locality,
        "project": {"path": "project.json", "sha256": sha(project_path)},
        "film": {"path": "film.mp4", "sha256": sha(film),
                 "size_bytes": film.stat().st_size, "probe": probe,
                 "render_wall_s": render_wall},
        "build_wall_s": round(time.time() - started, 2),
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                       encoding="utf-8")
    print(f"built {film} {film.stat().st_size} bytes; render {render_wall}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
