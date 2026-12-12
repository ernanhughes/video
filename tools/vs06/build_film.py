"""VS-06: deterministic 30-second Awakening vector production.

Builds the seven-shot film from the frozen narrative, the accepted VS-05 rig,
the derived Theo rig, the persistent lab, the terminal state revisions and the
retained dialogue WAVs. The director model is not required for this baseline.
"""

from __future__ import annotations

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

from video_harness.performance_recipes import apply_recipe, recipe_manifest
from video_harness.vector import render_svg, sha256_text, write_svg_text
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose
from video_harness.vector_ik import IKResult, solve_two_link
from video_harness.vector_motion import (gait_pose, idle_pose, merge_pose,
                                         simulate_walk)
from video_harness.vector_performance import (contact_satisfied,
                                              mouth_open_from_level,
                                              read_wav_envelope)
from video_runtime.cinematic import WorldState
from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-vector-v1"
ASSETS = PROD / "assets"
SHOTS = PROD / "shots"
AUDIO = ASSETS / "audio"
FRAMES = PROD / "build" / "frames"
STILLS = PROD / "reports" / "stills"
FPS = 30
WIDTH = 1280
HEIGHT = 720
GROUND = 562.0
MAYA_SCALE = 0.82
THEO_SCALE = 0.78
MAYA_START_X = 735.0
THEO_DOOR_X = 105.0
TERM_X = 970.0
TERM_SCALE = 0.60
TERM_Y = GROUND - 512 * TERM_SCALE
TERM_SCREEN_WORLD = (TERM_X + TERM_SCALE * 176,
                     TERM_Y + TERM_SCALE * 235)
MAYA_PASTE_Y = GROUND - 470 * MAYA_SCALE
THEO_PASTE_Y = GROUND - 470 * THEO_SCALE
CONTACT_TOLERANCE = 2.0

SHOT_SPECS = [
    {"id": "s1", "duration": 3.0, "name": "Establish laboratory",
     "camera": "wide static", "zoom": 1.0, "center": (640, 360)},
    {"id": "s2", "duration": 4.0, "name": "Second engineer enters",
     "camera": "wide static", "zoom": 1.0, "center": (640, 360)},
    {"id": "s3", "duration": 4.0, "name": "Approach the terminal",
     "camera": "medium-wide static", "zoom": 1.06, "center": (660, 360)},
    {"id": "s4", "duration": 8.0, "name": "Dialogue exchange",
     "camera": "medium two-shot", "zoom": 1.32, "center": (740, 350)},
    {"id": "s5", "duration": 3.0, "name": "Unexpected response",
     "camera": "terminal insert", "zoom": 1.0, "center": (640, 360)},
    {"id": "s6", "duration": 4.0, "name": "Contrasting reactions",
     "camera": "reaction two-shot", "zoom": 1.18, "center": (760, 350)},
    {"id": "s7", "duration": 4.0, "name": "Revelation",
     "camera": "push-in on terminal", "zoom": 1.20, "center": (760, 350)},
]

