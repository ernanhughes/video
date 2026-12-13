"""VP-02 complete production: One Good Day (Latent kitchen scene)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import subprocess
import time
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from video_harness.performance_recipes import apply_recipe
from video_harness.vector import render_svg, write_svg_text
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose
from video_harness.vector_motion import (foot_ankle, idle_pose, merge_pose,
                                         simulate_walk)
from video_harness.vector_performance import mouth_open_from_level, read_wav_envelope
from video_runtime.models import Canvas, Layer, LayerKind, MediaFit, Scene, VideoProject
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
CHARS = PROD / "characters"
ASSETS = PROD / "assets"
AUDIO = PROD / "audio"
SHOTS = PROD / "shots"
BUILD = PROD / "build"
FPS = 24
WIDTH = 2560
HEIGHT = 1440
OUT_W = 1280
OUT_H = 720
GROUND = 1124.0
RATE = 44100

SHOT_PLAN = [
    {"id": "s1", "duration": 5.0, "camera": "wide", "focus": "environment",
     "actors": ["patrick"], "lines": [], "action": "none"},
    {"id": "s2", "duration": 5.0, "camera": "medium", "focus": "sheila",
     "actors": ["patrick", "sheila"], "lines": [("d01", 0.8)],
     "action": "walk"},
    {"id": "s3", "duration": 5.0, "camera": "over_shoulder", "focus": "patrick",
     "actors": ["patrick", "sheila"], "lines": [("d02", 0.6), ("d03", 2.9)],
     "action": "reaction"},
    {"id": "s4", "duration": 6.0, "camera": "two-shot", "focus": "both",
     "actors": ["patrick", "sheila"], "lines": [("d04", 0.5), ("d05", 2.9)],
     "action": "reaction"},
    {"id": "s5", "duration": 4.5, "camera": "medium", "focus": "both",
     "actors": ["patrick", "sheila"], "lines": [("d06", 0.5)],
     "action": "object"},
    {"id": "s6", "duration": 5.0, "camera": "close", "focus": "patrick",
     "actors": ["patrick", "sheila"], "lines": [("d07", 0.8)],
     "action": "look"},
    {"id": "s7", "duration": 11.0, "camera": "close", "focus": "patrick",
     "actors": ["patrick", "sheila"], "lines": [("d08", 0.5)],
     "action": "none"},
    {"id": "s8", "duration": 5.5, "camera": "close", "focus": "patrick",
     "actors": ["patrick", "sheila"], "lines": [("d09", 0.6)],
     "action": "reaction"},
    {"id": "s9", "duration": 8.0, "camera": "medium", "focus": "patrick",
     "actors": ["patrick", "sheila"], "lines": [("d10", 0.5)],
     "action": "look"},
    {"id": "s10", "duration": 5.0, "camera": "two-shot", "focus": "both",
     "actors": ["patrick", "sheila"], "lines": [("d11", 0.6)],
     "action": "restage_cut"},
    {"id": "s11", "duration": 6.5, "camera": "insert", "focus": "object",
     "actors": ["patrick", "sheila"], "lines": [("d12", 0.6)],
     "action": "object"},
    {"id": "s12", "duration": 7.5, "camera": "medium", "focus": "sheila",
     "actors": ["patrick", "sheila"], "lines": [("d13", 0.7)],
     "action": "object"},
]

CAMERA = {
    "s1": (1.0, (1280, 720)),
    "s2": (1.55, (1120, 650)),
    "s3": (1.60, (900, 650)),
    "s4": (1.35, (950, 680)),
    "s5": (1.55, (1050, 650)),
    "s6": (2.40, (650, 600)),
    "s7": (2.60, (650, 590)),
    "s8": (2.50, (650, 600)),
    "s9": (1.90, (650, 650)),
    "s10": (1.45, (1050, 680)),
    "s12": (1.55, (1950, 650)),
}

PATRICK_X = 650.0
SHEILA_X = 1250.0
FRIDGE_SHEILA_X = 2050.0
FRIDGE_PATRICK_X = 1500.0
WALK_SHEILA = simulate_walk(980.0, 2.0, cycle_s=1.2)
WALK_BACK_PATRICK = simulate_walk(PATRICK_X, 0.6, cycle_s=4.0, direction=-1)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_assets() -> dict:
    assets = json.loads((ASSETS / "assets.json").read_text(encoding="utf-8"))
    views = {}
    for view in assets["views"]["views"]:
        views[view["view_id"]] = {
            **view,
            "rig": ActorRig.model_validate_json(
                (PROD / view["rig"]).read_text(encoding="utf-8")),
            "svg": (PROD / view["svg"]).read_text(encoding="utf-8"),
        }
    dialogue = json.loads((AUDIO / "dialogue.json").read_text(
        encoding="utf-8"))["lines"]
    for line in dialogue:
        _duration, envelope = read_wav_envelope(PROD / line["wav"], FPS)
        line["envelope"] = envelope
    bg = Image.open(ASSETS / "kitchen.png").convert("RGB")
    fg = Image.open(ASSETS / "kitchen-foreground.png").convert("RGBA")
    return {"assets": assets, "views": views, "dialogue": dialogue,
            "background": bg, "foreground": fg}


def build_timeline(assets: dict) -> dict:
    cursor = 0.0
    starts = {}
    shots = []
    for shot in SHOT_PLAN:
        shot_start = cursor
        for line_id, local in shot["lines"]:
            starts[line_id] = round(cursor + local, 4)
        shots.append({**shot, "start_s": shot_start,
                      "end_s": round(shot_start + shot["duration"], 4)})
        cursor += shot["duration"]
    lines = []
    for line in assets["dialogue"]:
        if line["id"] not in starts:
            raise SystemExit(f"unscheduled line {line['id']}")
        lines.append({**line, "start_s": starts[line["id"]],
                      "end_s": round(starts[line["id"]] +
                                     line["duration_s"], 4)})
    return {"schema_version": "vp-02-timeline/0.1", "fps": FPS,
            "duration_s": round(cursor, 3), "shots": shots, "dialogue": lines}


def active_line(actor: str, global_t: float, timeline: dict) -> dict | None:
    for line in timeline["dialogue"]:
        if (line["speaker"] == actor and line["start_s"] <= global_t <
                line["end_s"]):
            return line
    return None


def mouth_for(line: dict | None, global_t: float) -> float:
    if line is None:
        return 0.0
    local = global_t - line["start_s"]
    if local < 0 or local >= line["duration_s"]:
        return 0.0
    idx = min(len(line["envelope"]) - 1, int(local * FPS))
    return mouth_open_from_level(line["envelope"][idx])


def walk_state(traj: dict, t: float, walk_s: float, gaze: tuple[float, float],
               scale: float) -> tuple[VectorPose, float]:
    if t < walk_s:
        frame = traj["frames"][min(int(t * FPS), len(traj["frames"]) - 1)]
        pose = frame.pose.model_copy(deep=True)
        pose.gaze = [gaze[0], gaze[1]]
        return pose, frame.x + 256 * scale
    last = traj["frames"][-1]
    settle = min(1.0, (t - walk_s) / 0.35)
    return merge_pose(last.pose, idle_pose(t, gaze=gaze), settle), \
        last.x + 256 * scale


def patrick_base(t: float, gaze=(2.0, 0.5)) -> VectorPose:
    pose = idle_pose(t, gaze=gaze)
    pose.rotations.update({"head-joint": 4.0, "torso-joint": 1.0,
                           "arm-left-upper": 4.0, "arm-right-upper": -4.0,
                           "arm-left-fore": 8.0, "arm-right-fore": -8.0})
    pose.expression = "concerned"
    pose.eye_open = 0.86
    pose.eyebrow_height = 1.5
    pose.eyebrow_tilt = 4.0
    pose.mouth_curve = -0.2
    return pose


def sheila_base(t: float, gaze=(-2.0, 0.5)) -> VectorPose:
    pose = idle_pose(t, gaze=gaze)
    pose.rotations.update({"head-joint": -2.0, "torso-joint": -0.5,
                           "arm-left-upper": 2.0, "arm-right-upper": -2.0})
    pose.expression = "neutral"
    pose.eye_open = 0.96
    pose.mouth_curve = 0.0
    return pose


def performance(actor: str, shot: str, t: float, global_t: float,
                assets: dict, timeline: dict) -> tuple[VectorPose, float]:
    line = active_line(actor, global_t, timeline)
    mouth = mouth_for(line, global_t)
    if actor == "patrick":
        pose = patrick_base(t)
        x = PATRICK_X
        if shot == "s1":
            pose = apply_recipe(pose, "controlled_tension", weight=0.7,
                                gaze=(0.5, 0.9))
            pose.rotations["head-joint"] = 7.0
        elif shot in ("s2", "s3"):
            pose = apply_recipe(pose, "guarded_listening", weight=0.55,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 3.0
        elif shot == "s4":
            pose = apply_recipe(pose, "growing_unease", weight=0.55,
                                gaze=(2.0, 0.5))
        elif shot == "s5":
            pose, x = walk_state(WALK_BACK_PATRICK, t, 0.6,
                                 (2.0, 0.5), 0.92)
            pose = apply_recipe(pose, "guarded_listening", weight=0.5,
                                gaze=(2.0, 0.5))
        elif shot == "s6":
            pose = apply_recipe(pose, "concern", weight=0.8,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 1.0
            pose.eye_open = 0.95
        elif shot == "s7":
            pose = apply_recipe(pose, "growing_unease", weight=0.7,
                                gaze=(1.0, 0.7))
            pose.rotations["head-joint"] = 2.0
            if 3.0 <= t <= 5.0:
                pose.rotations["head-joint"] = 4.0
            if 6.0 <= t <= 8.5:
                pose.rotations["head-joint"] = 0.0
                pose.gaze = [0.5, 0.8]
        elif shot == "s8":
            pose = apply_recipe(pose, "controlled_tension", weight=0.75,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 2.5
            pose.eye_open = 0.9
        elif shot == "s9":
            pose = apply_recipe(pose, "discomfort", weight=0.55,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 3.0
        elif shot == "s10":
            pose = apply_recipe(pose, "growing_unease", weight=0.6,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 1.0
            pose.rotations["torso-joint"] = 2.0
        elif shot == "s12":
            pose = apply_recipe(pose, "concealed_disagreement", weight=0.45,
                                gaze=(2.0, 0.5))
        if mouth > 0:
            pose.expression = "speaking"
            pose.mouth_open = mouth
        return pose, x

    # Sheila
    pose = sheila_base(t)
    x = SHEILA_X
    if shot == "s2":
        pose, x = walk_state(WALK_SHEILA, t, 2.0, (-2.0, 0.5), 0.84)
        pose = apply_recipe(pose, "attentive_listening", weight=0.35,
                            gaze=(-2.0, 0.5))
    elif shot == "s3":
        pose = apply_recipe(pose, "guarded_listening", weight=0.65,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.0
    elif shot == "s4":
        pose = apply_recipe(pose, "concern", weight=0.55,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.0
    elif shot == "s5":
        pose = apply_recipe(pose, "attentive_listening", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -4.0
    elif shot in ("s6", "s7", "s8", "s9"):
        pose = apply_recipe(pose, "concern", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -2.0
    elif shot == "s10":
        x = 1450.0
        pose = apply_recipe(pose, "guarded_listening", weight=0.55,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -4.0
        pose.rotations["torso-joint"] = -2.0
    elif shot == "s12":
        x = FRIDGE_SHEILA_X
        pose = apply_recipe(pose, "attentive_listening", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -5.0
        if t > 3.0:
            pose = apply_recipe(pose, "reassurance", weight=0.25,
                                gaze=(-2.0, 0.5))
    if mouth > 0:
        pose.expression = "speaking"
        pose.mouth_open = mouth
    return pose, x


def render_actor(actor: dict, pose: VectorPose, scale: float,
                 dest: Path) -> Image.Image:
    posed = evaluate_pose(actor["svg"], actor["rig"], pose)
    svg_path = dest.with_suffix(".svg")
    write_svg_text(svg_path, posed)
    target = (round(512 * scale * 2), round(512 * scale * 2))
    png = render_svg(svg_path, dest, size=target, timeout_s=60.0)
    return Image.open(png).convert("RGBA")


def shadow_layer(scale: float, pose: VectorPose, x: float,
                 support: str | None = None) -> Image.Image:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    left = foot_ankle("left", pose.rotations)
    right = foot_ankle("right", pose.rotations)
    if support == "left":
        local = left[0]
    elif support == "right":
        local = right[0]
    else:
        local = (left[0] + right[0]) / 2
    scale2 = scale * 2
    cx = x + (local - 256.0) * scale2
    cy = GROUND - 6
    rx = 138 * scale2
    ry = 20 * scale2
    draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                 fill=(0, 0, 0, 110))
    return layer.filter(ImageFilter.GaussianBlur(16))


def crop_stage(image: Image.Image, zoom: float,
               center: tuple[float, float]) -> Image.Image:
    width = max(1, int(round(WIDTH / zoom)))
    height = max(1, int(round(HEIGHT / zoom)))
    x = int(round(center[0] - width / 2))
    y = int(round(center[1] - height / 2))
    x = max(0, min(WIDTH - width, x))
    y = max(0, min(HEIGHT - height, y))
    return image.crop((x, y, x + width, y + height)).resize(
        (OUT_W, OUT_H), Image.LANCZOS)


def render_standard_frame(shot: str, t: float, global_t: float,
                          assets: dict, timeline: dict) -> Image.Image:
    frame = assets["background"].copy().convert("RGBA")
    actors = []
    for actor_id in ("patrick", "sheila"):
        if shot == "s1" and actor_id == "sheila":
            continue
        pose, x = performance(actor_id, shot, t, global_t, assets, timeline)
        actors.append((actor_id, pose, x))
    for actor_id, pose, x in actors:
        if shot == "s3" and actor_id == "sheila":
            continue
        if shot == "s12" and actor_id == "patrick":
            continue
        scale = 0.92 if actor_id == "patrick" else 0.84
        frame = Image.alpha_composite(
            frame, shadow_layer(scale, pose, x)).convert("RGBA")
    for actor_id, pose, x in actors:
        scale = 0.92 if actor_id == "patrick" else 0.84
        if shot == "s3" and actor_id == "sheila":
            view = assets["views"]["sheila-rear"]
            fg_scale = 1.6
            image = render_actor(view, pose, fg_scale,
                                 BUILD / "sheila-rear.png")
            mask = Image.new("L", image.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.rectangle((0, 0, image.width, 1000), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(40))
            image.putalpha(Image.composite(image.getchannel("A"),
                                           Image.new("L", image.size, 0),
                                           mask))
            paste_x = 1550 - 256 * fg_scale * 2
            paste_y = -41
            frame.paste(image, (round(paste_x), round(paste_y)), image)
            continue
        if shot == "s12" and actor_id == "patrick":
            view = assets["views"]["patrick-rear"]
            fg_scale = 1.35
            image = render_actor(view, pose, fg_scale,
                                 BUILD / "patrick-rear.png")
            mask = Image.new("L", image.size, 0)
            draw = ImageDraw.Draw(mask)
            draw.rectangle((0, 0, image.width, 1000), fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(40))
            image.putalpha(Image.composite(image.getchannel("A"),
                                           Image.new("L", image.size, 0),
                                           mask))
            paste_x = 1450 - 256 * fg_scale * 2
            paste_y = -20
            frame.paste(image, (round(paste_x), round(paste_y)), image)
            continue
        if shot == "s1" and actor_id == "patrick":
            view = assets["views"]["patrick-rear"]
        else:
            view = assets["views"]["patrick-front" if actor_id == "patrick"
                           else "sheila-front"]
        image = render_actor(view, pose, scale,
                             BUILD / f"{actor_id}.png")
        paste_y = GROUND - 470 * scale * 2
        paste_x = x - 256 * scale * 2
        frame.paste(image, (round(paste_x), round(paste_y)), image)
    # Foreground table/chair occlusion.
    fg = assets["foreground"].copy()
    frame = Image.alpha_composite(frame, fg).convert("RGBA")
    zoom, center = CAMERA[shot]
    return crop_stage(frame.convert("RGB"), zoom, center)


def draw_envelope(t: float) -> Image.Image:
    image = Image.new("RGBA", (720, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((10, 10, 710, 410), radius=12, fill="#E8DDBB",
                           outline="#A89A78", width=6)
    draw.line((10, 80, 710, 80), fill="#C8B98E", width=4)
    draw.text((40, 30), "BILL", fill="#8C7B62",
              font=ImageFont.truetype("arial.ttf", 28))
    if t >= 1.0:
        draw.text((50, 120), "ONE GOOD DAY", fill="#2A2119",
                  font=ImageFont.truetype("arial.ttf", 58))
    lines = [("eat", 205, 1.8), ("walk", 247, 2.2),
             ("stay in the day", 289, 2.6),
             ("if I say your name twice come back", 331, 3.0)]
    for text, y, threshold in lines:
        if t >= threshold:
            draw.text((60, y), text, fill="#3A2E22",
                      font=ImageFont.truetype("arial.ttf", 30))
    if t >= 4.2:
        draw.text((60, 375), "no saving the world before dinner",
                  fill="#3A2E22", font=ImageFont.truetype("arial.ttf", 26))
    return image


def hand(draw: ImageDraw.ImageDraw, x: int, y: int, side: str,
         sleeve: str, skin: str = "#D2A57E", size: float = 1.3) -> None:
    sign = -1 if side == "left" else 1
    sx1 = x + sign * 120 * size
    sx1, sx2 = sorted((sx1, x))
    draw.rounded_rectangle((sx1, y - 38 * size, sx2, y + 38 * size),
                           radius=24 * size, fill=sleeve, outline="#1A1A1A",
                           width=3)
    draw.ellipse((x - 38 * size, y - 34 * size, x + 38 * size,
                  y + 34 * size), fill=skin, outline="#7A5230", width=3)
    for index in range(4):
        x1 = x + sign * (8 + index * 14) * size
        x2 = x + sign * (18 + index * 14) * size
        x1, x2 = sorted((x1, x2))
        draw.rounded_rectangle((x1, y - 22 * size, x2, y + 22 * size),
                               radius=8 * size, fill=skin,
                               outline="#7A5230", width=2)


def render_insert(t: float, global_t: float, assets: dict,
                  timeline: dict) -> Image.Image:
    # Close-up counter background.
    bg = assets["background"].crop((1050, 560, 2250, 1235)).resize(
        (OUT_W, OUT_H), Image.LANCZOS).convert("RGBA")
    bg = bg.filter(ImageFilter.GaussianBlur(4))
    overlay = Image.new("RGBA", (OUT_W, OUT_H), (8, 12, 16, 90))
    frame = Image.alpha_composite(bg, overlay)
    envelope = draw_envelope(t).resize((420, 245), Image.LANCZOS)
    frame.paste(envelope, (430, 250), envelope)
    # Hands and pen.
    draw = ImageDraw.Draw(frame)
    # Sheila hand enters from left, Patrick from right.
    if t < 3.2:
        sheila_x, patrick_x = 360, 920
    elif t < 4.0:
        p = min(1.0, (t - 3.2) / 0.8)
        sheila_x = 360 + 170 * p
        patrick_x = 920 - 180 * p
    elif t < 5.6:
        sheila_x, patrick_x = 360, 740
    else:
        p = min(1.0, (t - 5.6) / 0.5)
        sheila_x = 360 + 170 * p
        patrick_x = 740 + 180 * p
    if t >= 3.2:
        hand(draw, int(patrick_x), 430, "right", "#4A4F55", "#D2A57E")
    hand(draw, int(sheila_x), 430, "left", "#3E5A52", "#D8A47C")
    # Pen path: Sheila -> Patrick -> Sheila.
    if t < 3.2:
        pen_x, pen_y = sheila_x + 32, 420
    elif t < 4.0:
        p = min(1.0, (t - 3.2) / 0.8)
        pen_x = (sheila_x + 32) + (patrick_x - sheila_x - 60) * p
        pen_y = 420
    elif t < 5.6:
        pen_x, pen_y = patrick_x - 28, 420
    else:
        p = min(1.0, (t - 5.6) / 0.5)
        pen_x = (patrick_x - 28) + (sheila_x - patrick_x + 60) * p
        pen_y = 420
    # A short diagonal pen, held at its mid-point, rather than a line
    # crossing the envelope.
    draw.line((pen_x - 58, pen_y + 18, pen_x + 28, pen_y - 12),
              fill="#11171D", width=14)
    draw.line((pen_x - 52, pen_y + 15, pen_x + 24, pen_y - 10),
              fill="#2F3A44", width=9)
    draw.polygon([(pen_x + 24, pen_y - 16), (pen_x + 48, pen_y - 22),
                  (pen_x + 32, pen_y - 4)], fill="#C7A36B")
    # Paper/pen contact accents.
    if 1.0 <= t <= 3.0:
        draw.arc((420, 300, 860, 500), 200, 340, fill="#8C7B62", width=2)
    return frame.convert("RGB")


def encode(frames: Path, out: Path, count: int) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
         "-crf", "18", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-800:])


def read_wav(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        rate = handle.getframerate()
        frames = handle.getnframes()
        payload = handle.readframes(frames)
    values = np.frombuffer(payload, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        values = values.reshape(-1, channels).mean(axis=1)
    if rate != RATE:
        target = np.linspace(0, len(values) / rate,
                             int(len(values) * RATE / rate), endpoint=False)
        values = np.interp(target,
                           np.linspace(0, len(values) / rate, len(values),
                                       endpoint=False), values).astype(np.float32)
    return values


def add_at(master: np.ndarray, clip: np.ndarray, start_s: float,
           gain: float = 1.0) -> None:
    start = int(round(start_s * RATE))
    end = min(len(master), start + len(clip))
    if end > start:
        master[start:end] += clip[:end - start] * gain


def thump(duration: float = 0.14, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    env = np.exp(-t * 28)
    return (np.sin(2 * np.pi * 68 * t) * env * 0.55 +
            rng.normal(0, 1, n) * np.exp(-t * 100) * 0.08).astype(np.float32)


def build_audio(timeline: dict) -> dict:
    total = int(round(timeline["duration_s"] * RATE))
    master = np.zeros(total, dtype=np.float32)
    rng = np.random.default_rng(202)
    t = np.arange(total) / RATE
    # Rain/window and fridge hum.
    rain = rng.normal(0, 0.010, total).astype(np.float32)
    kernel = np.ones(600) / 600
    rain = np.convolve(rain, kernel, mode="same").astype(np.float32)
    master += rain * 0.30
    master += (np.sin(2 * np.pi * 50 * t) * 0.006 +
               np.sin(2 * np.pi * 100 * t) * 0.002)
    for line in timeline["dialogue"]:
        clip = read_wav(PROD / line["wav"])
        add_at(master, clip, line["start_s"], 0.95)
    # Sheila's entry footsteps.
    for index, contact in enumerate(WALK_SHEILA["contacts"]):
        add_at(master, thump(seed=300 + index),
               6.0 + contact["time_s"], 0.40)
    # Pen/paper ticks in the insert.
    for offset in (7.0, 8.0, 9.0, 10.0):
        add_at(master, thump(0.06, seed=int(offset * 10)),
               offset, 0.10)
    peak = float(np.max(np.abs(master))) if master.size else 0.0
    if peak > 0.92:
        master *= 0.92 / peak
    out = AUDIO / "kitchen-mix.wav"
    with wave.open(str(out), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((np.clip(master, -1, 1) * 32767).astype(
            "<i2").tobytes())
    per_shot = []
    for shot in timeline["shots"]:
        start = int(round(shot["start_s"] * RATE))
        end = int(round(shot["end_s"] * RATE))
        clip = master[start:end]
        path = AUDIO / f"{shot['id']}-mix.wav"
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(RATE)
            handle.writeframes((np.clip(clip, -1, 1) * 32767).astype(
                "<i2").tobytes())
        per_shot.append({"shot": shot["id"],
                         "wav": f"audio/{shot['id']}-mix.wav",
                         "duration_s": round(len(clip) / RATE, 3),
                         "sha256": sha(path)})
    return {"global": "audio/kitchen-mix.wav", "global_sha256": sha(out),
            "per_shot": per_shot, "peak": round(peak, 4)}


def build_project(timeline: dict, variant: str) -> VideoProject:
    scenes = []
    for shot in timeline["shots"]:
        scenes.append(Scene(
            id=shot["id"], duration=shot["duration"],
            layers=[
                Layer(id=f"{shot['id']}-video", kind=LayerKind.VIDEO,
                      duration=shot["duration"],
                      source=f"shots/{variant}/{shot['id']}.mp4",
                      fit=MediaFit.COVER,
                      properties={"width": OUT_W, "height": OUT_H}),
                Layer(id=f"{shot['id']}-audio", kind=LayerKind.AUDIO,
                      duration=shot["duration"],
                      source=f"audio/{shot['id']}-mix.wav",
                      fit=MediaFit.CONTAIN),
            ]))
    return VideoProject(
        title="One Good Day — VP-02",
        canvas=Canvas(width=OUT_W, height=OUT_H, fps=FPS),
        scenes=scenes,
        metadata={"production_id": "vp-02-one-good-day",
                  "source": "LATENT, kitchen scene",
                  "variant": variant,
                  "renderer": "vector-svg + Pillow + FFmpeg",
                  "director": "opencode/mimo-v2.6-flash-free (12-shot plan)",
                  "no_generative_video": True})


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("initial", "corrected"),
                        default="initial")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--only", default="",
                        help="comma-separated shot ids to rerender")
    args = parser.parse_args()
    variant = args.variant
    started = time.time()
    for directory in (SHOTS / variant, BUILD, AUDIO, PROD / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    assets = load_assets()
    timeline = build_timeline(assets)
    (PROD / "timeline.json").write_text(json.dumps(timeline, indent=2) +
                                        "\n", encoding="utf-8")
    if args.preview:
        preview = PROD / "reports" / "preview"
        preview.mkdir(parents=True, exist_ok=True)
        for shot in timeline["shots"]:
            t = min(2.0, shot["duration"] * 0.5)
            if shot["id"] == "s11":
                image = render_insert(t, shot["start_s"] + t, assets, timeline)
            else:
                image = render_standard_frame(shot["id"], t,
                                              shot["start_s"] + t,
                                              assets, timeline)
            image.save(preview / f"{shot['id']}.png")
        print(json.dumps({"preview": "reports/preview",
                          "shots": len(timeline["shots"])}, indent=2))
        return 0
    audio = build_audio(timeline)
    (AUDIO / "mix.json").write_text(json.dumps(audio, indent=2) + "\n",
                                    encoding="utf-8")
    only = {item.strip() for item in args.only.split(",") if item.strip()}
    for shot in timeline["shots"]:
        target = SHOTS / variant / f"{shot['id']}.mp4"
        if only and shot["id"] not in only:
            source = SHOTS / "initial" / f"{shot['id']}.mp4"
            if not source.exists():
                raise SystemExit(f"missing retained shot {source}")
            shutil.copy2(source, target)
            continue
        frames = BUILD / f"{variant}-{shot['id']}"
        frames.mkdir(parents=True, exist_ok=True)
        count = int(round(shot["duration"] * FPS))
        for index in range(count):
            t = index / FPS
            global_t = shot["start_s"] + t
            if shot["id"] == "s11":
                image = render_insert(t, global_t, assets, timeline)
            else:
                image = render_standard_frame(shot["id"], t, global_t,
                                              assets, timeline)
            image.save(frames / f"frame_{index + 1:04d}.png")
        encode(frames, target, count)
        shutil.rmtree(frames)
    project = build_project(timeline, variant)
    (PROD / f"project-{variant}.json").write_text(
        project.model_dump_json(indent=2) + "\n", encoding="utf-8")
    film = PROD / f"film-{variant}.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=PROD)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True,
        check=True)
    record = {
        "schema_version": "vp-02-film/0.1",
        "variant": variant,
        "film": film.name,
        "sha256": sha(film),
        "bytes": film.stat().st_size,
        "duration_s": timeline["duration_s"],
        "resolution": [OUT_W, OUT_H],
        "fps": FPS,
        "shots": len(timeline["shots"]),
        "dialogue_lines": len(timeline["dialogue"]),
        "media_probe": json.loads(probe.stdout),
        "audio": audio,
        "wall_s": round(time.time() - started, 2),
    }
    (PROD / f"film-{variant}.json").write_text(json.dumps(record, indent=2) +
                                               "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("variant", "film", "sha256", "bytes", "duration_s",
                       "shots", "wall_s")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
