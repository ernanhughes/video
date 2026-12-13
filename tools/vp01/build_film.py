"""VP-01 complete corridor film.

Deterministic 2D cutout production using the accepted rig, motion and
compositing mechanisms.  The model director's 11-shot plan is executed; the
renderer resolves each proposal to an existing capability.  No generative
image or video model is used.

Usage:
    python tools/vp01/build_film.py --variant initial
    python tools/vp01/build_film.py --variant corrected
"""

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
from video_harness.vector_motion import (foot_ankle, gait_pose, idle_pose,
                                         merge_pose, simulate_walk)
from video_harness.vector_performance import (mouth_open_from_level,
                                              read_wav_envelope)
from video_runtime.models import (Canvas, Layer, LayerKind, MediaFit, Scene,
                                  VideoProject)
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-01"
ASSETS = PROD / "assets"
CHARS = PROD / "characters"
AUDIO = PROD / "audio"
SHOTS = PROD / "shots"
BUILD = PROD / "build"
FPS = 30
WIDTH = 2560
HEIGHT = 1440
OUT_W = 1280
OUT_H = 720
GROUND = 1124.0
RATE = 44100

# Model director proposal (retained in director/result.json).  Local dialogue
# starts are authored execution parameters, not model claims.
SHOT_PLAN = [
    {"id": "s1", "duration": 5.5, "camera": "wide", "focus": "volker",
     "actors": ["julia", "volker"], "lines": [("d01", 0.9)],
     "action": "stop", "composition": "wide corridor; both enter and stop"},
    {"id": "s2", "duration": 9.5, "camera": "medium", "focus": "julia",
     "actors": ["julia", "volker"], "lines": [("d02", 0.6)],
     "action": "look", "composition": "medium Julia, Volker edge"},
    {"id": "s3", "duration": 8.0, "camera": "two-shot", "focus": "both",
     "actors": ["julia", "volker"], "lines": [("d03", 0.5), ("d04", 2.98)],
     "action": "look", "composition": "balanced two-shot at window"},
    {"id": "s4", "duration": 5.0, "camera": "close", "focus": "volker",
     "actors": ["julia", "volker"], "lines": [("d05", 0.4), ("d06", 2.47)],
     "action": "reaction", "composition": "Volker close, micro-cut to Julia"},
    {"id": "s5", "duration": 12.5, "camera": "medium", "focus": "julia",
     "actors": ["julia", "volker"], "lines": [("d07", 0.3)],
     "action": "none", "composition": "slow push-in on Julia"},
    {"id": "s6", "duration": 4.0, "camera": "close", "focus": "julia",
     "actors": ["julia", "volker"], "lines": [("d08", 0.8)],
     "action": "look", "composition": "tight Julia close"},
    {"id": "s7", "duration": 9.0, "camera": "medium", "focus": "volker",
     "actors": ["julia", "volker"], "lines": [("d09", 0.5), ("d10", 5.89)],
     "action": "turn", "composition": "Volker turns from window"},
    {"id": "s8", "duration": 9.5, "camera": "two-shot", "focus": "both",
     "actors": ["julia", "volker"], "lines": [("d11", 0.6), ("d12", 2.93)],
     "action": "reaction", "composition": "two-shot, wider distance"},
    {"id": "s9", "duration": 7.0, "camera": "medium", "focus": "volker",
     "actors": ["julia", "volker"], "lines": [("d13", 0.5), ("d14", 2.63)],
     "action": "look", "composition": "medium Volker with Julia edge"},
    {"id": "s10", "duration": 6.5, "camera": "close", "focus": "volker",
     "actors": ["julia", "volker"], "lines": [("d15", 0.7)],
     "action": "look", "composition": "close Volker, final instruction"},
    {"id": "s11", "duration": 5.5, "camera": "wide", "focus": "both",
     "actors": ["julia", "volker"], "lines": [],
     "action": "walk", "composition": "Volker exits; Julia remains"},
]

