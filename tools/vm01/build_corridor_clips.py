"""VM-01: Corridor orientation, restaging and facial-performance clips."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
VP = REPO / "productions" / "vp-01"
CLIPS = VM / "clips"
REPORTS = VM / "reports"
BUILD = VM / "build"
SHOTS = VM / "shots"
AUDIO = VM / "audio"
sys.path.insert(0, str(REPO / "tools" / "vp01"))
import build_film as vp  # noqa: E402

from video_harness.performance_recipes import apply_recipe  # noqa: E402
from video_harness.vector import render_svg, write_svg_text  # noqa: E402
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose  # noqa: E402
from video_runtime.models import (Canvas, Layer, LayerKind, MediaFit, Scene,
                                  VideoProject)  # noqa: E402
from video_runtime.rendering import render_project  # noqa: E402

FPS = 30
GROUND = vp.GROUND


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_views() -> dict:
    manifest = json.loads((VM / "views.json").read_text(encoding="utf-8"))
    views = {}
    for view in manifest["views"]:
        rig = ActorRig.model_validate_json(
            (VM / view["rig"]).read_text(encoding="utf-8"))
        svg = (VM / view["svg"]).read_text(encoding="utf-8")
        views[view["view_id"]] = {"view": view, "rig": rig, "svg": svg}
    return views


def render_actor(actor: dict, pose: VectorPose, scale: float,
                 dest: Path) -> Image.Image:
    posed = evaluate_pose(actor["svg"], actor["rig"], pose)
    svg_path = dest.with_suffix(".svg")
    write_svg_text(svg_path, posed)
    target = (round(512 * scale * 2), round(512 * scale * 2))
    png = render_svg(svg_path, dest, size=target, timeout_s=60.0)
    return Image.open(png).convert("RGBA")


def encode(frames: Path, out: Path, count: int) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p",
         "-crf", "18", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-800:])


def add_audio(silent: Path, audio: Path, out: Path, duration: float) -> None:
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(silent), "-i", str(audio), "-t",
         str(duration), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", str(out)], capture_output=True, text=True)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-600:])


def ots_clip(assets: dict, views: dict) -> dict:
    julia = views["julia-rear"]
    volker = views["volker-front"]
    line13 = next(line for line in assets["dialogue"] if line["id"] == "d13")
    line14 = next(line for line in assets["dialogue"] if line["id"] == "d14")
    mini = {"dialogue": [
        {**line13, "start_s": 0.5,
         "end_s": 0.5 + line13["duration_s"]},
        {**line14, "start_s": 2.63,
         "end_s": 2.63 + line14["duration_s"]},
    ]}
    frames = BUILD / "ots"
    frames.mkdir(parents=True, exist_ok=True)
    count = int(round(7.0 * FPS))
    started = time.time()
    for index in range(count):
        t = index / FPS
        frame = assets["environment"].copy().convert("RGBA")
        # Background: Volker front, speaking d14.
        vpose = vp.volker_base(t, gaze=(-2.0, 0.5))
        vpose = apply_recipe(vpose, "attentive_listening", weight=0.5,
                             gaze=(-2.0, 0.5))
        vpose.rotations["head-joint"] = -1.0
        if t >= 2.5:
            vpose = apply_recipe(vpose, "concern", weight=0.55,
                                 gaze=(-2.0, 0.5))
        active = vp.active_line("volker", t, mini)
        mouth = vp.mouth_for(active, t)
        if mouth > 0:
            vpose.expression = "speaking"
            vpose.mouth_open = mouth
        vscale = 0.95
        vscale2 = vscale * 2
        vx = 1750.0
        frame = Image.alpha_composite(
            frame, vp.shadow_layer(
                {"scale": vscale}, vpose, vx)).convert("RGBA")
        vimage = render_actor(volker, vpose, vscale, BUILD / "ots-volker.png")
        vpaste_y = GROUND - 470 * vscale2
        frame.paste(vimage, (round(vx - 256 * vscale2),
                             round(vpaste_y)), vimage)
        # Foreground: Julia rear, a half-step from camera.
        jpose = VectorPose(rotations={"head-joint": 2.5,
                                      "torso-joint": 1.0},
                           expression="neutral", gaze=[2.0, 0.5])
        jscale = 1.8
        jscale2 = jscale * 2
        jimage = render_actor(julia, jpose, jscale, BUILD / "ots-julia.png")
        mask = Image.new("L", jimage.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rectangle((0, 0, jimage.width, 1000), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(45))
        alpha = ImageChops.multiply(jimage.getchannel("A"), mask)
        jimage.putalpha(alpha)
        jimage = jimage.filter(ImageFilter.GaussianBlur(1.2))
        jimage = ImageEnhance.Brightness(jimage).enhance(0.85)
        jx = 750.0
        jy = -78.0
        frame.paste(jimage, (round(jx - 256 * jscale2), round(jy)), jimage)
        cropped = vp.crop_stage(frame.convert("RGB"), 1.6, (1500, 650))
        cropped.save(frames / f"frame_{index + 1:04d}.png")
    silent = CLIPS / "corridor-ots-silent.mp4"
    encode(frames, silent, count)
    out = CLIPS / "corridor-ots.mp4"
    add_audio(silent, VP / "audio" / "s9-mix.wav", out, 7.0)
    silent.unlink()
    shutil.rmtree(frames)
    return {"clip": "clips/corridor-ots.mp4", "sha256": sha(out),
            "duration_s": 7.0, "wall_s": round(time.time() - started, 2),
            "foreground_view": "julia-rear", "background_view": "volker-front",
            "dialogue": ["d13", "d14"],
            "note": "genuine rear-view foreground; not a frontal crop"}


def restaged_s8(assets: dict, timeline: dict) -> dict:
    old_pos = dict(vp.POS)
    old_camera = vp.CAMERA["s8"]
    vp.POS.update({"julia": 1450.0, "volker": 1950.0})
    vp.CAMERA["s8"] = (1.35, (1700, 680))
    frames = BUILD / "restaged-s8"
    frames.mkdir(parents=True, exist_ok=True)
    shot = next(item for item in timeline["shots"] if item["id"] == "s8")
    count = int(round(shot["duration"] * FPS))
    started = time.time()
    try:
        for index in range(count):
            t = index / FPS
            vp.render_frame("s8", t, shot["start_s"] + t, assets,
                            timeline).save(
                frames / f"frame_{index + 1:04d}.png")
    finally:
        vp.POS.clear()
        vp.POS.update(old_pos)
        vp.CAMERA["s8"] = old_camera
    silent = CLIPS / "corridor-restaged-s8-silent.mp4"
    encode(frames, silent, count)
    out = CLIPS / "corridor-restaged-s8.mp4"
    add_audio(silent, VP / "audio" / "s8-mix.wav", out, shot["duration"])
    silent.unlink()
    shutil.rmtree(frames)
    before_gap = 350.0 - (360 - 256) * 1.6 - (256 - 152) * 1.8
    after_gap = 500.0 - (360 - 256) * 1.6 - (256 - 152) * 1.8
    return {"clip": "clips/corridor-restaged-s8.mp4", "sha256": sha(out),
            "duration_s": shot["duration"],
            "wall_s": round(time.time() - started, 2),
            "centres_before": [1500.0, 1850.0],
            "centres_after": [1450.0, 1950.0],
            "body_edge_gap_before_px": round(before_gap, 1),
            "body_edge_gap_after_px": round(after_gap, 1),
            "method": "cut-based restaging; no lateral foot-slide claim"}


def facial_clip(assets: dict, recipe_id: str) -> dict:
    line = next(line for line in assets["dialogue"] if line["id"] == "d02")
    mini = {"dialogue": [{**line, "start_s": 0.6,
                          "end_s": 0.6 + line["duration_s"]}]}
    frames = BUILD / f"facial-{recipe_id}"
    frames.mkdir(parents=True, exist_ok=True)
    count = int(round(9.5 * FPS))
    started = time.time()
    for index in range(count):
        t = index / FPS
        pose = vp.julia_base(t, gaze=(2.0, 0.5))
        pose = apply_recipe(pose, recipe_id, weight=1.0, gaze=(2.0, 0.5))
        active = vp.active_line("julia", t, mini)
        mouth = vp.mouth_for(active, t)
        if mouth > 0:
            pose.expression = "speaking"
            pose.mouth_open = mouth
        frame = assets["environment"].copy().convert("RGBA")
        frame = Image.alpha_composite(
            frame, vp.shadow_layer(
                {"scale": 0.80}, pose, 1500.0)).convert("RGB")
        image = render_actor(assets["actors"]["julia"], pose, 0.80,
                             BUILD / "facial-actor.png")
        paste_y = GROUND - 470 * 1.6
        frame.paste(image, (round(1500 - 256 * 1.6), round(paste_y)), image)
        vp.crop_stage(frame, 2.6, (1500, 580)).save(
            frames / f"frame_{index + 1:04d}.png")
    silent = CLIPS / f"corridor-facial-{recipe_id}-silent.mp4"
    encode(frames, silent, count)
    out = CLIPS / f"corridor-facial-{recipe_id}.mp4"
    add_audio(silent, VP / "audio" / "s2-mix.wav", out, 9.5)
    silent.unlink()
    shutil.rmtree(frames)
    return {"clip": f"clips/corridor-facial-{recipe_id}.mp4",
            "sha256": sha(out), "duration_s": 9.5,
            "wall_s": round(time.time() - started, 2),
            "recipe": recipe_id, "dialogue": "d02"}


def comparison_sheet(ots: dict, restaged: dict, facial: list[dict]) -> dict:
    canvas = Image.new("RGB", (3 * 650, 2 * 390), (15, 20, 27))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("arial.ttf", 17)
    rows = [
        ("Original s9 medium", CLIPS / "corridor-original-s9.mp4", 1.0),
        ("New over-the-shoulder", CLIPS / "corridor-ots.mp4", 1.0),
        ("Original s8 two-shot", CLIPS / "corridor-original-s8.mp4", 3.0),
        ("Restaged s8", CLIPS / "corridor-restaged-s8.mp4", 3.0),
        ("Facial: analytical", CLIPS / "corridor-facial-analytical_composure.mp4", 4.0),
        ("Facial: unease", CLIPS / "corridor-facial-growing_unease.mp4", 4.0),
    ]
    for index, (label, path, seconds) in enumerate(rows):
        still = REPORTS / f"comparison-{index}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i", str(path),
                        "-frames:v", "1", str(still), "-loglevel", "error"],
                       check=True)
        image = Image.open(still).convert("RGB").resize((620, 349),
                                                        Image.LANCZOS)
        x = (index % 3) * 650 + 15
        y = (index // 3) * 390 + 35
        canvas.paste(image, (x, y))
        draw.text((x, y - 24), label, fill=(232, 238, 244), font=font)
    path = REPORTS / "corridor-comparisons.png"
    canvas.save(path)
    return {"path": "reports/corridor-comparisons.png", "sha256": sha(path)}


def build_revised_film() -> dict:
    SHOTS.mkdir(parents=True, exist_ok=True)
    AUDIO.mkdir(parents=True, exist_ok=True)
    for index in (1, 2, 3, 4, 5, 6, 7, 10, 11):
        shutil.copy2(VP / "shots" / "corrected" / f"s{index}.mp4",
                     SHOTS / f"s{index}.mp4")
    shutil.copy2(CLIPS / "corridor-restaged-s8.mp4", SHOTS / "s8.mp4")
    shutil.copy2(CLIPS / "corridor-ots.mp4", SHOTS / "s9.mp4")
    for index in range(1, 12):
        shutil.copy2(VP / "audio" / f"s{index}-mix.wav",
                     AUDIO / f"s{index}-mix.wav")
    timeline = json.loads((VP / "timeline.json").read_text(encoding="utf-8"))
    scenes = []
    for shot in timeline["shots"]:
        scenes.append(Scene(
            id=shot["id"], duration=shot["duration"],
            layers=[
                Layer(id=f"{shot['id']}-video", kind=LayerKind.VIDEO,
                      duration=shot["duration"],
                      source=f"shots/{shot['id']}.mp4", fit=MediaFit.COVER,
                      properties={"width": 1280, "height": 720}),
                Layer(id=f"{shot['id']}-audio", kind=LayerKind.AUDIO,
                      duration=shot["duration"],
                      source=f"audio/{shot['id']}-mix.wav",
                      fit=MediaFit.CONTAIN),
            ]))
    project = VideoProject(
        title="The Corridor — VM-01 revised",
        canvas=Canvas(width=1280, height=720, fps=30),
        scenes=scenes,
        metadata={"production_id": "vm-01-corridor-revised",
                  "base": "vp-01/film-corrected.mp4",
                  "changes": ["s8 cut-based restaging",
                              "s9 rear-view over-the-shoulder"],
                  "no_generative_video": True})
    (VM / "project-revised.json").write_text(
        project.model_dump_json(indent=2) + "\n", encoding="utf-8")
    out = VM / "film-revised.mp4"
    render_project(project, out, renderer="ffmpeg", source_root=VM)
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_type,codec_name,width,height",
         "-of", "json", str(out)], capture_output=True, text=True, check=True)
    return {"film": "film-revised.mp4", "sha256": sha(out),
            "bytes": out.stat().st_size,
            "duration_s": timeline["duration_s"],
            "media_probe": json.loads(probe.stdout)}


def main() -> int:
    for directory in (CLIPS, REPORTS, BUILD):
        directory.mkdir(parents=True, exist_ok=True)
    assets = vp.load_assets()
    timeline = vp.build_timeline(assets)
    views = load_views()
    # Retain matched originals.
    shutil.copy2(VP / "shots" / "corrected" / "s9.mp4",
                 CLIPS / "corridor-original-s9.mp4")
    shutil.copy2(VP / "shots" / "corrected" / "s8.mp4",
                 CLIPS / "corridor-original-s8.mp4")
    ots = ots_clip(assets, views)
    restaged = restaged_s8(assets, timeline)
    facial = [facial_clip(assets, recipe) for recipe in
              ("analytical_composure", "growing_unease",
               "concealed_disagreement")]
    sheet = comparison_sheet(ots, restaged, facial)
    revised = build_revised_film()
    record = {
        "schema_version": "vm-01-corridor-clips/0.1",
        "ots": ots,
        "restaged_s8": restaged,
        "facial": facial,
        "comparison": sheet,
        "revised_film": revised,
        "original_s8_sha256": sha(CLIPS / "corridor-original-s8.mp4"),
        "original_s9_sha256": sha(CLIPS / "corridor-original-s9.mp4"),
    }
    (VM / "corridor-clips.json").write_text(json.dumps(record, indent=2) +
                                            "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
