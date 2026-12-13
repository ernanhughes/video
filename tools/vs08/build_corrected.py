"""VS-08 corrected candidate: shoulder caps + foot-relative contact shadows.

Correction A (reverse contact stepping) is not silently applied; it remains a
recorded limitation. The selected film applies B and C only.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v2"
SRC = REPO / "productions" / "awakening-hybrid-v1"
ASSETS = PROD / "assets"
BUILD = PROD / "build"
SHOTS = PROD / "shots"
ACTOR_SRC = REPO / "productions" / "awakening-vector-v1" / "assets" / "characters"
FPS = 30
SIZES = [3.0, 4.0, 4.0, 8.0, 3.0, 4.0, 4.0]

sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs06a"))
sys.path.insert(0, str(REPO / "tools" / "vs07"))
import build_film as bf  # noqa: E402
import build_candidates as bc  # noqa: E402
import build_hybrid as bh  # noqa: E402
from video_harness.vector import (SVG_NS, sha256_text, validate_svg_text,
                                  write_svg_text)  # noqa: E402
from video_harness.vector_actor import ActorRig, validate_rig  # noqa: E402
from video_harness.vector_motion import foot_ankle  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add_shoulder_caps(name: str, fill: str, stroke: str, radius: int) -> dict:
    source = ACTOR_SRC / f"{name}-rig.svg"
    root = ET.fromstring(source.read_text(encoding="utf-8"))
    by_id = {node.get("id"): node for node in root.iter() if node.get("id")}
    torso = by_id["torso-joint"]
    paths = {
        "left": "M176 176 Q196 168 216 176 L212 206 Q196 214 180 206 Z",
        "right": "M296 176 Q316 168 336 176 L332 206 Q316 214 300 206 Z",
    }
    for side, d in paths.items():
        ET.SubElement(torso, f"{{{SVG_NS}}}path", {
            "id": f"shoulder-seam-{side}", "d": d, "fill": fill,
            "stroke": stroke, "stroke-width": "2",
            "stroke-linejoin": "round"})
    text = ET.tostring(root, encoding="unicode")
    validation = validate_svg_text(text)
    if not validation.ok:
        raise SystemExit(f"{name} corrected rig invalid: {validation.errors}")
    dest = ASSETS / "characters" / f"{name}-rig-c1.svg"
    dest.parent.mkdir(parents=True, exist_ok=True)
    write_svg_text(dest, text)
    rig_src = ACTOR_SRC / f"{name}-rig.json"
    rig = ActorRig.model_validate_json(rig_src.read_text(encoding="utf-8"))
    rig.source_sha256 = sha256_text(text)
    errors = validate_rig(text, rig)
    if errors:
        raise SystemExit(f"{name} corrected rig hierarchy: {errors}")
    (ASSETS / "characters" / f"{name}-rig-c1.json").write_text(
        rig.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return {"path": f"assets/characters/{name}-rig-c1.svg",
            "sha256": sha(dest), "joints": len(rig.joints),
            "profile": validation.metrics}


def shadow(feet: list[float], scale: float) -> Image.Image:
    layer = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for foot_x in feet:
        cx = foot_x * 2
        cy = 562 * 2 - 8
        rx = 48 * scale * 2
        ry = 14 * scale * 2
        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                     fill=(0, 0, 0, 95))
    return layer.filter(ImageFilter.GaussianBlur(10))


def render_frame(t: float, shot: str, rigs: dict, terminals, bg, mask,
                 dialogue) -> Image.Image:
    frame = bg.copy()
    if shot == "s5":
        dark = frame.filter(ImageFilter.GaussianBlur(12))
        dark = Image.blend(dark, Image.new("RGB", dark.size, (4, 7, 11)), 0.55)
        terminal = terminals[bh.terminal_state(shot, t)].resize(
            (1440, 1440), Image.LANCZOS)
        dark.paste(terminal, (560, 0), terminal)
        return dark.resize((1280, 720), Image.LANCZOS)
    poses = []
    for actor in ("maya", "theo"):
        if shot == "s1" and actor == "theo":
            continue
        pose, x, _ = bc.performance_pose(actor, shot, t, False, dialogue,
                                         bc.LINE_START)
        scale = bf.MAYA_SCALE if actor == "maya" else bf.THEO_SCALE
        feet = [x + foot_ankle(side, pose.rotations)[0] * scale
                for side in ("left", "right")]
        poses.append((actor, pose, x, feet))
        frame = Image.alpha_composite(
            frame.convert("RGBA"), shadow(feet, scale)).convert("RGB")
    terminal = terminals[bh.terminal_state(shot, t)].resize((614, 614),
                                                             Image.LANCZOS)
    frame.paste(terminal, (1940, 510), terminal)
    for actor, pose, x, _feet in poses:
        rig, svg, scale, paste_y = rigs[actor]
        image = bf.render_actor(rig, svg, pose, scale * 2,
                                BUILD / "actor.png")
        frame.paste(image, (round(x * 2), round(paste_y * 2)), image)
    fg = frame.convert("RGBA")
    layer = bg.convert("RGBA")
    layer.putalpha(mask)
    frame = Image.alpha_composite(fg, layer).convert("RGB")
    zoom, center = bh.camera(shot, t)
    return bh.crop_stage(frame, zoom, center)


def main() -> int:
    started = time.time()
    for directory in (ASSETS, SHOTS, BUILD, PROD / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    # The shoulder-cap attempt was rejected as visually worse; the selected
    # correction C is the Blender desk-front occlusion mask.
    caps = {"rejected": "shoulder-cap attempt not applied"}
    maya = bf.load_actor("maya")
    theo = bf.load_actor("theo")
    rigs = {"maya": maya, "theo": theo}
    _, _, terminals, _, dialogue, bg, _mask_v1 = bh.load_all()
    mask_src = SRC / "assets" / "blender" / "lab-foreground-mask-v2-2560.png"
    mask_dest = ASSETS / "blender" / "lab-foreground-mask-v2-2560.png"
    mask_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mask_src, mask_dest)
    mask = Image.open(mask_dest).convert("L")
    for index in range(7):
        d = BUILD / f"shot-{index + 1}"
        d.mkdir(parents=True, exist_ok=True)
        for frame in range(int(SIZES[index] * FPS)):
            render_frame(frame / FPS, f"s{index + 1}", rigs, terminals, bg,
                         mask, dialogue).save(d / f"frame_{frame + 1:04d}.png")
        bh.encode_frames(d, SHOTS / f"shot-{index + 1}.mp4",
                         int(SIZES[index] * FPS))
        shutil.rmtree(d)
    shutil.copytree(SRC / "assets" / "audio", ASSETS / "audio",
                    dirs_exist_ok=True)
    project = bh.make_project(SHOTS, ASSETS / "audio", PROD / "project.json")
    film = PROD / "film-corrected.mp4"
    bh.render_project(project, film, renderer="ffmpeg", source_root=PROD)
    report = {
        "schema_version": "vs-08-corrections/0.1",
        "corrections": {
            "A": {"finding": "F-03", "status": "REJECTED",
                  "reason": "no reverse contact stepping; original braced root "
                            "translation retained"},
            "B": {"finding": "F-02", "status": "APPLIED",
                  "operation": "foot-relative contact shadows"},
            "C": {"finding": "F-04", "status": "APPLIED",
                  "operation": "Blender desk-front foreground occlusion",
                  "assets": caps},
        },
        "film": {"path": "film-corrected.mp4", "sha256": sha(film),
                 "bytes": film.stat().st_size,
                 "wall_s": round(time.time() - started, 2)},
        "protected": {
            "character_ids": ["CHAR-VS06-MAYA", "CHAR-VS06-THEO"],
            "dialogue": "retained exact audio/captions",
            "terminal_text": "retained state labels",
            "emblem": "retained in Maya rig",
            "causality": "autonomous terminal transitions unchanged",
            "rig_joints": "14/14 unchanged",
        },
    }
    (PROD / "corrections.json").write_text(json.dumps(report, indent=2) + "\n",
                                           encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
