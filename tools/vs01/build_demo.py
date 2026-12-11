"""VS-01 production demo: persistent vector assets, revisions, animation.

Writes source SVG assets, explicit component maps, bounded revisions,
raster previews, a canonical VideoProject with programmed motion, a real
MP4 through the existing FFmpeg renderer, and a machine-readable manifest.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text, validate_svg_text,
                                  write_svg_text)
from video_runtime.library import AssetEntry, AssetKind
from video_runtime.models import (Animation, Canvas, Layer, LayerKind, Scene,
                                  VideoProject)
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "examples" / "harness" / "vector-synthesis"
ASSETS = OUT / "assets"
REVISIONS = OUT / "revisions"
PREVIEWS = OUT / "previews"
BUILD = REPO / "build" / "vs01"

CHARACTER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="768" viewBox="0 0 512 768">
  <title>Avery — persistent vector character</title>
  <desc>Original programmatic vector artwork, VS-01 demo.</desc>
  <g id="character">
    <g id="leg-left"><path id="leg-l" d="M205 470 L195 700 L240 700 L250 470 Z" fill="#2F3B4A" stroke="#1E2731" stroke-width="6"/></g>
    <g id="leg-right"><path id="leg-r" d="M262 470 L272 700 L317 700 L307 470 Z" fill="#2F3B4A" stroke="#1E2731" stroke-width="6"/></g>
    <g id="torso"><path id="torso-shape" d="M190 250 L322 250 L338 470 L174 470 Z" fill="#5878A0" stroke="#2C405A" stroke-width="6"/></g>
    <g id="costume"><path id="coat" d="M176 260 L336 260 L348 490 L164 490 Z" fill="#2F4C6A" stroke="#1B2E42" stroke-width="6"/><path id="lapel" d="M230 262 L256 330 L282 262" fill="none" stroke="#A8BED6" stroke-width="6"/></g>
    <g id="arm-left"><path id="arm-l" d="M188 278 L132 400 L154 414 L214 300 Z" fill="#5878A0" stroke="#2C405A" stroke-width="6"/><circle id="hand-l" cx="142" cy="414" r="18" fill="#E8D2BE" stroke="#2C405A" stroke-width="5"/></g>
    <g id="arm-right"><path id="arm-r" d="M324 278 L380 400 L358 414 L298 300 Z" fill="#5878A0" stroke="#2C405A" stroke-width="6"/><circle id="hand-r" cx="370" cy="414" r="18" fill="#E8D2BE" stroke="#2C405A" stroke-width="5"/></g>
    <g id="head"><ellipse id="face" cx="256" cy="176" rx="78" ry="92" fill="#E8D2BE" stroke="#2C405A" stroke-width="6"/><circle id="eye-l" cx="228" cy="170" r="7" fill="#1E2731"/><circle id="eye-r" cx="284" cy="170" r="7" fill="#1E2731"/><path id="mouth" d="M238 210 Q256 220 274 210" fill="none" stroke="#8A5A50" stroke-width="4"/></g>
    <g id="hair"><path id="hair-shape" d="M176 168 Q178 78 256 70 Q334 78 336 168 Q310 118 256 116 Q202 118 176 168 Z" fill="#3A2E28" stroke="#241C18" stroke-width="5"/></g>
    <g id="emblem"><circle id="emblem-disc" cx="256" cy="330" r="26" fill="#D8C84A" stroke="#6B5B2A" stroke-width="5"/><path id="emblem-glyph" d="M256 310 L264 330 L256 350 L248 330 Z" fill="#6B5B2A"/></g>
    <text id="name-label" x="256" y="750" text-anchor="middle" font-family="Arial" font-size="24" fill="#E8E8E8">AVERY</text>
  </g>
</svg>
"""

ENVIRONMENT_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <title>Laboratory bench environment</title>
  <g id="wall"><rect x="0" y="0" width="1280" height="470" fill="#26313D"/><rect x="0" y="0" width="1280" height="470" fill="none" stroke="#3A4857" stroke-width="4"/></g>
  <g id="floor"><rect x="0" y="470" width="1280" height="250" fill="#182028"/><path d="M0 560 L1280 560" stroke="#2A3540" stroke-width="3"/></g>
  <g id="desk"><rect x="760" y="470" width="430" height="26" fill="#4A3B2C" stroke="#2C231A" stroke-width="4"/><rect x="790" y="496" width="18" height="150" fill="#3A2E22"/><rect x="1140" y="496" width="18" height="150" fill="#3A2E22"/></g>
  <g id="terminal"><rect x="830" y="330" width="250" height="140" rx="8" fill="#101820" stroke="#516A80" stroke-width="4"/><rect x="850" y="350" width="210" height="90" fill="#163A4A"/><path d="M866 370 L960 370 M866 388 L1010 388 M866 406 L940 406" stroke="#6FD3C7" stroke-width="4"/></g>
  <g id="lamp"><circle cx="1120" cy="250" r="34" fill="#D8C84A" opacity="0.85"/><path d="M1120 284 L1120 470" stroke="#7A6A32" stroke-width="6"/></g>