DIALOGUE = [
    {"id": "line-maya-1", "shot": "s4", "start": 0.5, "speaker": "maya",
     "text": "The terminal started updating itself.", "asset": "s4-maya-0.wav",
     "voice": "Microsoft Zira Desktop"},
    {"id": "line-theo-2", "shot": "s4", "start": 3.2, "speaker": "theo",
     "text": "Nothing is scheduled. Show me.", "asset": "s4-theo-1.wav",
     "voice": "Microsoft David Desktop"},
    {"id": "line-maya-3", "shot": "s4", "start": 6.15, "speaker": "maya",
     "text": "There is no log.", "asset": "s4-maya-2.wav",
     "voice": "Microsoft Zira Desktop"},
    {"id": "line-theo-4", "shot": "s6", "start": 0.7, "speaker": "theo",
     "text": "Step back from the desk.", "asset": "s6-theo-3.wav",
     "voice": "Microsoft David Desktop"},
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(name: str) -> str:
    return (ASSETS / name).read_text(encoding="utf-8")


def pose_with_contact(base: VectorPose, result: IKResult,
                      weight: float) -> VectorPose:
    pose = base.model_copy(deep=True)
    pose.rotations["arm-right-upper"] = (result.upper_angle_deg or 0.0) * weight
    pose.rotations["arm-right-fore"] = (result.lower_angle_deg or 0.0) * weight
    if weight >= 0.5:
        pose.expression = "concerned"
    return pose


def crop_frame(image: Image.Image, zoom: float,
               center: tuple[float, float]) -> Image.Image:
    zoom = max(1.0, zoom)
    width = max(1, int(round(WIDTH / zoom)))
    height = max(1, int(round(HEIGHT / zoom)))
    x = int(round(center[0] - width / 2))
    y = int(round(center[1] - height / 2))
    x = max(0, min(WIDTH - width, x))
    y = max(0, min(HEIGHT - height, y))
    return image.crop((x, y, x + width, y + height)).resize(
        (WIDTH, HEIGHT), Image.LANCZOS)


def load_actor(name: str) -> tuple[ActorRig, str, float, float]:
    rig_dir = ASSETS / "characters"
    rig = ActorRig.model_validate_json(
        (rig_dir / f"{name}-rig.json").read_text(encoding="utf-8"))
    svg = (rig_dir / f"{name}-rig.svg").read_text(encoding="utf-8")
    if name == "maya":
        return rig, svg, MAYA_SCALE, MAYA_PASTE_Y
    return rig, svg, THEO_SCALE, THEO_PASTE_Y


def render_actor(rig: ActorRig, svg: str, pose: VectorPose,
                 scale: float, dest: Path) -> Image.Image:
    posed = evaluate_pose(svg, rig, pose)
    svg_path = dest.with_suffix(".svg")
    write_svg_text(svg_path, posed)
    png = render_svg(svg_path, dest, size=(512, 512))
    image = Image.open(png).convert("RGBA")
    if scale != 1.0:
        image = image.resize((round(512 * scale), round(512 * scale)),
                             Image.LANCZOS)
    return image


def compose(environment: Image.Image, terminals: dict[str, Image.Image],
            terminal_state: str, actors: list[tuple[Image.Image, float, float]],
            zoom: float = 1.0, center: tuple[float, float] = (640, 360)
            ) -> Image.Image:
    frame = environment.copy()
    terminal = terminals[terminal_state].resize(
        (round(512 * TERM_SCALE), round(512 * TERM_SCALE)), Image.LANCZOS)
    frame.paste(terminal, (round(TERM_X), round(TERM_Y)), terminal)
    for actor, x, paste_y in actors:
        frame.paste(actor, (round(x), round(paste_y)), actor)
    return crop_frame(frame, zoom, center)


def mix_wav(path: Path, samples: np.ndarray, rate: int = 44100) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(samples))) if samples.size else 0.0
    if peak > 0.9:
        samples = samples * (0.9 / peak)
    pcm = np.clip(samples, -1.0, 1.0)
    pcm = (pcm * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(pcm.tobytes())


def read_wav_float(path: Path, rate: int = 44100) -> np.ndarray:
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        source_rate = handle.getframerate()
        frames = handle.getnframes()
        raw = handle.readframes(frames)
    if width != 2:
        raise ValueError(f"{path} is not 16-bit PCM")
    values = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        values = values.reshape(-1, channels).mean(axis=1)
    if source_rate != rate:
        target = np.linspace(0, len(values) / source_rate, int(len(values) * rate / source_rate), endpoint=False)
        values = np.interp(target, np.linspace(0, len(values) / source_rate, len(values), endpoint=False), values)
    return values.astype(np.float32)


def add_at(master: np.ndarray, clip: np.ndarray, start_s: float,
           gain: float = 1.0) -> None:
    start = int(start_s * 44100)
    if start < 0:
        clip = clip[-start:]
        start = 0
    end = min(len(master), start + len(clip))
    if end <= start:
        return
    master[start:end] += clip[:end - start] * gain


def thump(duration: float = 0.16, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * 44100)
    t = np.arange(n) / 44100
    envelope = np.exp(-t * 24)
    body = np.sin(2 * math.pi * 72 * t) * envelope * 0.8
    click = rng.normal(0, 1, n) * np.exp(-t * 90) * 0.15
    return (body + click).astype(np.float32)


def beep(freq: float = 880, duration: float = 0.22, seed: int = 2) -> np.ndarray:
    n = int(duration * 44100)
    t = np.arange(n) / 44100
    return (np.sin(2 * math.pi * freq * t) * np.exp(-t * 10) * 0.25).astype(np.float32)


def door_slide(duration: float = 0.9, seed: int = 3) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration * 44100)
    t = np.arange(n) / 44100
    noise = rng.normal(0, 1, n)
    kernel = np.ones(80) / 80
    noise = np.convolve(noise, kernel, mode="same")
    envelope = np.sin(np.pi * np.minimum(1.0, t / duration)) ** 1.5
    rumble = np.sin(2 * math.pi * 52 * t) * envelope * 0.22
    return (noise * envelope * 0.18 + rumble).astype(np.float32)


