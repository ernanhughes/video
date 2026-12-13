"""VS-07: native-resolution vector actors over a Blender laboratory.

H1 native-vs-crop shot comparison; H2 vector+raster shot; H3 vector+Blender
shot; H4 complete hybrid film. H5 synthesis is not run (no new inference).
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-hybrid-v1"
CAND = PROD / "candidates"
ASSETS = PROD / "assets"
SHOTS = PROD / "shots"
BUILD = PROD / "build"
VS06 = REPO / "productions" / "awakening-vector-v1"
VS06A = REPO / "productions" / "awakening-vector-v1a"
FPS = 30
SIZES = [3.0, 4.0, 4.0, 8.0, 3.0, 4.0, 4.0]

sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs06a"))
import build_film as bf  # noqa: E402
import build_candidates as bc  # noqa: E402

from video_harness.vector import render_svg  # noqa: E402
from video_runtime.models import VideoProject  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_all():
    maya = bf.load_actor("maya")
    theo = bf.load_actor("theo")
    terminals = {
        name: Image.open(bf.ASSETS / "terminal" / f"terminal-{name}.png").convert("RGBA")
        for name in ("idle", "self-updating", "pattern-b")
    }
    large = {
        name: Image.open(bf.ASSETS / "terminal" / f"terminal-{name}-large.png").convert("RGBA")
        for name in ("idle", "self-updating", "pattern-b")
    }
    dialogue = []
    for line in bf.DIALOGUE:
        duration, envelope = bf.read_wav_envelope(bf.AUDIO / line["asset"], FPS)
        dialogue.append({**line, "duration": duration, "envelope": envelope})
    bg = Image.open(ASSETS / "blender" / "lab-rgb-2560.png").convert("RGB")
    mask = Image.open(ASSETS / "blender" / "lab-foreground-mask-2560.png").convert("L")
    return maya, theo, terminals, large, dialogue, bg, mask


def terminal_state(shot: str, t: float) -> str:
    if shot == "s1":
        return "idle" if t < 2.2 else "self-updating"
    if shot in ("s2", "s3", "s4"):
        return "self-updating"
    if shot == "s5":
        return "self-updating" if t < 0.8 else "pattern-b"
    return "pattern-b"


def camera(shot: str, t: float) -> tuple[float, tuple[float, float]]:
    if shot == "s7":
        progress = min(1.0, max(0.0, t / 4.0))
        return 1.0 + 0.2 * (progress ** 1.4), (760, 350)
    if shot == "s4":
        plan = [(0.0, 0.9, 1.10, (740, 350)),
                (0.9, 2.8, 2.20, (980, 330)),
                (2.8, 3.6, 2.00, (580, 330)),
                (3.6, 6.3, 2.10, (580, 330)),
                (6.3, 7.1, 2.20, (980, 330)),
                (7.1, 8.0, 1.35, (740, 350))]
    elif shot == "s6":
        plan = [(0.0, 0.7, 1.18, (760, 350)),
                (0.7, 2.5, 2.00, (580, 330)),
                (2.5, 3.2, 2.20, (980, 330)),
                (3.2, 4.0, 1.18, (760, 350))]
    else:
        return 1.0, (640, 360)
    for start, end, zoom, center in plan:
        if start <= t < end:
            return zoom, center
    return 1.0, (640, 360)


def crop_stage(image: Image.Image, zoom: float,
               center: tuple[float, float]) -> Image.Image:
    width = max(1, int(round(2560 / zoom)))
    height = max(1, int(round(1440 / zoom)))
    x = int(round(center[0] * 2 - width / 2))
    y = int(round(center[1] * 2 - height / 2))
    x = max(0, min(2560 - width, x))
    y = max(0, min(1440 - height, y))
    return image.crop((x, y, x + width, y + height)).resize(
        (1280, 720), Image.LANCZOS)


def shadow_layer(x: float, scale: float) -> Image.Image:
    layer = Image.new("RGBA", (2560, 1440), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    cx = (x + 256 * scale) * 2
    cy = 562 * 2 - 8
    rx = 130 * scale * 2
    ry = 22 * scale * 2
    draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                 fill=(0, 0, 0, 105))
    return layer.filter(ImageFilter.GaussianBlur(14))


def render_frame(t: float, shot: str, maya, theo, terminals, bg, mask,
                 dialogue, model=False) -> Image.Image:
    frame = bg.copy()
    if shot == "s5":
        dark = frame.filter(ImageFilter.GaussianBlur(12))
        dark = Image.blend(dark, Image.new("RGB", dark.size, (4, 7, 11)), 0.55)
        terminal = terminals[terminal_state(shot, t)].resize((1440, 1440),
                                                             Image.LANCZOS)
        dark.paste(terminal, (560, 0), terminal)
        return dark.resize((1280, 720), Image.LANCZOS)
    poses = []
    for actor in ("maya", "theo"):
        if shot == "s1" and actor == "theo":
            continue
        pose, x, _contact = bc.performance_pose(
            actor, shot, t, model, dialogue, bc.LINE_START)
        poses.append((actor, pose, x))
        frame = Image.alpha_composite(
            frame.convert("RGBA"), shadow_layer(x, bf.MAYA_SCALE if actor == "maya"
                                                else bf.THEO_SCALE)).convert("RGB")
    terminal = terminals[terminal_state(shot, t)].resize((614, 614),
                                                         Image.LANCZOS)
    frame.paste(terminal, (1940, 510), terminal)
    for actor, pose, x in poses:
        if actor == "maya":
            rig, svg, scale, paste_y = maya
        else:
            rig, svg, scale, paste_y = theo
        image = bf.render_actor(rig, svg, pose, scale * 2,
                                BUILD / "actor.png")
        frame.paste(image, (round(x * 2), round(paste_y * 2)), image)
    # Authored foreground occlusion: door frame only.
    fg = frame.convert("RGBA")
    layer = bg.convert("RGBA")
    layer.putalpha(mask)
    frame = Image.alpha_composite(fg, layer).convert("RGB")
    zoom, center = camera(shot, t)
    return crop_stage(frame, zoom, center)


def encode_frames(frames: Path, out: Path, count: int) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
         "-crf", "18", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])


def make_project(shots_dir: Path, audio_dir: Path, out: Path) -> VideoProject:
    project = VideoProject.model_validate_json(
        (VS06 / "project.json").read_text(encoding="utf-8"))
    payload = project.model_dump()
    for index, scene in enumerate(payload["scenes"]):
        for layer in scene["layers"]:
            if layer["kind"] == "video":
                layer["source"] = f"shots/shot-{index + 1}.mp4"
            elif layer["kind"] == "audio":
                layer["source"] = f"assets/audio/scene-{index + 1}-mix.wav"
        scene["duration"] = SIZES[index]
    project = VideoProject.model_validate(payload)
    out.write_text(project.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return project


def full_hybrid(maya, theo, terminals, bg, mask, dialogue) -> dict:
    started = time.time()
    for index in range(7):
        d = BUILD / f"h4-shot-{index + 1}"
        d.mkdir(parents=True, exist_ok=True)
        for frame in range(int(SIZES[index] * FPS)):
            render_frame(frame / FPS, f"s{index + 1}", maya, theo, terminals,
                         bg, mask, dialogue).save(d / f"frame_{frame + 1:04d}.png")
        encode_frames(d, SHOTS / f"shot-{index + 1}.mp4",
                      int(SIZES[index] * FPS))
        shutil.rmtree(d)
    shutil.copytree(VS06 / "assets" / "audio", PROD / "assets" / "audio",
                    dirs_exist_ok=True)
    project = make_project(SHOTS, PROD / "assets" / "audio",
                           PROD / "project.json")
    film = PROD / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=PROD)
    return {"film": "film.mp4", "sha256": sha(film),
            "bytes": film.stat().st_size,
            "wall_s": round(time.time() - started, 2)}


def short_shot(name: str, shot: str, duration: float, bg_image,
               mask, maya, theo, terminals, dialogue) -> dict:
    out = CAND / name
    frames = BUILD / f"{name}-frames"
    frames.mkdir(parents=True, exist_ok=True)
    for frame in range(int(duration * FPS)):
        render_frame(frame / FPS, shot, maya, theo, terminals,
                     bg_image, mask, dialogue).save(
            frames / f"frame_{frame + 1:04d}.png")
    out.mkdir(parents=True, exist_ok=True)
    encode_frames(frames, out / "film.mp4", int(duration * FPS))
    shutil.rmtree(frames)
    # Reuse the accepted scene audio for the same shot length.
    scene_index = int(shot[1]) - 1
    audio = VS06 / "assets" / "audio" / f"scene-{scene_index + 1}-mix.wav"
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(out / "film.mp4"), "-i", str(audio),
         "-t", str(duration), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", str(out / "film-audio.mp4")],
        capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-400:])
    (out / "film.mp4").unlink()
    (out / "film-audio.mp4").rename(out / "film.mp4")
    return {"film": f"candidates/{name}/film.mp4",
            "sha256": sha(out / "film.mp4"),
            "bytes": (out / "film.mp4").stat().st_size}


def native_comparison(maya, terminals, large, dialogue) -> dict:
    # Native vector stage at 2x, same actor/pose/framing as the accepted s4.
    env_path = VS06 / "assets" / "environment-lab.png"
    env = Image.open(env_path).convert("RGB")
    env_svg = PROD / "build" / "native-environment.png"
    env_svg.parent.mkdir(parents=True, exist_ok=True)
    render_svg(VS06 / "assets" / "environment-lab.svg", env_svg,
               size=(2560, 1440))
    env2 = Image.open(env_svg).convert("RGB")
    pose, x, _ = bc.performance_pose("maya", "s4", 2.0, False, dialogue,
                                     bc.LINE_START)
    rig, svg, scale, paste_y = maya
    actor = bf.render_actor(rig, svg, pose, scale * 2,
                            BUILD / "native-actor.png")
    frame = env2.copy()
    terminal_native = large["self-updating"].resize((614, 614), Image.LANCZOS)
    frame.paste(terminal_native, (1940, 510), terminal_native)
    frame.paste(actor, (round(x * 2), round(paste_y * 2)), actor)
    native = crop_stage(frame, 1.85, (950, 330))
    native.save(PROD / "reports" / "native-s4.png")
    # Raster crop from the accepted full frame.
    crop = env.copy()
    terminal = terminals["self-updating"].resize((307, 307), Image.LANCZOS)
    crop.paste(terminal, (970, 255), terminal)
    actor_small = actor.resize((round(512 * scale), round(512 * scale)),
                               Image.LANCZOS)
    crop.paste(actor_small, (round(x), round(paste_y)), actor_small)
    raster = crop.crop((588, 136, 1280, 525)).resize(
        (1280, 720), Image.LANCZOS)
    raster.save(PROD / "reports" / "raster-s4.png")
    pair = Image.new("RGB", (1280, 390), (15, 20, 27))
    pair.paste(raster.resize((620, 349)), (10, 30))
    pair.paste(native.resize((620, 349)), (650, 30))
    draw = ImageDraw.Draw(pair)
    from PIL import ImageFont
    font = ImageFont.truetype("arial.ttf", 17)
    draw.text((10, 8), "Raster crop (accepted)", fill=(230, 236, 242),
              font=font)
    draw.text((650, 8), "Native vector render (2x)", fill=(230, 236, 242),
              font=font)
    pair.save(PROD / "reports" / "native-vs-crop.png")
    return {
        "native": "reports/native-s4.png",
        "raster": "reports/raster-s4.png",
        "pair": "reports/native-vs-crop.png",
        "note": "same pose/actor/terminal; native stage 2560×1440",
    }


def main() -> int:
    for directory in (CAND, ASSETS, SHOTS, BUILD, PROD / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    might = load_all()
    maya, theo, terminals, large, dialogue, bg, mask = might
    # H1: matched native-vs-raster shot.
    h1 = native_comparison(maya, terminals, large, dialogue)
    # H2: vector actors with the retained raster environment.
    raster_bg = Image.open(VS06 / "assets" / "environment-lab.png").convert(
        "RGB").resize((2560, 1440), Image.LANCZOS)
    blank_mask = Image.new("L", (2560, 1440), 0)
    h2 = short_shot("h2-raster-shot", "s1", 3.0, raster_bg, blank_mask,
                    maya, theo, terminals, dialogue)
    # H3: one Blender-integrated shot (entrance).
    h3 = short_shot("h3-blender-shot", "s2", 4.0, bg, mask,
                    maya, theo, terminals, dialogue)
    # H4: complete native-resolution hybrid film.
    h4 = full_hybrid(maya, theo, terminals, bg, mask, dialogue)
    report = {
        "schema_version": "vs-07-hybrid/0.1",
        "h0": {"film": "../awakening-vector-v1a/candidates/v5-combined/film.mp4",
               "sha256": sha(VS06A / "candidates" / "v5-combined" / "film.mp4")},
        "h1_native": h1,
        "h2_raster": h2,
        "h3_blender": h3,
        "h4_complete": h4,
        "h5_synthesis": {"status": "NOT_EVALUATED",
                         "reason": "no authorised new inference was required "
                                   "and no protected-information test was run"},
        "blender": {
            "rgb": "assets/blender/lab-rgb-2560.png",
            "depth": "assets/blender/lab-depth-2560.png",
            "foreground_mask": "assets/blender/lab-foreground-mask-2560.png",
            "scene": "assets/blender/awakening-lab.blend",
        },
    }
    (PROD / "manifest.json").write_text(json.dumps(report, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