</svg>
"""

PROP_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
  <title>Signal lamp prop</title>
  <g id="prop">
    <g id="base"><rect x="62" y="186" width="132" height="30" rx="8" fill="#3A3F46" stroke="#1E2228" stroke-width="5"/></g>
    <g id="lens"><circle cx="128" cy="128" r="56" fill="#D8C84A" stroke="#6B5B2A" stroke-width="6"/><circle cx="128" cy="128" r="30" fill="#F4E6A0"/></g>
    <g id="handle"><path d="M92 82 Q128 34 164 82" fill="none" stroke="#3A3F46" stroke-width="12" stroke-linecap="round"/></g>
  </g>
</svg>
"""


def _component(cid, group, role, parent, bbox, anchors):
    return VectorComponent(id=cid, group_id=group, role=role, parent=parent,
                           bbox=bbox, anchors=anchors)


def character_map(svg_text: str) -> VectorComponentMap:
    return VectorComponentMap(
        asset_id="CHAR-AVERY", version="v1", source_sha256=sha256_text(svg_text),
        components=[
            _component("character", "character", "character-root", None,
                       [0, 0, 512, 768],
                       {"ground": [256, 750], "chest": [256, 330]}),
            _component("head", "head", "head", "character",
                       [170, 80, 172, 200], {"face": [256, 176]}),
            _component("hair", "hair", "hair", "character",
                       [170, 60, 172, 120], {"crown": [256, 80]}),
            _component("torso", "torso", "torso", "character",
                       [170, 245, 172, 230], {"center": [256, 360]}),
            _component("costume", "costume", "coat", "character",
                       [160, 255, 192, 240], {"chest": [256, 300]}),
            _component("arm-left", "arm-left", "arm", "character",
                       [120, 270, 110, 160], {"hand": [142, 414]}),
            _component("arm-right", "arm-right", "arm", "character",
                       [290, 270, 110, 160], {"hand": [370, 414]}),
            _component("leg-left", "leg-left", "leg", "character",
                       [190, 465, 65, 240], {"foot": [220, 700]}),
            _component("leg-right", "leg-right", "leg", "character",
                       [258, 465, 65, 240], {"foot": [292, 700]}),
            _component("emblem", "emblem", "emblem", "character",
                       [228, 302, 56, 56], {"center": [256, 330]}),
            _component("label", "name-label", "text", "character",
                       [180, 730, 152, 30], {"center": [256, 742]}),
        ])


def prop_map(svg_text: str) -> VectorComponentMap:
    return VectorComponentMap(
        asset_id="PROP-SIGNAL-LAMP", version="v1",
        source_sha256=sha256_text(svg_text),
        components=[
            _component("prop", "prop", "prop-root", None, [40, 30, 176, 200],
                       {"center": [128, 128]}),
            _component("base", "base", "base", "prop", [55, 180, 146, 44],
                       {"center": [128, 200]}),
            _component("lens", "lens", "lens", "prop", [66, 66, 124, 124],
                       {"center": [128, 128]}),
            _component("handle", "handle", "handle", "prop", [80, 30, 96, 60],
                       {"center": [128, 60]}),
        ])