def build_audio(dialogue_events: list[dict], walk_traces: dict[str, dict],
                still_events: list[dict]) -> dict:
    rate = 44100
    rng = np.random.default_rng(42)
    ambience_base = rng.normal(0, 0.02, rate)
    kernel = np.ones(300) / 300
    ambience_base = np.convolve(ambience_base, kernel, mode="same").astype(np.float32)
    scenes: list[dict] = []
    for index, spec in enumerate(SHOT_SPECS):
        duration = spec["duration"]
        n = int(duration * rate)
        t = np.arange(n) / rate
        master = np.zeros(n, dtype=np.float32)
        ambience = (np.sin(2 * math.pi * 55 * t) * 0.012
                    + np.sin(2 * math.pi * 110 * t) * 0.004)
        master += ambience
        master += np.resize(ambience_base, n) * 0.25
        events: list[dict] = []
        if spec["id"] == "s2":
            add_at(master, door_slide(), 0.02, 0.8)
            events.append({"kind": "door", "start": 0.02, "duration": 0.9,
                           "source": "procedural door slide"})
        if spec["id"] in ("s2", "s3"):
            walk = walk_traces.get(spec["id"])
            if walk:
                for contact in walk["contacts"]:
                    add_at(master, thump(seed=100 + contact["frame"]),
                           contact["time_s"], 0.55)
                    events.append({"kind": "footstep",
                                   "start": contact["time_s"],
                                   "source": "procedural heel contact",
                                   "contact": contact})
        if spec["id"] == "s1":
            add_at(master, beep(660, 0.25), 2.2, 0.6)
            events.append({"kind": "terminal-beep", "start": 2.2,
                           "source": "procedural terminal state tone"})
        if spec["id"] == "s5":
            add_at(master, beep(520, 0.24), 0.8, 0.7)
            add_at(master, beep(780, 0.2), 1.9, 0.35)
            events.append({"kind": "terminal-beep", "start": 0.8,
                           "source": "procedural terminal state tone"})
        if spec["id"] == "s6":
            for step, at in enumerate((0.15, 0.45, 0.75)):
                add_at(master, thump(seed=200 + step), at, 0.45)
                events.append({"kind": "retreat-step", "start": at,
                               "source": "procedural boot step"})
        if spec["id"] == "s7":
            add_at(master, beep(392, 0.35), 0.6, 0.3)
            events.append({"kind": "terminal-pulse", "start": 0.6,
                           "source": "procedural system pulse"})
        for event in dialogue_events:
            if event["shot"] == spec["id"]:
                clip = read_wav_float(AUDIO / event["asset"], rate)
                add_at(master, clip, event["start"], 0.95)
                events.append({"kind": "dialogue", "start": event["start"],
                               "duration": event["duration"],
                               "speaker": event["speaker"],
                               "text": event["text"],
                               "source": event["asset"],
                               "voice": event["voice"]})
        mix_wav(AUDIO / f"scene-{index + 1}-mix.wav", master)
        scenes.append({
            "shot": spec["id"], "duration": duration,
            "path": f"assets/audio/scene-{index + 1}-mix.wav",
            "sha256": sha(AUDIO / f"scene-{index + 1}-mix.wav"),
            "events": events,
            "peak": round(float(np.max(np.abs(master))) if len(master) else 0.0, 4),
        })
    return {"scenes": scenes, "sample_rate": rate}


def camera_state(spec: dict, t: float) -> tuple[float, tuple[float, float]]:
    if spec["id"] == "s7":
        progress = min(1.0, t / max(0.001, spec["duration"]))
        zoom = 1.0 + (spec["zoom"] - 1.0) * (progress ** 1.4)
        return zoom, spec["center"]
    return spec["zoom"], spec["center"]


def terminal_state_for(shot: str, t: float) -> str:
    if shot == "s1":
        return "idle" if t < 2.2 else "self-updating"
    if shot in ("s2", "s3", "s4"):
        return "self-updating"
    if shot == "s5":
        return "self-updating" if t < 0.8 else "pattern-b"
    return "pattern-b"