CAMERA = {
    "s1": (1.0, (1280, 720)),
    "s2": (2.10, (1500, 620)),
    "s3": (1.35, (1675, 680)),
    "s4": (3.00, (2030, 600)),
    "s5": (1.80, (1500, 620)),
    "s6": (2.60, (1500, 580)),
    "s7": (1.90, (1850, 640)),
    "s8": (1.45, (1675, 680)),
    "s9": (2.00, (1850, 640)),
    "s10": (3.00, (2030, 590)),
    "s11": (1.0, (1280, 720)),
}

# Body centres in the 2560x1440 stage, not paste-box origins.
POS = {"julia": 1500.0, "volker": 1850.0}
JULIA_SCALE = 0.80 * 2
VOLKER_SCALE = 0.90 * 2
WALK_S1_V = simulate_walk(POS["volker"] - 256 * VOLKER_SCALE - 252.0, 2.8,
                          cycle_s=1.8)
WALK_S1_J = simulate_walk(POS["julia"] - 256 * JULIA_SCALE - 252.0, 2.8,
                          cycle_s=1.8)
WALK_S11_V = simulate_walk(POS["volker"] - 256 * VOLKER_SCALE + 350.0, 3.0,
                           cycle_s=0.8)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_assets() -> dict:
    record = json.loads((ASSETS / "assets.json").read_text(encoding="utf-8"))
    actors = {}
    for item in record["actors"]:
        actors[item["id"]] = {
            **item,
            "rig": ActorRig.model_validate_json(
                (PROD / item["rig"]).read_text(encoding="utf-8")),
            "svg": (PROD / item["svg"]).read_text(encoding="utf-8"),
        }
    env = Image.open(ASSETS / "corridor.png").convert("RGB")
    dialogue = json.loads((AUDIO / "dialogue.json").read_text(
        encoding="utf-8"))["lines"]
    for line in dialogue:
        _duration, envelope = read_wav_envelope(PROD / line["wav"], FPS)
        line["envelope"] = envelope
    return {"actors": actors, "environment": env, "dialogue": dialogue,
            "record": record}


def build_timeline(assets: dict) -> dict:
    starts: dict[str, float] = {}
    shot_starts: dict[str, float] = {}
    cursor = 0.0
    for shot in SHOT_PLAN:
        shot_starts[shot["id"]] = cursor
        for line_id, local in shot["lines"]:
            starts[line_id] = round(cursor + local, 4)
        cursor += shot["duration"]
    total = round(cursor, 3)
    lines = []
    for line in assets["dialogue"]:
        start = starts.get(line["id"])
        if start is None:
            raise SystemExit(f"dialogue line {line['id']} not scheduled")
        lines.append({**line, "start_s": start,
                      "end_s": round(start + line["duration_s"], 4)})
    return {"schema_version": "vp-01-timeline/0.1",
            "fps": FPS, "duration_s": total,
            "shots": [{**shot, "start_s": shot_starts[shot["id"]],
                       "end_s": round(shot_starts[shot["id"]] +
                                      shot["duration"], 4)}
                      for shot in SHOT_PLAN],
            "dialogue": lines}


def active_line(actor: str, global_t: float, timeline: dict) -> dict | None:
    for line in timeline["dialogue"]:
        if (line["speaker"] == actor and
                line["start_s"] <= global_t < line["end_s"]):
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


def walk_state(traj: dict, t: float, walk_s: float,
               gaze: tuple[float, float],
               scale: float) -> tuple[VectorPose, float]:
    if t < walk_s:
        frame = traj["frames"][min(int(t * FPS), len(traj["frames"]) - 1)]
        pose = frame.pose.model_copy(deep=True)
        pose.gaze = [gaze[0], gaze[1]]
        return pose, frame.x + 256 * scale
    last = traj["frames"][-1]
    settle = min(1.0, (t - walk_s) / 0.35)
    idle = idle_pose(t, gaze=gaze)
    return merge_pose(last.pose, idle, settle), last.x + 256 * scale