def _digest(path: Path) -> str:
    if path.suffix.lower() in (".svg", ".json", ".txt"):
        return sha256_text(path.read_text(encoding="utf-8"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _entry(asset_id, kind, path, tags) -> dict:
    entry = AssetEntry(id=asset_id, version="v1", kind=kind,
                       path=str(path.relative_to(OUT).as_posix()),
                       sha256=_digest(path), tags=tags,
                       provenance={"source": "VS-01 programmatic SVG",
                                   "profile": "vs-01/0.1"})
    return entry.model_dump()


def _font(size: int):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def contact_sheet(items: list[tuple[Path, str]], out: Path) -> None:
    cell, label_h = 360, 34
    cols = 2
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell + 24, rows * (cell + label_h) + 24),
                      (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    for index, (path, label) in enumerate(items):
        image = Image.open(path).convert("RGBA")
        image.thumbnail((cell - 20, cell - 20), Image.LANCZOS)
        x = 12 + (index % cols) * cell
        y = 12 + (index // cols) * (cell + label_h)
        bg = Image.new("RGBA", (cell - 20, cell - 20), (30, 37, 46, 255))
        bg.paste(image, ((cell - 20 - image.width) // 2,
                         (cell - 20 - image.height) // 2), image)
        sheet.paste(bg.convert("RGB"), (x, y))
        draw.text((x + 4, y + cell - 14), label, fill=(225, 230, 238),
                  font=_font(18))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


def main() -> int:
    for directory in (ASSETS, REVISIONS, PREVIEWS, BUILD):
        directory.mkdir(parents=True, exist_ok=True)
    started = time.time()

    character_path = write_svg_text(ASSETS / "character-avery.svg", CHARACTER_SVG)
    environment_path = write_svg_text(ASSETS / "environment-lab.svg", ENVIRONMENT_SVG)
    prop_path = write_svg_text(ASSETS / "prop-signal-lamp.svg", PROP_SVG)
    char_map = character_map(CHARACTER_SVG)
    prop_cmap = prop_map(PROP_SVG)
    write_svg_text(ASSETS / "character-avery.components.json",
                   char_map.model_dump_json(indent=2) + "\n")
    write_svg_text(ASSETS / "prop-signal-lamp.components.json",
                   prop_cmap.model_dump_json(indent=2) + "\n")

    revisions: list[dict] = []
    # 1) Costume recolour on the original.
    recolour = apply_vector_revision(CHARACTER_SVG, char_map, VectorRevision(
        asset_id="CHAR-AVERY", component_id="costume", op="recolour",
        params={"attribute": "fill", "color": "#8A4A5A"},
        rationale="VS-01 bounded costume revision"))
    if not recolour.ok:
        raise SystemExit(f"recolour failed: {recolour.errors}")
    rev1_path = write_svg_text(REVISIONS / "character-avery.costume.svg",
                               recolour.svg)
    revisions.append({
        "revision": "costume-recolour", "path": str(rev1_path.relative_to(OUT)),
        "component": "costume", "diff": recolour.diff,
        "original_sha256": recolour.original_sha256,
        "revised_sha256": recolour.revised_sha256,
    })
    # 2) Emblem hidden on the recoloured revision (new map digest).
    map2 = char_map.model_copy(update={"source_sha256": sha256_text(recolour.svg)})
    hidden = apply_vector_revision(recolour.svg, map2, VectorRevision(
        asset_id="CHAR-AVERY", component_id="emblem", op="visibility",
        params={"visible": False}, rationale="remove emblem for variant"))
    if not hidden.ok:
        raise SystemExit(f"visibility failed: {hidden.errors}")
    rev2_path = write_svg_text(REVISIONS / "character-avery.revised.svg",
                               hidden.svg)
    revisions.append({
        "revision": "emblem-hidden", "path": str(rev2_path.relative_to(OUT)),
        "component": "emblem", "diff": hidden.diff,
        "original_sha256": hidden.original_sha256,
        "revised_sha256": hidden.revised_sha256,
    })
    # 3) Pose revision: rotate the left arm on the original (reusable motion).
    pose = apply_vector_revision(CHARACTER_SVG, char_map, VectorRevision(
        asset_id="CHAR-AVERY", component_id="arm-left", op="transform",
        params={"transform": "rotate(-22 188 278)"},
        rationale="VS-01 bounded pose variant"))
    if not pose.ok:
        raise SystemExit(f"pose failed: {pose.errors}")
    pose_path = write_svg_text(REVISIONS / "character-avery.pose.svg", pose.svg)

    previews = {
        "character": render_svg(character_path, PREVIEWS / "character.png",
                                size=(512, 768)),
        "revision": render_svg(rev2_path, PREVIEWS / "character-revised.png",
                               size=(512, 768)),
        "pose": render_svg(pose_path, PREVIEWS / "character-pose.png",
                           size=(512, 768)),
        "environment": render_svg(environment_path, PREVIEWS / "environment.png"),
        "prop": render_svg(prop_path, PREVIEWS / "prop.png", size=256),
    }
    contact_sheet([
        (previews["character"], "persistent vector character"),
        (previews["revision"], "costume recolour + emblem hidden"),
        (previews["pose"], "bounded arm pose revision"),
        (previews["prop"], "reusable vector prop"),
    ], OUT / "contact-sheet.png")

    project = VideoProject(
        title="VS-01 Vector Synthesis Demo",
        canvas=Canvas(width=1280, height=720, fps=30),
        scenes=[
            Scene(id="vs01-original", duration=3.0, layers=[
                Layer(id="s1-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.svg".replace(".svg", ".png"),
                      fit="cover", properties={"x": 0, "y": 0,
                                               "width": 1280, "height": 720}),
                Layer(id="s1-character", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/character-avery.png", fit="contain",
                      properties={"x": 120, "y": 80, "width": 400, "height": 600},
                      animations=[Animation(property="x", from_value=120,
                                            to_value=700, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="s1-prop", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/prop-signal-lamp.png", fit="contain",
                      properties={"x": 980, "y": 430, "width": 130,
                                  "height": 130}),
                Layer(id="s1-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Persistent vector character — original costume",
                      properties={"x": 640, "y": 660, "align": "center",
                                  "font_size": 34, "color": "white"}),
            ]),
            Scene(id="vs01-revised", duration=3.0, layers=[
                Layer(id="s2-bg", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/environment-lab.png", fit="cover",
                      properties={"x": 0, "y": 0, "width": 1280, "height": 720}),
                Layer(id="s2-character", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/character-revised.png", fit="contain",
                      properties={"x": 700, "y": 80, "width": 400, "height": 600},
                      animations=[Animation(property="x", from_value=700,
                                            to_value=980, start=0,
                                            duration=3.0, easing="linear")]),
                Layer(id="s2-prop", kind=LayerKind.IMAGE, start=0, duration=3.0,
                      source="assets/prop-signal-lamp.png", fit="contain",
                      properties={"x": 980, "y": 430, "width": 130,
                                  "height": 130}),
                Layer(id="s2-caption", kind=LayerKind.TEXT, start=0.2, duration=2.6,
                      text="Bounded revision — costume recoloured, emblem hidden",
                      properties={"x": 640, "y": 660, "align": "center",
                                  "font_size": 34, "color": "white"}),
            ]),
        ],
    )
    project_path = OUT / "project.json"
    write_svg_text(project_path, project.model_dump_json(indent=2) + "\n")

    # Existing VideoProject/FFmpeg renderer consumes the raster previews.
    for source, name in ((character_path, "character-avery.png"),
                         (environment_path, "environment-lab.png"),
                         (prop_path, "prop-signal-lamp.png"),
                         (rev2_path, "character-revised.png")):
        target = ASSETS / name
        if source == environment_path:
            render_svg(source, target)
        elif source == prop_path:
            render_svg(source, target, size=256)
        else:
            render_svg(source, target, size=(512, 768))

    render_started = time.time()
    film = OUT / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=OUT)
    render_wall = round(time.time() - render_started, 2)
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-show_entries", "stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True).stdout)

    manifest = {
        "schema_version": "vs-01-demo/0.1",
        "profile_version": "vs-01/0.1",
        "assets": [
            _entry("CHAR-AVERY", AssetKind.CHARACTER, character_path,
                   ["svg", "vector", "character", "persistent"]),
            _entry("ENV-LAB", AssetKind.ENVIRONMENT, environment_path,
                   ["svg", "vector", "environment"]),
            _entry("PROP-SIGNAL-LAMP", AssetKind.PROP, prop_path,
                   ["svg", "vector", "prop", "reusable"]),
        ],
        "svg_validation": {
            "character": validate_svg_text(CHARACTER_SVG).metrics,
            "environment": validate_svg_text(ENVIRONMENT_SVG).metrics,
            "prop": validate_svg_text(PROP_SVG).metrics,
        },
        "component_maps": [
            {"asset": "CHAR-AVERY",
             "path": "assets/character-avery.components.json",
             "sha256": _digest(ASSETS / "character-avery.components.json")},
            {"asset": "PROP-SIGNAL-LAMP",
             "path": "assets/prop-signal-lamp.components.json",
             "sha256": _digest(ASSETS / "prop-signal-lamp.components.json")},
        ],
        "revisions": revisions,
        "project": {"path": "project.json", "sha256": _digest(project_path)},
        "previews": {name: str(path.relative_to(OUT).as_posix())
                     for name, path in previews.items()},
        "contact_sheet": "contact-sheet.png",
        "film": {"path": str(film.relative_to(REPO).as_posix()),
                 "sha256": _digest(film), "size_bytes": film.stat().st_size,
                 "probe": probe, "render_wall_s": render_wall},
        "build_wall_s": round(time.time() - started, 2),
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"VS-01 demo built: {film} ({film.stat().st_size} bytes, "
          f"{render_wall}s render)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
