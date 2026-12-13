"""VM-01: contact-shadow continuity experiment on the Corridor walk."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
CLIPS = VM / "clips"
REPORTS = VM / "reports"
BUILD = VM / "build"
sys.path.insert(0, str(REPO / "tools" / "vp01"))
import build_film as bf  # noqa: E402

from video_harness.vector_motion import foot_ankle  # noqa: E402

FPS = 30
WIDTH = bf.WIDTH
HEIGHT = bf.HEIGHT
GROUND = bf.GROUND


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def foot_centres(actor_id: str, pose, x: float, scale: float) -> tuple[float, float]:
    left = foot_ankle("left", pose.rotations)
    right = foot_ankle("right", pose.rotations)
    return (x + (left[0] - 256.0) * scale,
            x + (right[0] - 256.0) * scale)


def alpha_trajectory(traj: dict) -> list[tuple[float, float]]:
    """Smoothly crossfade two contact contributions across support switches."""
    left_alpha = 35.0
    right_alpha = 35.0
    result = []
    for frame in traj["frames"]:
        target_left = 100.0 if frame.stance == "left" else 35.0
        target_right = 100.0 if frame.stance == "right" else 35.0
        left_alpha += (target_left - left_alpha) * 0.35
        right_alpha += (target_right - right_alpha) * 0.35
        result.append((left_alpha, right_alpha))
    return result


def shadow_single(actor: dict, pose, x: float) -> Image.Image:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    left, right = foot_centres("", pose, x, actor["scale"] * 2)
    support = left if pose.rotations.get("__support__") == "left" else right
    rx = 138 * actor["scale"] * 2
    ry = 20 * actor["scale"] * 2
    draw.ellipse((support - rx, GROUND - 6 - ry,
                  support + rx, GROUND - 6 + ry),
                 fill=(0, 0, 0, 110))
    return layer.filter(ImageFilter.GaussianBlur(16))


def shadow_dual(actor: dict, pose, x: float,
                alphas: tuple[float, float]) -> Image.Image:
    layer = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    left, right = foot_centres("", pose, x, actor["scale"] * 2)
    rx = 128 * actor["scale"] * 2
    ry = 18 * actor["scale"] * 2
    for centre, alpha in ((left, alphas[0]), (right, alphas[1])):
        draw.ellipse((centre - rx, GROUND - 6 - ry,
                      centre + rx, GROUND - 6 + ry),
                     fill=(0, 0, 0, int(alpha)))
    return layer.filter(ImageFilter.GaussianBlur(18))


def render_frame(shot: str, t: float, global_t: float, assets: dict,
                 timeline: dict, mode: str, alphas: dict) -> Image.Image:
    frame = assets["environment"].copy()
    actors = []
    for actor_id in ("julia", "volker"):
        pose, x = bf.performance(actor_id, shot, t, global_t, assets,
                                 timeline)
        actors.append((actor_id, pose, x))
    for actor_id, pose, x in actors:
        actor = assets["actors"][actor_id]
        if mode == "original":
            support = bf.walk_support(actor_id, shot, t)
            pose.rotations["__support__"] = support or "left"
            shadow = shadow_single(actor, pose, x)
        else:
            shadow = shadow_dual(actor, pose, x, alphas[actor_id][
                min(int(t * FPS), len(alphas[actor_id]) - 1)])
        frame = Image.alpha_composite(frame.convert("RGBA"),
                                      shadow).convert("RGB")
    for actor_id, pose, x in actors:
        actor = assets["actors"][actor_id]
        image = bf.render_actor(actor, pose, BUILD / f"{actor_id}-shadow.png")
        scale = actor["scale"] * 2
        paste_y = GROUND - 470 * scale
        paste_x = x - 256 * scale
        frame.paste(image, (round(paste_x), round(paste_y)), image)
    zoom, center = bf.camera_for(shot, t)
    return bf.crop_stage(frame, zoom, center)


def encode(frames: Path, out: Path, count: int) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
         "-crf", "18", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-800:])


def add_audio(silent: Path, out: Path, duration: float) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(silent), "-i",
         str(REPO / "productions" / "vp-01" / "audio" / "s1-mix.wav"),
         "-t", str(duration), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])


def metrics(traj: dict, alphas: list[tuple[float, float]],
            scale: float) -> dict:
    original_centres = []
    dual_centres = []
    for frame, (la, ra) in zip(traj["frames"], alphas):
        left = foot_ankle("left", frame.pose.rotations)
        right = foot_ankle("right", frame.pose.rotations)
        lc = frame.x + (left[0] - 256.0) * scale
        rc = frame.x + (right[0] - 256.0) * scale
        support = lc if frame.stance == "left" else rc
        original_centres.append(support)
        dual_centres.append((lc * la + rc * ra) / (la + ra))
    def jumps(values):
        return [abs(b - a) for a, b in zip(values, values[1:])]
    return {
        "original_max_jump_px": round(max(jumps(original_centres)), 2),
        "dual_max_jump_px": round(max(jumps(dual_centres)), 2),
        "original_mean_jump_px": round(sum(jumps(original_centres)) /
                                       len(jumps(original_centres)), 2),
        "dual_mean_jump_px": round(sum(jumps(dual_centres)) /
                                   len(jumps(dual_centres)), 2),
        "support_switch_frames": [frame.frame for frame in traj["frames"]
                                  if frame.frame and
                                  frame.stance != traj["frames"][frame.frame - 1].stance],
    }


def main() -> int:
    for directory in (CLIPS, REPORTS, BUILD):
        directory.mkdir(parents=True, exist_ok=True)
    assets = bf.load_assets()
    timeline = bf.build_timeline(assets)
    shot = next(item for item in timeline["shots"] if item["id"] == "s1")
    alphas = {
        "julia": alpha_trajectory(bf.WALK_S1_J),
        "volker": alpha_trajectory(bf.WALK_S1_V),
    }
    count = int(round(shot["duration"] * FPS))
    started = time.time()
    for mode in ("original", "dual"):
        frames = BUILD / f"shadow-{mode}"
        frames.mkdir(parents=True, exist_ok=True)
        for index in range(count):
            t = index / FPS
            render_frame("s1", t, shot["start_s"] + t, assets, timeline,
                         mode, alphas).save(
                frames / f"frame_{index + 1:04d}.png")
        silent = CLIPS / f"corridor-shadow-{mode}-silent.mp4"
        encode(frames, silent, count)
        out = CLIPS / f"corridor-shadow-{mode}.mp4"
        add_audio(silent, out, shot["duration"])
        silent.unlink()
        shutil.rmtree(frames)
    jm = metrics(bf.WALK_S1_J, alphas["julia"], bf.JULIA_SCALE)
    vm = metrics(bf.WALK_S1_V, alphas["volker"], bf.VOLKER_SCALE)
    canvas = Image.new("RGB", (2 * 650, 590), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    for index, (label, name) in enumerate((("Original support shadow", "original"),
                                           ("Dual contact shadow", "dual"))):
        still = REPORTS / f"shadow-{name}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", "1.0", "-i",
                        str(CLIPS / f"corridor-shadow-{name}.mp4"),
                        "-frames:v", "1", str(still), "-loglevel", "error"],
                       check=True)
        image = Image.open(still).convert("RGB").resize((620, 349),
                                                        Image.LANCZOS)
        canvas.paste(image, (index * 650 + 15, 45))
        draw.text((index * 650 + 15, 14), label, fill=(232, 238, 244),
                  font=font)
    comparison = REPORTS / "contact-shadow-comparison.png"
    canvas.save(comparison)
    record = {
        "schema_version": "vm-01-contact-shadow/0.1",
        "shot": "s1",
        "original_clip": "clips/corridor-shadow-original.mp4",
        "dual_clip": "clips/corridor-shadow-dual.mp4",
        "original_sha256": sha(CLIPS / "corridor-shadow-original.mp4"),
        "dual_sha256": sha(CLIPS / "corridor-shadow-dual.mp4"),
        "julia": jm,
        "volker": vm,
        "comparison": "reports/contact-shadow-comparison.png",
        "comparison_sha256": sha(comparison),
        "wall_s": round(time.time() - started, 2),
        "note": "dual contributions reduce the support-switch jump; they are "
                "not physical light transport and the original correction is "
                "retained",
    }
    (VM / "contact-shadow.json").write_text(json.dumps(record, indent=2) +
                                            "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