def julia_base(t: float, gaze=(2.0, 0.5)) -> VectorPose:
    pose = idle_pose(t, gaze=gaze)
    pose.rotations.update({
        "head-joint": 2.0,
        "torso-joint": 0.5,
        "arm-left-upper": 4.0,
        "arm-left-fore": 10.0,
        "arm-right-upper": -2.0,
    })
    pose.expression = "neutral"
    return pose


def volker_base(t: float, gaze=(-2.0, 0.5)) -> VectorPose:
    pose = idle_pose(t, gaze=gaze)
    pose.rotations.update({
        "head-joint": -2.0,
        "torso-joint": -0.5,
        "arm-left-upper": 1.0,
        "arm-right-upper": -1.0,
    })
    pose.expression = "neutral"
    return pose


def performance(actor: str, shot: str, t: float, global_t: float,
                assets: dict, timeline: dict) -> tuple[VectorPose, float]:
    """Return posed actor and stage x (2560 coordinates)."""
    line = active_line(actor, global_t, timeline)
    mouth = mouth_for(line, global_t)
    if actor == "julia":
        gaze = (2.0, 0.5)
        pose = julia_base(t, gaze=gaze)
        x = POS["julia"]
        if shot == "s1":
            pose, x = walk_state(WALK_S1_J, t, 2.8, (2.0, 0.5),
                                 JULIA_SCALE)
            if t >= 2.8:
                pose = apply_recipe(pose, "guarded_listening", weight=0.35,
                                    gaze=(2.0, 0.5))
        elif shot == "s2":
            pose = apply_recipe(pose, "attentive_listening", weight=0.55,
                                gaze=(2.0, 0.5))
            if 1.8 <= t <= 6.8:
                lift = math.sin(math.pi * (t - 1.8) / 5.0)
                pose.rotations["arm-right-upper"] = -6.0 - 16.0 * lift
                pose.rotations["arm-right-fore"] = -10.0 - 12.0 * lift
                pose.rotations["head-joint"] = 2.0 + 1.5 * math.sin(t * 2.2)
        elif shot == "s3":
            pose = apply_recipe(pose, "attentive_listening", weight=0.55,
                                gaze=(2.0, 0.5))
            if 3.0 <= t <= 6.4:
                lift = math.sin(math.pi * (t - 3.0) / 3.4)
                pose.rotations["arm-right-upper"] = -4.0 - 18.0 * lift
                pose.rotations["arm-right-fore"] = -8.0 - 10.0 * lift
        elif shot == "s4":
            if t < 2.35:
                pose = apply_recipe(pose, "concern", weight=0.65,
                                    gaze=(-2.0, 0.5))
                pose.rotations["head-joint"] = 3.0
            else:
                pose = apply_recipe(pose, "concern", weight=0.9,
                                    gaze=(-2.0, 0.5))
                pose.rotations["head-joint"] = 2.0
                pose.rotations["arm-left-upper"] = 8.0
                pose.rotations["arm-left-fore"] = 18.0
        elif shot == "s5":
            pose = apply_recipe(pose, "concern", weight=0.75,
                                gaze=(1.2, 0.8))
            pose.rotations["head-joint"] = 3.0
            if 2.0 <= t <= 5.0:
                lift = math.sin(math.pi * (t - 2.0) / 3.0)
                pose.rotations["arm-right-upper"] = -5.0 - 18.0 * lift
                pose.rotations["arm-right-fore"] = -8.0 - 12.0 * lift
            if 6.0 <= t <= 9.0:
                pose.rotations["head-joint"] = 4.5
                pose.gaze = [0.5, 0.8]
        elif shot == "s6":
            pose = apply_recipe(pose, "concern", weight=1.0,
                                gaze=(1.8, 0.4))
            pose.rotations["head-joint"] = 3.5
            pose.rotations["torso-joint"] = 1.0
        elif shot == "s7":
            pose = apply_recipe(pose, "guarded_listening", weight=0.65,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 2.0
        elif shot == "s8":
            pose = apply_recipe(pose, "guarded_listening", weight=0.75,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 4.0
            pose.rotations["torso-joint"] = 2.0
            if t > 2.0:
                pose = apply_recipe(pose, "concern", weight=0.7,
                                    gaze=(2.0, 0.5))
        elif shot == "s9":
            pose = apply_recipe(pose, "concern", weight=0.9,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 3.0
        elif shot == "s10":
            pose = apply_recipe(pose, "concern", weight=0.8,
                                gaze=(2.0, 0.5))
            pose.rotations["head-joint"] = 2.0
        elif shot == "s11":
            if t < 3.0:
                pose = apply_recipe(pose, "concern", weight=0.8,
                                    gaze=(2.0, 0.5))
                pose.rotations["head-joint"] = 2.0
            else:
                pose = apply_recipe(pose, "concern", weight=1.0,
                                    gaze=(2.0, 0.3))
                pose.rotations["head-joint"] = 7.0
                pose.rotations["torso-joint"] = 2.0
        if mouth > 0:
            pose.expression = "speaking"
            pose.mouth_open = mouth
        return pose, x

    # Volker
    gaze = (-2.0, 0.5)
    pose = volker_base(t, gaze=gaze)
    x = POS["volker"]
    if shot == "s1":
        pose, x = walk_state(WALK_S1_V, t, 2.8, (-2.0, 0.5),
                             VOLKER_SCALE)
        if t >= 2.8:
            pose = apply_recipe(pose, "attentive_listening", weight=0.35,
                                gaze=(-2.0, 0.5))
    elif shot == "s2":
        pose = apply_recipe(pose, "attentive_listening", weight=0.55,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.0
    elif shot == "s3":
        pose = apply_recipe(pose, "attentive_listening", weight=0.55,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.0
        if 0.4 <= t <= 2.1:
            pose.rotations["head-joint"] = -4.5
    elif shot == "s4":
        pose = apply_recipe(pose, "discovery", weight=0.28,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.0
    elif shot == "s5":
        pose = apply_recipe(pose, "attentive_listening", weight=0.55,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -3.5
    elif shot == "s6":
        pose = apply_recipe(pose, "attentive_listening", weight=0.45,
                            gaze=(-2.0, 0.5))
    elif shot == "s7":
        # Turn from window (right) to Julia (left).
        turn = min(1.0, max(0.0, (t - 0.8) / 1.2))
        ease = turn * turn * (3 - 2 * turn)
        pose.rotations["head-joint"] = -9.0 + 13.0 * ease
        pose.rotations["torso-joint"] = -4.0 + 6.0 * ease
        pose.rotations["leg-left-thigh"] = 2.0 * ease
        pose.rotations["leg-right-thigh"] = -2.0 * ease
        pose.rotations["foot-left"] = -2.0 * ease
        pose.rotations["foot-right"] = 2.0 * ease
        pose.gaze = [2.0 - 4.0 * ease, 0.5]
        pose.expression = "neutral"
    elif shot == "s8":
        pose = apply_recipe(pose, "attentive_listening", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -1.0
        if t > 2.5:
            pose.rotations["head-joint"] = 2.0
            pose.rotations["torso-joint"] = 1.0
    elif shot == "s9":
        pose = apply_recipe(pose, "attentive_listening", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = -1.5
        if t > 2.4:
            pose.rotations["head-joint"] = 1.0
    elif shot == "s10":
        pose = apply_recipe(pose, "concern", weight=0.45,
                            gaze=(-2.0, 0.5))
        pose.rotations["head-joint"] = 1.5
        pose.expression = "tense"
    elif shot == "s11":
        pose, x = walk_state(WALK_S11_V, t, 3.0, (2.0, 0.5),
                             VOLKER_SCALE)
        pose.rotations["head-joint"] = 4.0
    if mouth > 0:
        pose.expression = "speaking"
        pose.mouth_open = mouth
    return pose, x


def render_actor(actor: dict, pose: VectorPose, dest: Path) -> Image.Image:
    posed = evaluate_pose(actor["svg"], actor["rig"], pose)
    scale = actor["scale"] * 2
    target = (round(512 * scale), round(512 * scale))
    svg_path = dest.with_suffix(".svg")
    write_svg_text(svg_path, posed)
    last_error = None
    for _attempt in range(3):
        try:
            png = render_svg(svg_path, dest, size=target, timeout_s=60.0)
            return Image.open(png).convert("RGBA")
        except Exception as exc:  # rsvg-convert occasionally stalls on Windows
            last_error = exc
    raise SystemExit(f"actor render failed: {last_error}")


def shadow_layer(actor: dict, pose: VectorPose, x: float,
                 support: str | None = None) -> Image.Image:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    left = foot_ankle("left", pose.rotations)
    right = foot_ankle("right", pose.rotations)
    if support == "left":
        local_center = left[0]
    elif support == "right":
        local_center = right[0]
    else:
        local_center = (left[0] + right[0]) / 2.0
    scale = actor["scale"] * 2
    cx = x + (local_center - 256.0) * scale
    cy = GROUND - 6
    rx = 138 * scale
    ry = 20 * scale
    draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry),
                 fill=(0, 0, 0, 110))
    return layer.filter(ImageFilter.GaussianBlur(16))


def walk_support(actor_id: str, shot: str, t: float) -> str | None:
    if shot == "s1" and t < 2.8:
        traj = WALK_S1_J if actor_id == "julia" else WALK_S1_V
        frame = traj["frames"][min(int(t * FPS), len(traj["frames"]) - 1)]
        return frame.stance
    if shot == "s11" and actor_id == "volker" and t < 3.0:
        frame = WALK_S11_V["frames"][min(int(t * FPS),
                                        len(WALK_S11_V["frames"]) - 1)]
        return frame.stance
    return None


def camera_for(shot: str, t: float) -> tuple[float, tuple[float, float]]:
    zoom, center = CAMERA[shot]
    if shot == "s4":
        if t >= 2.35:
            return 2.35, (1500, 600)
    if shot == "s5":
        progress = min(1.0, max(0.0, t / 12.5))
        return 1.80 + 0.55 * progress, (1500, 620)
    if shot == "s11":
        if t >= 3.2:
            return 2.20, (1500, 600)
    return zoom, center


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


def render_frame(shot: str, t: float, global_t: float, assets: dict,
                 timeline: dict) -> Image.Image:
    frame = assets["environment"].copy()
    actors = []
    for actor_id in ("julia", "volker"):
        if shot == "s11" and actor_id == "volker" and t >= 3.2:
            continue
        pose, x = performance(actor_id, shot, t, global_t, assets, timeline)
        actors.append((actor_id, pose, x))
    for actor_id, pose, x in actors:
        support = walk_support(actor_id, shot, t)
        frame = Image.alpha_composite(
            frame.convert("RGBA"),
            shadow_layer(assets["actors"][actor_id], pose, x,
                         support)).convert("RGB")
    for actor_id, pose, x in actors:
        actor = assets["actors"][actor_id]
        image = render_actor(actor, pose, BUILD / f"{actor_id}-frame.png")
        scale = actor["scale"] * 2
        paste_y = GROUND - 470 * scale
        paste_x = x - 256 * scale
        frame.paste(image, (round(paste_x), round(paste_y)), image)
    zoom, center = camera_for(shot, t)
    return crop_stage(frame, zoom, center)


def encode_shot(frames: Path, out: Path, count: int) -> None:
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
    if width != 2:
        raise SystemExit(f"{path} is not 16-bit PCM")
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
    if start < 0:
        clip = clip[-start:]
        start = 0
    end = min(len(master), start + len(clip))
    if end > start:
        master[start:end] += clip[:end - start] * gain


def thump(duration: float = 0.14, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    envelope = np.exp(-t * 28)
    body = np.sin(2 * math.pi * 68 * t) * envelope * 0.65
    click = rng.normal(0, 1, n) * np.exp(-t * 100) * 0.10
    return (body + click).astype(np.float32)


def build_audio(timeline: dict, assets: dict) -> dict:
    total = int(round(timeline["duration_s"] * RATE))
    master = np.zeros(total, dtype=np.float32)
    rng = np.random.default_rng(71)
    # Corridor room tone: low hum plus filtered air.
    t = np.arange(total) / RATE
    hum = (np.sin(2 * math.pi * 53 * t) * 0.008 +
           np.sin(2 * math.pi * 106 * t) * 0.003)
    air = rng.normal(0, 0.012, total).astype(np.float32)
    kernel = np.ones(400) / 400
    air = np.convolve(air, kernel, mode="same").astype(np.float32)
    master += hum.astype(np.float32) + air * 0.30
    # Dialogue.
    for line in timeline["dialogue"]:
        clip = read_wav(PROD / line["wav"])
        add_at(master, clip, line["start_s"], 0.95)
    # Footsteps from contact-constrained walks.
    shot_starts = {shot["id"]: shot["start_s"] for shot in timeline["shots"]}
    for traj, offset in ((WALK_S1_V, shot_starts["s1"]),
                         (WALK_S1_J, shot_starts["s1"]),
                         (WALK_S11_V, shot_starts["s11"])):
        for index, contact in enumerate(traj["contacts"]):
            add_at(master, thump(seed=100 + index),
                   offset + contact["time_s"], 0.42)
    # Soft window/room accent at each cut.
    for shot in timeline["shots"]:
        add_at(master, thump(0.08, seed=300 + int(shot["start_s"])),
               shot["start_s"] + 0.01, 0.10)
    peak = float(np.max(np.abs(master))) if master.size else 0.0
    if peak > 0.92:
        master *= 0.92 / peak
    AUDIO.mkdir(parents=True, exist_ok=True)
    global_path = AUDIO / "corridor-mix.wav"
    with wave.open(str(global_path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((np.clip(master, -1, 1) * 32767).astype("<i2").tobytes())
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
            handle.writeframes((np.clip(clip, -1, 1) * 32767).astype("<i2").tobytes())
        per_shot.append({"shot": shot["id"], "wav": f"audio/{shot['id']}-mix.wav",
                         "duration_s": round(len(clip) / RATE, 3),
                         "sha256": sha(path)})
    return {"global": "audio/corridor-mix.wav", "global_sha256": sha(global_path),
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
                      source=f"audio/{shot['id']}-mix.wav", fit=MediaFit.CONTAIN),
            ],
            metadata={"camera": shot["camera"], "focus": shot["focus"],
                      "composition": shot["composition"]}))
    return VideoProject(
        title="The Corridor — VP-01",
        canvas=Canvas(width=OUT_W, height=OUT_H, fps=FPS),
        scenes=scenes,
        metadata={"production_id": "vp-01-corridor",
                  "source": "Techno Prophet ch.08 corridor",
                  "variant": variant,
                  "renderer": "vector-svg + Pillow + FFmpeg",
                  "director": "opencode/mimo-v2.6-flash-free (11-shot plan)",
                  "no_generative_video": True})


def build_contact_sheet(film: Path, timeline: dict) -> dict:
    stills = PROD / "reports" / "stills"
    stills.mkdir(parents=True, exist_ok=True)
    picks = [(shot["id"], shot["start_s"] + min(1.5, shot["duration"] * 0.5))
             for shot in timeline["shots"]]
    sheet = Image.new("RGB", (4 * 330, 3 * 220 + 50), (15, 20, 27))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("arial.ttf", 17)
    small = ImageFont.truetype("arial.ttf", 13)
    draw.text((14, 12), "VP-01 The Corridor — shot stills", fill=(232, 238, 244),
              font=font)
    for index, (shot_id, seconds) in enumerate(picks):
        path = stills / f"{shot_id}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i", str(film),
                        "-frames:v", "1", str(path), "-loglevel", "error"],
                       check=True)
        image = Image.open(path).convert("RGB").resize((310, 174),
                                                       Image.LANCZOS)
        x = 10 + (index % 4) * 330
        y = 48 + (index // 4) * 220
        sheet.paste(image, (x, y))
        draw.text((x, y + 178), f"{shot_id}  {seconds:.1f}s",
                  fill=(180, 196, 208), font=small)
    sheet_path = PROD / "reports" / "contact-sheet.png"
    sheet.save(sheet_path)
    return {"path": "reports/contact-sheet.png", "sha256": sha(sheet_path),
            "stills": len(picks)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", choices=("initial", "corrected", "rebuild"),
                        default="initial")
    parser.add_argument("--preview", action="store_true",
                        help="render one still per shot and stop")
    parser.add_argument("--only", default="",
                        help="comma-separated shot ids to rerender")
    args = parser.parse_args()
    variant = args.variant
    started = time.time()
    for directory in (SHOTS, BUILD, PROD / "reports", AUDIO):
        directory.mkdir(parents=True, exist_ok=True)
    assets = load_assets()
    timeline = build_timeline(assets)
    (PROD / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n",
                                        encoding="utf-8")
    if args.preview:
        preview = PROD / "reports" / "preview"
        preview.mkdir(parents=True, exist_ok=True)
        for shot in timeline["shots"]:
            t = min(2.0, shot["duration"] * 0.5)
            render_frame(shot["id"], t, shot["start_s"] + t, assets,
                         timeline).save(preview / f"{shot['id']}.png")
        print(json.dumps({"preview": "reports/preview", "shots": len(
            timeline["shots"])}, indent=2))
        return 0
    audio = build_audio(timeline, assets)
    (PROD / "audio" / "mix.json").write_text(json.dumps(audio, indent=2) + "\n",
                                             encoding="utf-8")
    if args.only:
        rerender = {item.strip() for item in args.only.split(",")
                    if item.strip()}
    elif variant == "corrected":
        rerender = {"s1", "s4", "s10", "s11"}
    else:
        rerender = {shot["id"] for shot in timeline["shots"]}
    out_shots = SHOTS / variant
    out_shots.mkdir(parents=True, exist_ok=True)
    for shot in timeline["shots"]:
        target = out_shots / f"{shot['id']}.mp4"
        if shot["id"] not in rerender:
            source = SHOTS / variant / f"{shot['id']}.mp4"
            if not source.exists():
                source = SHOTS / "initial" / f"{shot['id']}.mp4"
            if not source.exists():
                raise SystemExit(f"missing retained shot {source}")
            if source.resolve() != target.resolve():
                shutil.copy2(source, target)
            continue
        frames = BUILD / f"{variant}-{shot['id']}"
        frames.mkdir(parents=True, exist_ok=True)
        count = int(round(shot["duration"] * FPS))
        for index in range(count):
            t = index / FPS
            global_t = shot["start_s"] + t
            render_frame(shot["id"], t, global_t, assets, timeline).save(
                frames / f"frame_{index + 1:04d}.png")
        encode_shot(frames, target, count)
        shutil.rmtree(frames)
    project = build_project(timeline, variant)
    project_path = PROD / f"project-{variant}.json"
    project_path.write_text(project.model_dump_json(indent=2) + "\n",
                            encoding="utf-8")
    film = PROD / f"film-{variant}.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=PROD)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True, check=True)
    probe_payload = json.loads(probe.stdout)
    record = {
        "schema_version": "vp-01-film/0.1",
        "variant": variant,
        "film": film.name,
        "sha256": sha(film),
        "bytes": film.stat().st_size,
        "duration_s": timeline["duration_s"],
        "resolution": [OUT_W, OUT_H],
        "fps": FPS,
        "shots": len(timeline["shots"]),
        "dialogue_lines": len(timeline["dialogue"]),
        "media_probe": probe_payload,
        "audio": audio,
        "wall_s": round(time.time() - started, 2),
    }
    (PROD / f"film-{variant}.json").write_text(json.dumps(record, indent=2) +
                                               "\n", encoding="utf-8")
    sheet = build_contact_sheet(film, timeline)
    record["contact_sheet"] = sheet
    (PROD / f"film-{variant}.json").write_text(json.dumps(record, indent=2) +
                                               "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("variant", "film", "sha256", "bytes", "duration_s",
                       "shots", "wall_s", "contact_sheet")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