def main() -> int:
    started = time.time()
    trace_raw = PROD / "build" / "trace.jsonl"
    if trace_raw.exists():
        trace_raw.unlink()
    for directory in (SHOTS, AUDIO, FRAMES, STILLS, PROD / "reports"):
        directory.mkdir(parents=True, exist_ok=True)
    maya_rig, maya_svg, maya_scale, maya_y = load_actor("maya")
    theo_rig, theo_svg, theo_scale, theo_y = load_actor("theo")
    env = Image.open(ASSETS / "environment-lab.png").convert("RGB")
    terminals = {
        name: Image.open(ASSETS / "terminal" / f"terminal-{name}.png").convert("RGBA")
        for name in ("idle", "self-updating", "pattern-b")
    }
    terminal_large = {
        name: Image.open(ASSETS / "terminal" / f"terminal-{name}-large.png").convert("RGBA")
        for name in ("idle", "self-updating", "pattern-b")
    }
    dialogue_events: list[dict] = []
    envelopes: dict[str, list[float]] = {}
    for line in DIALOGUE:
        duration, envelope = read_wav_envelope(AUDIO / line["asset"], FPS)
        line = {**line, "duration": duration}
        dialogue_events.append(line)
        envelopes[line["id"]] = envelope

    # Walk segments: entrance, then approach. The second begins at the exact
    # final position of the first, preserving world continuity across cuts.
    walk_s2 = simulate_walk(THEO_DOOR_X, 2.8, cycle_s=2.4)
    walk_s3 = simulate_walk(walk_s2["final_x"], 2.0, cycle_s=2.4)
    theo_dialogue_x = walk_s3["final_x"]
    maya_x = MAYA_START_X
    contact_x_world = TERM_SCREEN_WORLD[0]
    contact_y_world = 382.0
    contact_target_local = (
        (contact_x_world - maya_x) / maya_scale,
        (contact_y_world - maya_y) / maya_scale,
    )
    contact_result = solve_two_link(
        (316.0, 192.0), contact_target_local, 67.05, 63.15, elbow_up=True,
        rest_upper_deg=72.65, rest_lower_relative_deg=6.35,
        upper_limits=(-120, 95), lower_limits=(-145, 0),
        tolerance=CONTACT_TOLERANCE)
    if not contact_result.reachable:
        raise SystemExit(f"Maya contact target unreachable: {contact_result}")

    reach_trace: list[dict] = []
    speech_trace: list[dict] = []
    performance_counts: dict[str, int] = {}
    terminal_changes: list[dict] = []
    still_specs: list[dict] = []

    for shot_index, spec in enumerate(SHOT_SPECS):
        shot = spec["id"]
        duration = spec["duration"]
        frames_dir = FRAMES / shot
        frames_dir.mkdir(parents=True, exist_ok=True)
        for index in range(int(round(duration * FPS))):
            t = index / FPS
            terminal_state = terminal_state_for(shot, t)
            actors: list[tuple[Image.Image, float, float]] = []
            actor_states: dict[str, dict] = {}
            if shot == "s5":
                # Terminal insert: a separate 2D close composition, not a 3D
                # camera rotation. The source terminal is rendered large.
                # Insert plate: a controlled close composition, not a 3D
                # camera. Give the terminal a desk, glow and vignette so it
                # is not floating in a void.
                background = Image.new("RGB", (WIDTH, HEIGHT), (8, 13, 20))
                draw = ImageDraw.Draw(background)
                for y in range(HEIGHT):
                    shade = int(13 + 14 * (y / HEIGHT))
                    draw.line((0, y, WIDTH, y), fill=(8, shade, shade + 5))
                draw.rectangle((0, 610, WIDTH, 720), fill=(13, 20, 28))
                draw.line((0, 610, WIDTH, 610), fill=(42, 62, 76), width=3)
                for x in range(100, WIDTH, 180):
                    draw.line((x, 92, x, 540), fill=(18, 31, 43), width=2)
                glow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
                glow_draw = ImageDraw.Draw(glow)
                glow_draw.ellipse((240, 90, 1040, 670), fill=(45, 212, 191, 22))
                background = Image.alpha_composite(
                    background.convert("RGBA"), glow).convert("RGB")
                terminal = terminal_large[terminal_state].resize(
                    (720, 720), Image.LANCZOS)
                background.paste(terminal, (280, 0), terminal)
                frame = background
                terminal_changes_marker = terminal_state
                if t >= 0.8 and not any(item["shot"] == "s5"
                                        for item in terminal_changes):
                    terminal_changes.append({
                        "shot": "s5", "frame": index, "time_s": 0.8,
                        "from": "self-updating", "to": "pattern-b",
                        "cause": "autonomous"})
            else:
                maya_pose = idle_pose(t, gaze=(2.2, 1.0))
                maya_x_now = maya_x
                theo_pose = idle_pose(t, gaze=(2.2, 1.0))
                theo_x_now = theo_dialogue_x if shot in ("s4", "s5", "s6", "s7") else walk_s2["final_x"]
                contact = False
                blend = 0.0
                if shot == "s1":
                    if 0.5 <= t <= 1.7:
                        ramp = min((t - 0.5) / 0.45, (1.7 - t) / 0.4, 1.0)
                        blend = max(0.0, ramp)
                        maya_pose = pose_with_contact(maya_pose, contact_result,
                                                      blend)
                        if t <= 1.7:
                            contact = contact_satisfied(
                                contact_result, tolerance_px=CONTACT_TOLERANCE,
                                blend=blend)
                    if t >= 2.2:
                        maya_pose = apply_recipe(
                            maya_pose, "discovery", weight=min(1.0, (t - 2.2) / 0.2),
                            gaze=(2.2, 1.0))
                    if t >= 2.55:
                        maya_pose = apply_recipe(maya_pose, "concern", weight=1.0,
                                                 gaze=(2.2, 1.0))
                    if contact:
                        reach_trace.append({
                            "frame": index, "time_s": round(t, 4),
                            "actor": "maya",
                            "target_world": [round(contact_x_world, 3),
                                             round(contact_y_world, 3)],
                            "residual_px": contact_result.residual,
                            "contact": True,
                            "terminal_state": terminal_state,
                            "causal": False,
                            "note": "hand rests on screen; terminal update is "
                                    "autonomous and not gated by this contact",
                        })
                    if terminal_state == "self-updating" and t >= 2.2:
                        if not any(item["shot"] == "s1" for item in terminal_changes):
                            terminal_changes.append({
                                "shot": "s1", "frame": index, "time_s": 2.2,
                                "from": "idle", "to": "self-updating",
                                "cause": "autonomous"})
                elif shot in ("s2", "s3"):
                    trajectory = walk_s2 if shot == "s2" else walk_s3
                    walk_seconds = 2.8 if shot == "s2" else 2.0
                    if t < walk_seconds:
                        frame = trajectory["frames"][min(index, len(trajectory["frames"]) - 1)]
                        theo_x_now = frame.x
                        theo_pose = frame.pose.model_copy(deep=True)
                        theo_pose.gaze = [2.2, 1.0]
                        theo_pose.expression = "neutral"
                    else:
                        settle = min(1.0, (t - walk_seconds) / 0.35)
                        last = trajectory["frames"][-1]
                        theo_x_now = last.x
                        idle = idle_pose(t, gaze=(2.2, 1.0))
                        theo_pose = merge_pose(last.pose, idle, settle)
                        theo_pose.gaze = [2.2, 1.0]
                    maya_pose = idle_pose(t, gaze=(-2.2, 0.6))
                    maya_pose.rotations["head-joint"] = -4.0
                    maya_pose.expression = "neutral" if shot == "s2" else "concerned"
                    if shot == "s3":
                        theo_pose = apply_recipe(
                            theo_pose, "hesitation",
                            weight=min(1.0, max(0.0, (t - 2.4) / 0.6)),
                            gaze=(2.2, 1.0))
                elif shot == "s4":
                    maya_pose = idle_pose(t, gaze=(-2.2, 0.5))
                    theo_pose = idle_pose(t, gaze=(2.2, 0.5))
                    maya_pose.rotations["head-joint"] = -4.0
                    theo_pose.rotations["head-joint"] = 4.0
                    maya_pose.expression = "concerned"
                    theo_pose.expression = "concerned"
                    for line in dialogue_events:
                        if line["shot"] != "s4":
                            continue
                        local = t - line["start"]
                        if 0 <= local < line["duration"]:
                            levels = envelopes[line["id"]]
                            position = min(len(levels) - 1, int(local * FPS))
                            level = levels[position]
                            mouth = mouth_open_from_level(level)
                            target = maya_pose if line["speaker"] == "maya" else theo_pose
                            target.mouth_open = mouth
                            speech_trace.append({
                                "shot": "s4", "frame": index, "time_s": round(t, 4),
                                "line": line["id"], "speaker": line["speaker"],
                                "audio_level": level, "mouth_open": mouth,
                            })
                            if line["speaker"] == "theo":
                                theo_pose = target
                            else:
                                maya_pose = target
                    # listening/reaction recipes are layered after speech so a
                    # speaker's mouth is never overwritten by a listener.
                    theo_listen = apply_recipe(
                        theo_pose, "guarded_listening", weight=0.55,
                        gaze=(2.2, 0.5)) if not any(
                        line["speaker"] == "theo" and line["start"] <= t < line["start"] + line["duration"]
                        for line in dialogue_events if line["shot"] == "s4") else theo_pose
                    maya_listen = apply_recipe(
                        maya_pose, "attentive_listening", weight=0.5,
                        gaze=(-2.2, 0.5)) if not any(
                        line["speaker"] == "maya" and line["start"] <= t < line["start"] + line["duration"]
                        for line in dialogue_events if line["shot"] == "s4") else maya_pose
                    theo_pose = theo_listen
                    maya_pose = maya_listen
                    if t >= 7.6:
                        maya_pose = apply_recipe(maya_pose, "concern", weight=0.7,
                                                 gaze=(2.2, 0.8))
                        theo_pose = apply_recipe(theo_pose, "concealed_fear", weight=0.35,
                                                 gaze=(2.2, 0.8))
                elif shot == "s6":
                    retreat = min(1.0, max(0.0, (t - 0.1) / 0.9))
                    eased = retreat * retreat * (3 - 2 * retreat)
                    maya_x_now = maya_x - 34 * eased
                    theo_x_now = theo_dialogue_x - 34 * eased
                    maya_pose = idle_pose(t, gaze=(2.2, 1.0))
                    theo_pose = idle_pose(t, gaze=(2.2, 1.0))
                    maya_pose.rotations["head-joint"] = -5.0
                    theo_pose.rotations["head-joint"] = 3.0
                    maya_pose.expression = "concerned"
                    theo_pose.expression = "tense"
                    for line in dialogue_events:
                        if line["shot"] != "s6":
                            continue
                        local = t - line["start"]
                        if 0 <= local < line["duration"]:
                            levels = envelopes[line["id"]]
                            position = min(len(levels) - 1, int(local * FPS))
                            level = levels[position]
                            mouth = mouth_open_from_level(level)
                            theo_pose.mouth_open = mouth
                            speech_trace.append({
                                "shot": "s6", "frame": index, "time_s": round(t, 4),
                                "line": line["id"], "speaker": "theo",
                                "audio_level": level, "mouth_open": mouth,
                            })
                    if t > 2.6:
                        maya_pose = apply_recipe(maya_pose, "concern", weight=1.0,
                                                 gaze=(2.2, 1.0))
                        theo_pose = apply_recipe(theo_pose, "concealed_fear",
                                                 weight=1.0, gaze=(2.2, 1.0))
                else:  # s7
                    maya_pose = idle_pose(t, gaze=(2.2, 1.0))
                    theo_pose = idle_pose(t, gaze=(2.2, 1.0))
                    maya_pose.rotations["head-joint"] = -4.0
                    theo_pose.rotations["head-joint"] = 2.0
                    maya_pose.expression = "concerned"
                    theo_pose.expression = "tense"
                    if t > 1.4:
                        maya_pose = apply_recipe(maya_pose, "concern", weight=0.7,
                                                 gaze=(2.2, 1.0))
                        theo_pose = apply_recipe(theo_pose, "concealed_fear",
                                                 weight=0.85, gaze=(2.2, 1.0))
                    maya_x_now = maya_x - 34
                    theo_x_now = theo_dialogue_x - 34
                if shot != "s5":
                    actor_states["maya"] = {"x": maya_x_now,
                                            "scale": maya_scale,
                                            "pose": maya_pose}
                if shot not in ("s1", "s5"):
                    actor_states["theo"] = {"x": theo_x_now,
                                            "scale": theo_scale,
                                            "pose": theo_pose}
                for name, state in actor_states.items():
                    rig, svg, scale, paste_y = (maya_rig, maya_svg, maya_scale, maya_y) if name == "maya" else (theo_rig, theo_svg, theo_scale, theo_y)
                    actor_png = render_actor(
                        rig, svg, state["pose"], scale,
                        frames_dir / f"actor-{name}.png")
                    actors.append((actor_png, state["x"], paste_y))
                zoom, center = camera_state(spec, t)
                frame = compose(env, terminals, terminal_state, actors,
                                zoom=zoom, center=center)
                terminal_changes_marker = terminal_state
            frame.save(frames_dir / f"frame_{index + 1:04d}.png")
            # Trace every frame with scene coordinates and channels.
            trace_path = PROD / "build" / "trace.jsonl"
            trace_path.parent.mkdir(parents=True, exist_ok=True)
            with trace_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({
                    "shot": shot, "frame": index, "time_s": round(t, 4),
                    "camera": {"zoom": round(camera_state(spec, t)[0], 4),
                               "center": list(camera_state(spec, t)[1])},
                    "terminal": terminal_changes_marker,
                    "actors": {name: {
                        "x": round(state["x"], 3),
                        "scale": state["scale"],
                        "expression": state["pose"].expression,
                        "gaze": state["pose"].gaze,
                        "mouth_open": state["pose"].mouth_open,
                        "root": state["pose"].root,
                    } for name, state in (actor_states.items() if shot != "s5" else [])},
                }) + "\n")

        count = int(round(duration * FPS))
        out = SHOTS / f"shot-{shot_index + 1}.mp4"
        process = subprocess.run(
            ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
             str(frames_dir / "frame_%04d.png"), "-frames:v", str(count),
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)],
            capture_output=True, text=True)
        if process.returncode != 0:
            raise SystemExit(process.stderr[-800:])
        # Retain two inspectable stills then drop the frame directory.
        key_times = [duration * 0.35, duration * 0.8]
        for key_index, key_time in enumerate(key_times):
            frame_index = min(count - 1, int(key_time * FPS))
            source = frames_dir / f"frame_{frame_index + 1:04d}.png"
            dest = STILLS / f"shot-{shot_index + 1}-{key_index + 1}.png"
            shutil.copy2(source, dest)
            still_specs.append({"shot": shot, "time_s": round(frame_index / FPS, 3),
                                "path": f"reports/stills/{dest.name}"})
        shutil.rmtree(frames_dir)

    # Replace accumulated trace with a stable JSON array.
    raw_trace = [json.loads(line) for line in
                 (PROD / "build" / "trace.jsonl").read_text(encoding="utf-8").splitlines()]
    (PROD / "build" / "trace.jsonl").unlink()
    trace = {"schema_version": "vs-06-trace/0.1", "frames": raw_trace,
             "speech": speech_trace, "contact": reach_trace,
             "terminal_changes": terminal_changes}
    (PROD / "trace.json").write_text(json.dumps(trace, indent=2) + "\n",
                                     encoding="utf-8")

    audio = build_audio(
        [{**line, "shot": line["shot"]} for line in dialogue_events],
        {"s2": walk_s2, "s3": walk_s3}, still_specs)
    (PROD / "audio-events.json").write_text(json.dumps(audio, indent=2) + "\n",
                                            encoding="utf-8")

    # Canonical VideoProject.
    scenes = []
    for index, spec in enumerate(SHOT_SPECS):
        layers = [
            Layer(id=f"{spec['id']}-video", kind=LayerKind.VIDEO, start=0.0,
                  duration=spec["duration"],
                  source=f"shots/shot-{index + 1}.mp4", fit="cover",
                  properties={"width": WIDTH, "height": HEIGHT}),
            Layer(id=f"{spec['id']}-audio", kind=LayerKind.AUDIO, start=0.0,
                  duration=spec["duration"],
                  source=audio["scenes"][index]["path"], volume=1.0),
        ]
        for line in dialogue_events:
            if line["shot"] != spec["id"]:
                continue
            layers.append(Layer(
                id=f"caption-{line['id']}", kind=LayerKind.TEXT,
                start=line["start"], duration=round(line["duration"] + 0.15, 3),
                text=f"{line['speaker'].upper()}: {line['text']}",
                properties={"x": 640, "y": 684, "align": "center",
                            "font_size": 26,
                            "color": "#BFE8DF" if line["speaker"] == "maya"
                            else "#F2C14E"}))
        scenes.append(Scene(id=spec["id"], duration=spec["duration"],
                            layers=layers))
    project = VideoProject(
        title="The Awakening — vector production v1",
        canvas=Canvas(width=WIDTH, height=HEIGHT, fps=FPS),
        scenes=scenes)
    project_path = PROD / "project.json"
    project_path.write_text(project.model_dump_json(indent=2) + "\n",
                            encoding="utf-8")
    film = PROD / "film.mp4"
    render_started = time.time()
    render_project(project, film, renderer="ffmpeg", source_root=PROD)
    render_wall = round(time.time() - render_started, 2)
    repro = PROD / "film-repro.mp4"
    render_project(project, repro, renderer="ffmpeg", source_root=PROD)
    reproducible = sha(film) == sha(repro)
    if reproducible:
        repro.unlink()
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True).stdout)

    # WorldState snapshots: terminal is autonomous; tablet is held by Theo.
    world_initial = WorldState(objects={
        "terminal": {"state": "idle", "surface": "desk"},
        "doorway": {"state": "open"},
        "tablet": {"holder": "theo", "surface": None},
    })
    world_after = WorldState(objects={
        "terminal": {"state": "pattern-b", "surface": "desk"},
        "doorway": {"state": "open"},
        "tablet": {"holder": "theo", "surface": None},
    })
    contact_frames = [item["frame"] for item in reach_trace]
    manifest = {
        "schema_version": "vs-06-production/0.1",
        "title": "The Awakening — vector production v1",
        "narrative": {
            "source": "narrative/source-spec-v0.2.json",
            "source_sha256": sha(PROD / "narrative" / "source-spec-v0.2.json"),
            "version": "v0.2",
            "frozen": True,
        },
        "characters": {
            "maya": json.loads((PROD / "characters" / "maya.json").read_text(
                encoding="utf-8")),
            "theo": json.loads((PROD / "characters" / "theo.json").read_text(
                encoding="utf-8")),
        },
        "environment": {
            "path": "assets/environment-lab.png",
            "sha256": sha(ASSETS / "environment-lab.png"),
            "ground_y": GROUND,
        },
        "terminal": {
            "states": ["idle", "self-updating", "pattern-b"],
            "change_1": {"shot": "s1", "frame": 66, "time_s": 2.2,
                         "from": "idle", "to": "self-updating",
                         "cause": "autonomous"},
            "change_2": {"shot": "s5", "frame": 24, "time_s": 0.8,
                         "from": "self-updating", "to": "pattern-b",
                         "cause": "autonomous"},
        },
        "dialogue": [{
            **line,
            "start_global": round(sum(
                shot["duration"] for shot in SHOT_SPECS
                if SHOT_SPECS.index(shot) < next(
                    i for i, item in enumerate(SHOT_SPECS)
                    if item["id"] == line["shot"])) + line["start"], 3),
            "envelope_frames": len(envelopes[line["id"]]),
        } for line in dialogue_events],
        "shots": [{
            **spec, "path": f"shots/shot-{index + 1}.mp4",
            "sha256": sha(SHOTS / f"shot-{index + 1}.mp4"),
            "lines": [line["id"] for line in dialogue_events
                      if line["shot"] == spec["id"]],
        } for index, spec in enumerate(SHOT_SPECS)],
        "motion": {
            "walk_s2": {key: walk_s2[key] for key in (
                "start_x", "final_x", "duration_s", "cycle_s",
                "slide_max_px", "vertical_error_max_px",
                "swing_lift_max_px", "penetration_max_px",
                "root_speed_mean_px_s", "root_speed_max_px_s")},
            "walk_s3": {key: walk_s3[key] for key in (
                "start_x", "final_x", "duration_s", "cycle_s",
                "slide_max_px", "vertical_error_max_px",
                "swing_lift_max_px", "penetration_max_px",
                "root_speed_mean_px_s", "root_speed_max_px_s")},
            "final_positions": {"maya": maya_x - 34,
                                "theo": round(theo_dialogue_x - 34, 3)},
        },
        "contact": {
            "actor": "maya", "target_world": [round(contact_x_world, 3),
                                              round(contact_y_world, 3)],
            "target_local": [round(value, 3)
                             for value in contact_target_local],
            "reachable": contact_result.reachable,
            "residual_px": contact_result.residual,
            "violations": contact_result.violations,
            "frames": contact_frames,
            "causal": False,
            "note": "visible hand/screen contact; terminal transitions are "
                    "autonomous per the frozen narrative, not gated by it",
        },
        "performance": {
            "recipes": recipe_manifest(),
            "speech_frames": len(speech_trace),
            "speaker_mouth_alignment": "mouth activity is audio-envelope "
                                       "driven; not lip-sync",
        },
        "world_state": {"initial": world_initial.model_dump(),
                        "after": world_after.model_dump(),
                        "note": "terminal state is autonomous; tablet is held "
                                "by Theo; WorldState is not used for a press"},
        "audio": audio,
        "trace": {"path": "trace.json", "sha256": sha(PROD / "trace.json"),
                  "frames": len(raw_trace)},
        "film": {"path": "film.mp4", "sha256": sha(film),
                 "size_bytes": film.stat().st_size, "probe": probe,
                 "reproducible": reproducible, "render_wall_s": render_wall},
        "timing_s": {"build": round(time.time() - started, 2)},
        "limitations": [
            "2D cutout actors; no mesh, fingers or cloth",
            "camera composition is 2D crop/scale, not 3D camera rotation",
            "terminal transitions are autonomous and are not contact-gated",
            "contact is a visible hand/screen intersection, not physical force",
            "retreat is bounded root translation with braced legs, not foot IK",
            "authoritative dialogue is retained from the frozen benchmark; no "
            "new lines were invented",
        ],
    }
    (PROD / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps({
        "film": manifest["film"],
        "dialogue": [(line["speaker"], line["duration"]) for line in dialogue_events],
        "contact": manifest["contact"],
        "walk_s2": manifest["motion"]["walk_s2"],
        "walk_s3": manifest["motion"]["walk_s3"],
        "timing": manifest["timing_s"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
