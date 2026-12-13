"""VS-06A candidate films from the accepted VS-06 production.

V1 accepted, V2 direction (2D re-coverage), V3 performance, V4 art/compositing,
V5 combined, V6 model-directed. All candidates use retained VS-06 assets,
dialogue and environment. No new model is used for the deterministic variants.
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
VS06 = REPO / "productions" / "awakening-vector-v1"
PROD = REPO / "productions" / "awakening-vector-v1a"
CAND = PROD / "candidates"
ASSETS = PROD / "assets"
BUILD = PROD / "build"
FPS = 30
SIZES = [3.0, 4.0, 4.0, 8.0, 3.0, 4.0, 4.0]

sys.path.insert(0, str(REPO / "tools" / "vs06"))
import build_film as bf  # noqa: E402

from video_harness.performance_recipes import apply_recipe  # noqa: E402
from video_harness.vector_actor import VectorPose  # noqa: E402
from video_harness.vector_ik import solve_two_link  # noqa: E402
from video_harness.vector_motion import idle_pose, merge_pose, simulate_walk  # noqa: E402
from video_harness.vector_performance import mouth_open_from_level  # noqa: E402
from video_runtime.models import VideoProject  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_assets():
    maya = bf.load_actor("maya")
    theo = bf.load_actor("theo")
    env = Image.open(bf.ASSETS / "environment-lab.png").convert("RGB")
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
    return maya, theo, env, terminals, large, dialogue


def contact_result():
    target = ((bf.TERM_SCREEN_WORLD[0] - bf.MAYA_START_X) / bf.MAYA_SCALE,
              (382.0 - bf.MAYA_PASTE_Y) / bf.MAYA_SCALE)
    result = solve_two_link((316.0, 192.0), target, 67.05, 63.15,
                            elbow_up=True, rest_upper_deg=72.65,
                            rest_lower_relative_deg=6.35,
                            upper_limits=(-120, 95), lower_limits=(-145, 0),
                            tolerance=2.0)
    return target, result


WALK2 = simulate_walk(105.0, 2.8, cycle_s=2.4)
WALK3 = simulate_walk(WALK2["final_x"], 2.0, cycle_s=2.4)
THEO_X = WALK3["final_x"]
LINE_START = {line["id"]: line["start"] for line in bf.DIALOGUE}
MAYA_X = bf.MAYA_START_X


def model_line_starts() -> dict[str, float]:
    return {"line-maya-1": 0.9, "line-theo-2": 3.6,
            "line-maya-3": 6.55, "line-theo-4": 1.1}


def walk_pose(trajectory: dict, t: float, walk_s: float) -> VectorPose:
    if t < walk_s:
        frame = trajectory["frames"][min(int(t * FPS), len(trajectory["frames"]) - 1)]
        return frame.pose.model_copy(deep=True)
    last = trajectory["frames"][-1]
    settle = min(1.0, (t - walk_s) / 0.35)
    idle = idle_pose(t, gaze=(2.2, 1.0))
    return merge_pose(last.pose, idle, settle)


def dialogue_mouth(pose: VectorPose, line: dict | None, t: float,
                   start_map: dict[str, float]) -> tuple[VectorPose, bool]:
    if line is None:
        return pose, False
    local = t - start_map.get(line["id"], line["start"])
    if not (0 <= local < line["duration"]):
        return pose, False
    env = line["envelope"]
    level = env[min(len(env) - 1, int(local * FPS))]
    pose.mouth_open = mouth_open_from_level(level)
    return pose, True


def braced_retreat(pose: VectorPose, progress: float) -> VectorPose:
    """A visible back-step with braced legs, still root-translation bounded."""
    pulse = math.sin(math.pi * min(1.0, progress))
    pose.rotations["leg-left-thigh"] = -6 * pulse + 4 * progress
    pose.rotations["leg-right-thigh"] = 6 * pulse - 4 * progress
    pose.rotations["leg-left-shin"] = -12 * pulse
    pose.rotations["leg-right-shin"] = -12 * pulse
    pose.rotations["foot-left"] = -pose.rotations["leg-left-thigh"] - pose.rotations["leg-left-shin"]
    pose.rotations["foot-right"] = -pose.rotations["leg-right-thigh"] - pose.rotations["leg-right-shin"]
    return pose


def performance_pose(actor: str, shot: str, t: float, model: bool,
                     dialogue: list[dict], start_map: dict[str, float]) -> tuple[VectorPose, float, bool]:
    """Return pose, actor x, contact flag."""
    contact = False
    if actor == "maya":
        x = MAYA_X
        pose = idle_pose(t, gaze=(2.2, 1.0))
        if shot == "s1":
            if not model and 0.5 <= t <= 1.7:
                ramp = max(0.0, min((t - 0.5) / 0.45, (1.7 - t) / 0.4, 1.0))
                _, result = contact_result()
                pose = bf.pose_with_contact(pose, result, ramp)
                contact = ramp >= 0.999
            if not model and t >= 2.2:
                pose = apply_recipe(pose, "discovery", weight=min(1.0, (t - 2.2) / 0.2),
                                    gaze=(2.2, 1.0))
                pose = apply_recipe(pose, "concern", weight=min(1.0, (t - 2.6) / 0.3),
                                    gaze=(2.2, 1.0))
            if model:
                pose = apply_recipe(pose, "attentive_listening", weight=0.8,
                                    gaze=(2.2, 1.0))
        elif shot in ("s2", "s3"):
            pose = apply_recipe(pose, "concern", weight=0.8 if shot == "s3" else 0.4,
                                gaze=(-2.2, 0.6))
            pose.rotations["head-joint"] -= 4.0
        elif shot == "s4":
            pose.rotations["head-joint"] = -4.0
            pose.expression = "concern" if not model else "neutral"
            pose = apply_recipe(pose, "concern" if not model else "attentive_listening",
                                weight=0.6, gaze=(-2.2, 0.5))
            if any(line["speaker"] == "maya" and line["shot"] == "s4"
                   for line in dialogue):
                pass
            pose, speaking = dialogue_mouth(
                pose, next((line for line in dialogue
                            if line["shot"] == "s4" and line["speaker"] == "maya"
                            and 0 <= t - start_map.get(line["id"], line["start"]) < line["duration"]), None),
                t, start_map)
            if not speaking:
                pose = apply_recipe(pose, "attentive_listening", weight=0.5,
                                    gaze=(-2.2, 0.5))
            if not model:
                # Authored speaking gesture: a small raised hand while Maya
                # explains, returning to rest before Theo answers.
                if 0.8 <= t < 2.5:
                    lift = math.sin(math.pi * (t - 0.8) / 1.7) * 16
                    pose.rotations["arm-left-upper"] = lift
                    pose.rotations["arm-left-fore"] = 14
                if 2.7 <= t < 3.6:
                    pose.rotations["head-joint"] = -5.0
        elif shot == "s5":
            pose = apply_recipe(pose, "concern", weight=0.8, gaze=(2.2, 1.0))
        elif shot == "s6":
            progress = min(1.0, max(0.0, (t - 0.1) / 0.9))
            x = MAYA_X - 34 * (progress * progress * (3 - 2 * progress))
            pose = braced_retreat(pose, progress)
            pose.rotations["head-joint"] = -5.0
            pose.expression = "concern" if not model else "neutral"
            if not model:
                pose.rotations["arm-left-upper"] = 10.0
                pose.rotations["arm-right-upper"] = -6.0
            if t > 2.6 or model:
                pose = apply_recipe(pose, "concern", weight=1.0, gaze=(2.2, 1.0))
        else:
            x = MAYA_X - 34
            pose.rotations["head-joint"] = -4.0
            pose.expression = "concern" if not model else "neutral"
            pose = apply_recipe(pose, "concern", weight=1.0, gaze=(2.2, 1.0))
        return pose, x, contact

    # Theo
    x = THEO_X
    pose = idle_pose(t, gaze=(2.2, 1.0))
    if shot in ("s2", "s3"):
        traj = WALK2 if shot == "s2" else WALK3
        walk_s = 2.8 if shot == "s2" else 2.0
        pose = walk_pose(traj, t, walk_s)
        x = WALK2["frames"][min(int(t * FPS), len(WALK2["frames"]) - 1)].x if shot == "s2" else ()
        if shot == "s2":
            x = WALK2["frames"][min(int(t * FPS), len(WALK2["frames"]) - 1)].x if t < 2.8 else WALK2["final_x"]
        else:
            x = WALK3["frames"][min(int(t * FPS), len(WALK3["frames"]) - 1)].x if t < 2.0 else WALK3["final_x"]
        pose.gaze = [2.2, 1.0]
        if shot == "s3" and t > 2.4:
            pose = apply_recipe(pose, "discovery" if model else "hesitation",
                                weight=min(1.0, (t - 2.4) / 0.6),
                                gaze=(2.2, 1.0))
    elif shot == "s4":
        pose.rotations["head-joint"] = 4.0
        pose.expression = "concern" if not model else "neutral"
        pose = apply_recipe(pose, "guarded_listening" if not model else "attentive_listening",
                            weight=0.5, gaze=(2.2, 0.5))
        line = next((line for line in dialogue if line["shot"] == "s4"
                     and line["speaker"] == "theo"
                     and 0 <= t - start_map.get(line["id"], line["start"]) < line["duration"]), None)
        pose, speaking = dialogue_mouth(pose, line, t, start_map)
        if not speaking:
            pose = apply_recipe(pose, "guarded_listening", weight=0.45,
                                gaze=(-2.2, 0.5))
        if not model:
            # Theo lifts the service tablet while answering, then lowers it.
            if 3.8 <= t < 5.8:
                lift = math.sin(math.pi * (t - 3.8) / 2.0) * 20
                pose.rotations["arm-left-upper"] = lift
                pose.rotations["arm-left-fore"] = 14
                pose.rotations["head-joint"] = 4.0 + 1.5 * math.sin(t * 4)
            if 2.6 <= t < 3.4:
                pose.rotations["head-joint"] = 6.0
    elif shot == "s5":
        pose = apply_recipe(pose, "guarded_listening", weight=0.7,
                            gaze=(2.2, 1.0))
    elif shot == "s6":
        progress = min(1.0, max(0.0, (t - 0.1) / 0.9))
        x = THEO_X - 34 * (progress * progress * (3 - 2 * progress))
        pose = braced_retreat(pose, progress)
        pose.rotations["head-joint"] = 3.0
        pose.expression = "tense" if not model else "neutral"
        if not model:
            pose.rotations["arm-left-upper"] = 18.0
            pose.rotations["arm-right-upper"] = -10.0
        line = next((line for line in dialogue if line["shot"] == "s6"
                     and 0 <= t - start_map.get(line["id"], line["start"]) < line["duration"]), None)
        pose, speaking = dialogue_mouth(pose, line, t, start_map)
        if not speaking:
            pose = apply_recipe(pose, "concern" if model else "concealed_fear",
                                weight=1.0, gaze=(2.2, 1.0))
        if model and t > 2.7:
            pose = apply_recipe(pose, "concern", weight=0.7, gaze=(2.2, 1.0))
    else:
        x = THEO_X - 34
        pose.rotations["head-joint"] = 2.0
        pose.expression = "tense" if not model else "neutral"
        pose = apply_recipe(pose, "concern" if model else "concealed_fear",
                            weight=1.0, gaze=(2.2, 1.0))
    return pose, x, False


def terminal_state(shot: str, t: float, model: bool) -> str:
    if shot == "s1":
        return "idle" if t < 2.2 else "self-updating"
    if shot in ("s2", "s3", "s4"):
        return "self-updating"
    if shot == "s5":
        return "self-updating" if t < (1.3 if model else 0.8) else "pattern-b"
    return "pattern-b"


def camera_for(shot: str, t: float, model: bool) -> tuple[float, tuple[float, float]]:
    spec = next(item for item in bf.SHOT_SPECS if item["id"] == shot)
    if shot == "s7":
        progress = min(1.0, max(0.0, (t - (0.8 if model else 0.0)) /
                                (4.0 - (0.8 if model else 0.0))))
        return 1.0 + (spec["zoom"] - 1.0) * (progress ** 1.4), spec["center"]
    return spec["zoom"], spec["center"]


def render_s5(model: bool, terminals: dict, large: dict, maya, out_dir: Path) -> None:
    frames = out_dir
    frames.mkdir(parents=True, exist_ok=True)
    rig, svg, scale, paste_y = maya
    for index in range(90):
        t = index / FPS
        state = terminal_state("s5", t, model)
        if model and t < 0.8:
            pose = idle_pose(t, gaze=(2.2, 1.0))
            pose = apply_recipe(pose, "concern", weight=0.9, gaze=(2.2, 1.0))
            actor = bf.render_actor(rig, svg, pose, scale,
                                    frames / "actor-maya.png")
            frame = bf.compose(Image.open(bf.ASSETS / "environment-lab.png").convert("RGB"),
                               terminals, state, [(actor, MAYA_X, paste_y)],
                               zoom=2.1, center=(940, 330))
        else:
            background = Image.new("RGB", (bf.WIDTH, bf.HEIGHT), (8, 13, 20))
            draw = ImageDraw.Draw(background)
            for y in range(bf.HEIGHT):
                shade = int(13 + 14 * (y / bf.HEIGHT))
                draw.line((0, y, bf.WIDTH, y), fill=(8, shade, shade + 5))
            draw.rectangle((0, 610, bf.WIDTH, 720), fill=(13, 20, 28))
            draw.line((0, 610, bf.WIDTH, 610), fill=(42, 62, 76), width=3)
            for x in range(100, bf.WIDTH, 180):
                draw.line((x, 92, x, 540), fill=(18, 31, 43), width=2)
            glow = Image.new("RGBA", (bf.WIDTH, bf.HEIGHT), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            gd.ellipse((240, 90, 1040, 670), fill=(45, 212, 191, 22))
            background = Image.alpha_composite(background.convert("RGBA"), glow).convert("RGB")
            terminal = large[state].resize((720, 720), Image.LANCZOS)
            background.paste(terminal, (280, 0), terminal)
            frame = background
        frame.save(frames / f"frame_{index + 1:04d}.png")


def render_variant(name: str, model: bool) -> dict:
    started = time.time()
    maya, theo, env, terminals, large, dialogue = load_assets()
    start_map = model_line_starts() if model else LINE_START
    out = CAND / name
    shots = out / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    trace = []
    for shot_index, shot in enumerate([f"s{i}" for i in range(1, 8)]):
        duration = SIZES[shot_index]
        frames = BUILD / name / shot
        frames.mkdir(parents=True, exist_ok=True)
        if shot == "s5":
            if model:
                render_s5(True, terminals, large, maya, frames)
            else:
                shutil.copy2(VS06 / "shots" / "shot-5.mp4",
                             shots / "shot-5.mp4")
                # Copy the baseline stills for trace/report.
        else:
            for index in range(int(round(duration * FPS))):
                t = index / FPS
                images = []
                states = {}
                for actor in ("maya", "theo"):
                    if shot == "s1" and actor == "theo":
                        continue
                    pose, x, contact = performance_pose(
                        actor, shot, t, model, dialogue, start_map)
                    rig, svg, scale, paste_y = (maya if actor == "maya" else theo)
                    image = bf.render_actor(rig, svg, pose, scale,
                                            frames / f"actor-{actor}.png")
                    images.append((image, x, paste_y))
                    states[actor] = {"x": round(x, 3), "expression": pose.expression,
                                     "gaze": pose.gaze,
                                     "mouth": pose.mouth_open,
                                     "contact": contact}
                zoom, center = camera_for(shot, t, model)
                frame = bf.compose(env, terminals, terminal_state(shot, t, model),
                                   images, zoom=zoom, center=center)
                frame.save(frames / f"frame_{index + 1:04d}.png")
                trace.append({"shot": shot, "frame": index,
                              "time_s": round(t, 4),
                              "terminal": terminal_state(shot, t, model),
                              "camera": {"zoom": round(zoom, 4),
                                         "center": list(center)},
                              "actors": states})
        if not (shot == "s5" and not model):
            count = int(round(duration * FPS))
            process = subprocess.run(
                ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
                 str(frames / "frame_%04d.png"), "-frames:v", str(count),
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                 str(shots / f"shot-{shot_index + 1}.mp4")],
                capture_output=True, text=True)
            if process.returncode != 0:
                raise SystemExit(process.stderr[-500:])
            shutil.rmtree(frames)
    (out / "trace.json").write_text(json.dumps(trace, indent=2) + "\n",
                                    encoding="utf-8")
    # Project: same audio/captions as VS-06, variant video sources, shifted
    # caption starts for the model cut.
    project = VideoProject.model_validate_json(
        (VS06 / "project.json").read_text(encoding="utf-8"))
    payload = project.model_dump()
    for index, scene in enumerate(payload["scenes"]):
        for layer in scene["layers"]:
            if layer["kind"] == "video":
                layer["source"] = f"candidates/{name}/shots/shot-{index + 1}.mp4"
            if layer["kind"] == "audio":
                layer["source"] = f"assets/audio/scene-{index + 1}-mix.wav"
            if model and layer["kind"] == "text" and layer.get("id", "").startswith("caption-"):
                line_id = layer["id"].replace("caption-", "")
                new_start = start_map.get(line_id, layer["start"])
                layer["start"] = new_start
                layer["duration"] = min(layer["duration"],
                                        max(0.2, SIZES[index] - new_start))
        scene["duration"] = SIZES[index]
    project = VideoProject.model_validate(payload)
    (out / "project.json").write_text(project.model_dump_json(indent=2) + "\n",
                                      encoding="utf-8")
    if model:
        build_model_audio(start_map, dialogue)
    film = out / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=PROD)
    return {"name": name, "film": f"candidates/{name}/film.mp4",
            "sha256": sha(film), "bytes": film.stat().st_size,
            "wall_s": round(time.time() - started, 2),
            "model_directed": model}


def build_model_audio(start_map: dict[str, float], dialogue: list[dict]) -> None:
    # Rebuild scene mixes because the model pauses move dialogue starts.
    audio_dir = ASSETS / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    for index, shot in enumerate([f"s{i}" for i in range(1, 8)]):
        duration = SIZES[index]
        n = int(duration * 44100)
        t = np.arange(n) / 44100
        master = (np.sin(2 * math.pi * 55 * t) * 0.012
                  + np.sin(2 * math.pi * 110 * t) * 0.004).astype(np.float32)
        rng = np.random.default_rng(42 + index)
        master += (rng.normal(0, 0.006, n)).astype(np.float32)
        if shot == "s2":
            bf.add_at(master, bf.door_slide(), 0.02, 0.8)
        if shot in ("s2", "s3"):
            walk = WALK2 if shot == "s2" else WALK3
            for contact in walk["contacts"]:
                bf.add_at(master, bf.thump(seed=300 + contact["frame"]),
                          contact["time_s"], 0.55)
        if shot == "s1":
            bf.add_at(master, bf.beep(660, 0.25), 2.2, 0.6)
        if shot == "s5":
            bf.add_at(master, bf.beep(520, 0.24), 1.3, 0.7)
        if shot == "s6":
            for step, at in enumerate((0.15, 0.45, 0.75)):
                bf.add_at(master, bf.thump(seed=400 + step), at, 0.45)
        if shot == "s7":
            bf.add_at(master, bf.beep(392, 0.35), 1.4, 0.3)
        for line in dialogue:
            if line["shot"] != shot:
                continue
            clip = bf.read_wav_float(bf.AUDIO / line["asset"], 44100)
            bf.add_at(master, clip, start_map[line["id"]], 0.95)
        bf.mix_wav(audio_dir / f"scene-{index + 1}-mix.wav", master)


def caption_at(global_t: float, start_map: dict[str, float]) -> tuple[str, str] | None:
    import wave
    offset = 0.0
    for index, size in enumerate(SIZES):
        shot = f"s{index + 1}"
        for line in bf.DIALOGUE:
            if line["shot"] != shot:
                continue
            start = offset + start_map.get(line["id"], line["start"])
            with wave.open(str(bf.AUDIO / line["asset"]), "rb") as handle:
                measured = handle.getnframes() / handle.getframerate()
            if start <= global_t < start + measured:
                return (line["speaker"].upper(), line["text"])
        offset += size
    return None


def draw_caption(frame: Image.Image, global_t: float,
                 start_map: dict[str, float]) -> Image.Image:
    item = caption_at(global_t, start_map)
    if item is None:
        return frame
    speaker, text = item
    draw = ImageDraw.Draw(frame)
    try:
        font = ImageFont.truetype("arial.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    label = f"{speaker}: {text}"
    width = draw.textlength(label, font=font)
    x = (frame.width - width) / 2
    y = frame.height - 42
    draw.rectangle((x - 12, y - 6, x + width + 12, y + 30),
                   fill=(8, 12, 18, 190))
    draw.text((x, y), label, fill=(242, 193, 78) if speaker == "THEO"
              else (191, 232, 223), font=font)
    return frame


def apply_grade(frame: Image.Image, overlay: Image.Image) -> Image.Image:
    image = frame.convert("RGB")
    arr = np.asarray(image).astype(np.float32) / 255.0
    # Cool shadows, warm highlights, gentle contrast.
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 1.035 + (lum - 0.5) * 0.06
    arr[..., 2] += (1.0 - lum[..., 0]) * 0.018
    arr[..., 0] += lum[..., 0] * 0.012
    arr = np.clip(arr, 0, 1)
    graded = Image.fromarray((arr * 255).astype(np.uint8))
    bloom = graded.filter(ImageFilter.GaussianBlur(9))
    graded = Image.blend(graded, bloom, 0.10)
    graded = Image.alpha_composite(graded.convert("RGBA"), overlay).convert("RGB")
    return graded


def build_overlay() -> Path:
    yy, xx = np.mgrid[0:bf.HEIGHT, 0:bf.WIDTH].astype(np.float32)
    rgba = np.zeros((bf.HEIGHT, bf.WIDTH, 4), dtype=np.float32)
    for center, sigma, colour, strength in (
            ((1070, 390), 190, (45, 212, 191), 14),
            ((180, 390), 150, (242, 193, 78), 9)):
        dist = ((xx - center[0]) ** 2 + (yy - center[1]) ** 2) / (2 * sigma ** 2)
        alpha = np.exp(-dist) * strength
        for channel in range(3):
            rgba[..., channel] += colour[channel] * (alpha / 255.0)
        rgba[..., 3] = np.maximum(rgba[..., 3], alpha)
    radial = np.sqrt(((xx - bf.WIDTH / 2) / (bf.WIDTH / 2)) ** 2
                     + ((yy - bf.HEIGHT / 2) / (bf.HEIGHT / 2)) ** 2)
    vignette = np.clip((radial - 0.55) / 0.75, 0, 1) * 58
    rgba[..., :3] *= (1 - vignette[..., None] / 255.0)
    rgba[..., 3] = np.maximum(rgba[..., 3], vignette)
    overlay = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    path = ASSETS / "lighting-overlay.png"
    overlay.save(path)
    return path


def build_direction(name: str, source_film: Path, source_shots: Path,
                    output: Path, grade: bool = False,
                    caption_starts: dict[str, float] | None = None) -> dict:
    """2D re-coverage of an existing 30 s candidate using the same audio."""
    started = time.time()
    src = BUILD / f"{name}-source"
    src.mkdir(parents=True, exist_ok=True)
    if not any(src.iterdir()):
        for index in range(7):
            d = src / f"s{index + 1}"
            d.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-i",
                            str(source_shots / f"shot-{index + 1}.mp4"),
                            str(d / "frame_%04d.png"), "-loglevel", "error"],
                           check=True)
    out_frames = BUILD / f"{name}-direction"
    out_frames.mkdir(parents=True, exist_ok=True)
    overlay = Image.open(build_overlay()).convert("RGBA") if grade else None
    plan = {
        "s4": [(0.0, 0.9, 1.10, (740, 350)),
               (0.9, 2.8, 1.85, (950, 330)),
               (2.8, 3.6, 1.85, (600, 330)),
               (3.6, 6.3, 1.75, (600, 330)),
               (6.3, 7.1, 1.85, (950, 330)),
               (7.1, 8.0, 1.35, (740, 350))],
        "s6": [(0.0, 0.7, 1.18, (760, 350)),
               (0.7, 2.5, 1.80, (600, 330)),
               (2.5, 3.2, 1.80, (950, 330)),
               (3.2, 4.0, 1.18, (760, 350))],
    }
    frame_no = 1
    caption_map = caption_starts or LINE_START
    for shot_index, duration in enumerate(SIZES):
        shot = f"s{shot_index + 1}"
        offset = sum(SIZES[:shot_index])
        for index in range(int(round(duration * FPS))):
            t = index / FPS
            source_dir = src / shot / f"frame_{index + 1:04d}.png"
            image = Image.open(source_dir).convert("RGB")
            zoom, center = 1.0, (640, 360)
            if shot in plan:
                for start, end, z, c in plan[shot]:
                    if start <= t < end:
                        zoom, center = z, c
                        break
            frame = bf.crop_frame(image, zoom, center)
            if grade and overlay is not None:
                frame = apply_grade(frame, overlay)
            frame = draw_caption(frame, offset + t, caption_map)
            frame.save(out_frames / f"frame_{frame_no:04d}.png")
            frame_no += 1
    video = BUILD / f"{name}-direction-silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i",
                    str(out_frames / "frame_%04d.png"), "-c:v", "libx264",
                    "-threads", "1", "-pix_fmt", "yuv420p", "-crf", "18",
                    str(video)],
                   check=True, capture_output=True)
    # Reuse the accepted audio track.
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(video), "-i", str(source_film),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
         "-shortest", str(output)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-500:])
    shutil.rmtree(out_frames)
    return {"name": name, "film": str(output.relative_to(PROD)),
            "sha256": sha(output), "bytes": output.stat().st_size,
            "wall_s": round(time.time() - started, 2), "grade": grade}


def build_art(source_film: Path, output: Path) -> dict:
    """Art-direction pass only: same framing and audio, new grade/overlay."""
    started = time.time()
    src = BUILD / "v4-art-source"
    src.mkdir(parents=True, exist_ok=True)
    if not any(src.iterdir()):
        for index in range(7):
            d = src / f"s{index + 1}"
            d.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-i",
                            str(VS06 / "shots" / f"shot-{index + 1}.mp4"),
                            str(d / "frame_%04d.png"), "-loglevel", "error"],
                           check=True)
    frames = BUILD / "v4-art-frames"
    frames.mkdir(parents=True, exist_ok=True)
    overlay = Image.open(build_overlay()).convert("RGBA")
    frame_no = 1
    for shot_index, duration in enumerate(SIZES):
        shot = f"s{shot_index + 1}"
        offset = sum(SIZES[:shot_index])
        for index in range(int(round(duration * FPS))):
            image = Image.open(src / shot / f"frame_{index + 1:04d}.png").convert("RGB")
            frame = apply_grade(image, overlay)
            frame = draw_caption(frame, offset + index / FPS, LINE_START)
            frame.save(frames / f"frame_{frame_no:04d}.png")
            frame_no += 1
    silent = BUILD / "v4-art-silent.mp4"
    subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i",
                    str(frames / "frame_%04d.png"), "-c:v", "libx264",
                    "-threads", "1", "-pix_fmt", "yuv420p", "-crf", "18",
                    str(silent)],
                   check=True, capture_output=True)
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(silent), "-i", str(source_film),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "copy",
         "-shortest", str(output)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-500:])
    shutil.rmtree(frames)
    return {"name": "v4-art", "film": str(output.relative_to(PROD)),
            "sha256": sha(output), "bytes": output.stat().st_size,
            "wall_s": round(time.time() - started, 2), "grade": True}


def main() -> int:
    for directory in (CAND, ASSETS, BUILD):
        directory.mkdir(parents=True, exist_ok=True)
    # Baseline audio assets are reused by deterministic candidates.
    (ASSETS / "audio").mkdir(parents=True, exist_ok=True)
    for index in range(1, 8):
        shutil.copy2(VS06 / "assets" / "audio" / f"scene-{index}-mix.wav",
                     ASSETS / "audio" / f"scene-{index}-mix.wav")
    # Retain the accepted film as V1.
    if not (CAND / "v1-accepted.mp4").exists():
        shutil.copy2(VS06 / "film.mp4", CAND / "v1-accepted.mp4")

    v3 = render_variant("v3-performance", model=False)
    v6 = render_variant("v6-model-directed", model=True)
    (CAND / "v2-direction").mkdir(parents=True, exist_ok=True)
    v2 = build_direction("v2-direction", VS06 / "film.mp4", VS06 / "shots",
                         CAND / "v2-direction" / "film.mp4", grade=False)
    (CAND / "v4-art").mkdir(parents=True, exist_ok=True)
    v4 = build_art(VS06 / "film.mp4", CAND / "v4-art" / "film.mp4")
    (CAND / "v5-combined").mkdir(parents=True, exist_ok=True)
    v5 = build_direction("v5-combined", CAND / "v3-performance" / "film.mp4",
                         CAND / "v3-performance" / "shots",
                         CAND / "v5-combined" / "film.mp4", grade=True)
    report = {
        "schema_version": "vs-06a-candidates/0.1",
        "v1": {"path": "candidates/v1-accepted.mp4",
               "sha256": sha(CAND / "v1-accepted.mp4")},
        "v2_direction": v2, "v3_performance": v3,
        "v4_art": v4, "v5_combined": v5, "v6_model": v6,
    }
    (PROD / "candidates.json").write_text(json.dumps(report, indent=2) + "\n",
                                          encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
