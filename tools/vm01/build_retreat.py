"""VM-01: revised Awakening retreat using direction-aware backward stepping."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
CLIPS = VM / "clips"
REPORTS = VM / "reports"
BUILD = VM / "build"
sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs06a"))
sys.path.insert(0, str(REPO / "tools" / "vs07"))
import build_film as bf  # noqa: E402
import build_candidates as bc  # noqa: E402
import build_hybrid as bh  # noqa: E402

from video_harness.vector_motion import idle_pose, merge_pose, simulate_walk  # noqa: E402

FPS = 30
DURATION = 4.0
MAYA_X = bf.MAYA_START_X
RETREAT_S = 0.95
WALK = simulate_walk(MAYA_X, RETREAT_S, cycle_s=4.0, direction=-1)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def maya_pose(t: float):
    if t < 0.1:
        pose = idle_pose(t, gaze=(2.2, 1.0))
        pose.expression = "concerned"
        pose.rotations["head-joint"] = -4.0
        return pose, MAYA_X
    if t < 0.1 + RETREAT_S:
        frame = WALK["frames"][min(int((t - 0.1) * FPS),
                                   len(WALK["frames"]) - 1)]
        pose = frame.pose.model_copy(deep=True)
        pose.expression = "concerned"
        pose.gaze = [2.2, 1.0]
        pose.rotations["head-joint"] = -5.0
        return pose, frame.x
    last = WALK["frames"][-1]
    settle = min(1.0, (t - 0.1 - RETREAT_S) / 0.4)
    pose = merge_pose(last.pose, idle_pose(t, gaze=(2.2, 1.0)), settle)
    pose.expression = "concerned"
    pose.rotations["head-joint"] = -5.0
    return pose, last.x


def render_frame(t: float, maya, theo, terminals, bg, mask, dialogue):
    frame = bg.copy()
    maya_pose_value, maya_x = maya_pose(t)
    theo_pose, theo_x, _ = bc.performance_pose(
        "theo", "s6", t, False, dialogue, bc.LINE_START)
    for actor, pose, x in (("maya", maya_pose_value, maya_x),
                           ("theo", theo_pose, theo_x)):
        frame = Image.alpha_composite(
            frame.convert("RGBA"),
            bh.shadow_layer(x, bf.MAYA_SCALE if actor == "maya"
                            else bf.THEO_SCALE)).convert("RGB")
    terminal = terminals[bh.terminal_state("s6", t)].resize(
        (614, 614), Image.LANCZOS)
    frame.paste(terminal, (1940, 510), terminal)
    for actor, pose, x in (("maya", maya_pose_value, maya_x),
                           ("theo", theo_pose, theo_x)):
        if actor == "maya":
            rig, svg, scale, paste_y = maya
        else:
            rig, svg, scale, paste_y = theo
        image = bf.render_actor(rig, svg, pose, scale * 2,
                                BUILD / "actor.png")
        frame.paste(image, (round(x * 2), round(paste_y * 2)), image)
    fg = frame.convert("RGBA")
    layer = bg.convert("RGBA")
    layer.putalpha(mask)
    frame = Image.alpha_composite(fg, layer).convert("RGB")
    zoom, center = bh.camera("s6", t)
    return bh.crop_stage(frame, zoom, center)


def encode(frames: Path, out: Path, count: int) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
         "-crf", "18", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-800:])


def main() -> int:
    for directory in (CLIPS, REPORTS, BUILD):
        directory.mkdir(parents=True, exist_ok=True)
    maya, theo, terminals, _large, dialogue, bg, mask = bh.load_all()
    original = REPO / "productions" / "awakening-hybrid-v2" / "shots" / "shot-6.mp4"
    original_silent = CLIPS / "awakening-retreat-original-silent.mp4"
    shutil.copy2(original, original_silent)
    audio = REPO / "productions" / "awakening-hybrid-v2" / "assets" / "audio" / "scene-6-mix.wav"
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(original_silent), "-i", str(audio), "-t",
         str(DURATION), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", str(CLIPS / "awakening-retreat-original.mp4")],
        capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    original_silent.unlink()
    frames = BUILD / "retreat"
    frames.mkdir(parents=True, exist_ok=True)
    count = int(DURATION * FPS)
    for index in range(count):
        render_frame(index / FPS, maya, theo, terminals, bg, mask,
                     dialogue).save(frames / f"frame_{index + 1:04d}.png")
    silent = CLIPS / "awakening-retreat-revised-silent.mp4"
    encode(frames, silent, count)
    revised = CLIPS / "awakening-retreat-revised.mp4"
    audio = REPO / "productions" / "awakening-hybrid-v2" / "assets" / "audio" / "scene-6-mix.wav"
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(silent), "-i", str(audio), "-t",
         str(DURATION), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", str(revised)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])
    silent.unlink()
    # Comparison stills at the start, mid-step and settle.
    labels = [("Original", CLIPS / "awakening-retreat-original.mp4"),
              ("Direction-aware", revised)]
    canvas = Image.new("RGB", (2 * 650, 3 * 390), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 18)
    for row, seconds in enumerate((0.2, 0.8, 2.0)):
        for col, (label, path) in enumerate(labels):
            still = REPORTS / f"retreat-{row}-{col}.png"
            subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i",
                            str(path), "-frames:v", "1", str(still),
                            "-loglevel", "error"], check=True)
            image = Image.open(still).convert("RGB").resize((620, 349),
                                                            Image.LANCZOS)
            x = col * 650 + 15
            y = row * 390 + 35
            canvas.paste(image, (x, y))
            draw.text((x, y - 24), f"{label}  {seconds:.1f}s",
                      fill=(232, 238, 244), font=font)
    comparison = REPORTS / "awakening-retreat-comparison.png"
    canvas.save(comparison)
    metrics = {
        "schema_version": "vm-01-retreat/0.1",
        "original_clip": "clips/awakening-retreat-original.mp4",
        "revised_clip": "clips/awakening-retreat-revised.mp4",
        "original_sha256": sha(CLIPS / "awakening-retreat-original.mp4"),
        "revised_sha256": sha(revised),
        "duration_s": DURATION,
        "retreat_px": round(WALK["final_x"] - MAYA_X, 3),
        "cycle_s": 4.0,
        "slide_max_px": WALK["slide_max_px"],
        "penetration_max_px": WALK["penetration_max_px"],
        "swing_lift_max_px": WALK["swing_lift_max_px"],
        "root_speed_mean_px_s": WALK["root_speed_mean_px_s"],
        "comparison": "reports/awakening-retreat-comparison.png",
        "comparison_sha256": sha(comparison),
        "note": "direction-aware backward step; facing artwork unchanged; "
                "no reverse root slide",
    }
    (VM / "retreat.json").write_text(json.dumps(metrics, indent=2) + "\n",
                                     encoding="utf-8")
    shutil.rmtree(frames)
    print(json.dumps(metrics, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
