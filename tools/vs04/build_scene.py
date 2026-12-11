"""VS-04 production: articulated vector actor performance (12 s)."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from video_harness.compiler import SapiSpeech
from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text, validate_svg_text,
                                  write_svg_text)
from video_harness.vector_actor import ActorRig, evaluate_pose, pose_fingerprint
from video_runtime.cinematic import WorldState
from video_runtime.models import (Canvas, Layer, LayerKind, Scene,
                                  VideoProject)
from video_runtime.rendering import render_project
import poses

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "examples" / "harness" / "vector-actor"
ASSETS = OUT / "assets"
FRAMES = OUT / "frames"
SHOTS = ASSETS / "shots"
ENV = REPO / "examples" / "harness" / "vector-synthesis" / "assets" / "environment-lab.png"
TERMINAL_SRC = REPO / "build" / "vs03r" / "generated" / "constrained" / "terminal.svg"
FPS = 30
SHOT_S = 4.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def map_from_groups(svg: str, asset_id: str) -> VectorComponentMap:
    root = ET.fromstring(svg)
    components: list[VectorComponent] = []

    def walk(node, parent: str | None) -> None:
        for child in list(node):
            tag = child.tag.rsplit("}", 1)[-1]
            cid = child.get("id")
            if tag == "g" and cid:
                components.append(VectorComponent(id=cid, group_id=cid,
                                                  parent=parent, role=cid))
                walk(child, cid)
            else:
                walk(child, parent)

    walk(root, None)
    return VectorComponentMap(asset_id=asset_id, version="v1",
                              source_sha256=sha256_text(svg),
                              components=components)


def prepare_terminal() -> tuple[Path, Path]:
    svg = TERMINAL_SRC.read_text(encoding="utf-8")
    mapping = map_from_groups(svg, "VS04-TERMINAL")
    for element_id in ("background", "lab-wall", "wall-panel-a",
                       "wall-panel-b", "wall-panel-c", "floor-shadow"):
        mapping.components.append(VectorComponent(
            id=element_id, group_id=element_id, role=element_id))
    clean = svg
    clean_map = mapping
    for element_id in ("background", "lab-wall", "wall-panel-a",
                       "wall-panel-b", "wall-panel-c", "floor-shadow"):
        step = apply_vector_revision(clean, clean_map, VectorRevision(
            asset_id="VS04-TERMINAL", component_id=element_id,
            op="visibility", params={"visible": False},
            rationale=f"remove {element_id} from production terminal"))
        if not step.ok:
            raise SystemExit(f"terminal {element_id} failed: {step.errors}")
        clean = step.svg
        clean_map = clean_map.model_copy(
            update={"source_sha256": sha256_text(clean)})
    ready = apply_vector_revision(clean, clean_map, VectorRevision(
        asset_id="VS04-TERMINAL", component_id="screen-group",
        op="update_text", params={"element_id": "screen-text", "text": "OK"},
        rationale="terminal state after control press"))
    if not ready.ok:
        raise SystemExit(f"terminal state failed: {ready.errors}")
    write_svg_text(ASSETS / "terminal-signal.svg", clean)
    write_svg_text(ASSETS / "terminal-ready.svg", ready.svg)
    render_svg(ASSETS / "terminal-signal.svg", ASSETS / "terminal-signal.png",
               size=(512, 512))
    render_svg(ASSETS / "terminal-ready.svg", ASSETS / "terminal-ready.png",
               size=(512, 512))
    return ASSETS / "terminal-signal.png", ASSETS / "terminal-ready.png"


def composite(environment: Image.Image, terminal: Image.Image | None,
              actor: Image.Image, actor_x: float,
              terminal_x: float = 820, terminal_y: float = 300) -> Image.Image:
    frame = environment.copy()
    if terminal is not None:
        term = terminal.resize((300, 300), Image.LANCZOS)
        frame.paste(term, (int(terminal_x), int(terminal_y)), term)
    actor = actor.resize((360, 360), Image.LANCZOS)
    frame.paste(actor, (int(actor_x), 150), actor)
    return frame


def render_frame(rig_svg: str, rig: ActorRig, pose, actor_x: float,
                 environment: Image.Image, terminal: Image.Image,
                 frame_path: Path) -> str:
    svg = evaluate_pose(rig_svg, rig, pose)
    actor_svg = OUT / "frames" / f"{frame_path.stem}.svg"
    write_svg_text(actor_svg, svg)
    actor_png = render_svg(actor_svg, OUT / "frames" / f"{frame_path.stem}-actor.png",
                           size=(512, 512))
    actor = Image.open(actor_png).convert("RGBA")
    frame = composite(environment, terminal, actor, actor_x)
    frame.save(frame_path)
    return pose_fingerprint(svg)


def encode_frames(frame_dir: Path, output: Path, count: int) -> float:
    started = time.time()
    completed = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frame_dir / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         str(output)], capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise SystemExit(f"encode failed: {completed.stderr[-500:]}")
    return round(time.time() - started, 2)


def main() -> int:
    for directory in (ASSETS, FRAMES, SHOTS):
        directory.mkdir(parents=True, exist_ok=True)
    started = time.time()
    rig = ActorRig.model_validate_json(
        (ASSETS / "rig.json").read_text(encoding="utf-8"))
    rig_svg = (ASSETS / "engineer-rig.svg").read_text(encoding="utf-8")
    signal_png, ready_png = prepare_terminal()
    signal = Image.open(signal_png).convert("RGBA")
    ready = Image.open(ready_png).convert("RGBA")
    environment = Image.open(ENV).convert("RGB")
    shutil.copy2(ENV, ASSETS / "environment-lab.png")

    # Continuous walk demonstration (2 s, actor in place + environment).
    walk_dir = FRAMES / "walk"
    walk_dir.mkdir(parents=True, exist_ok=True)
    walk_started = time.time()
    hashes = []
    for index in range(60):
        t = index / FPS
        hashes.append(render_frame(
            rig_svg, rig, poses.walk(t * 0.7), 460,
            environment, signal, walk_dir / f"frame_{index + 1:04d}.png"))
    walk_encode = encode_frames(walk_dir, OUT / "walk-demo.mp4", 60)
    walk_wall = round(time.time() - walk_started, 2)

    # Three 4-second shots.
    shot_walls = []
    for shot_index in range(3):
        shot_dir = FRAMES / f"shot{shot_index + 1}"
        shot_dir.mkdir(parents=True, exist_ok=True)
        shot_started = time.time()
        for index in range(int(SHOT_S * FPS)):
            t = index / FPS
            if shot_index == 0:
                actor_x = 100 + (540 - 100) * (t / SHOT_S)
                pose = poses.walk(t * 0.8)
                terminal = signal
            elif shot_index == 1:
                actor_x = 540
                if t < 1.6:
                    pose = poses.idle(t)
                elif t < 2.6:
                    pose = poses.concerned()
                else:
                    pose = poses.reach()
                terminal = signal if t < 3.2 else ready
            else:
                actor_x = 540
                pose = poses.surprised() if t < 0.8 else poses.speaking(t)
                terminal = ready
            render_frame(rig_svg, rig, pose, actor_x, environment, terminal,
                         shot_dir / f"frame_{index + 1:04d}.png")
        shot_path = SHOTS / f"shot{shot_index + 1}.mp4"
        encode_frames(shot_dir, shot_path, int(SHOT_S * FPS))
        shot_walls.append(round(time.time() - shot_started, 2))

    # Speech for shot 3.
    voice = SapiSpeech(OUT / ".compiler")
    voice_path = ASSETS / "voice-line.wav"
    voice_s = voice.synthesize("It answered.", voice="Microsoft David Desktop",
                               rate=2, dest=voice_path)

    # Canonical final assembly through VideoProject.
    project = VideoProject(
        title="VS-04 Articulated Engineer Performance",
        canvas=Canvas(width=1280, height=720, fps=FPS),
        scenes=[
            Scene(id="vs04-enter", duration=4.0, layers=[
                Layer(id="s1-video", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot1.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s1-caption", kind=LayerKind.TEXT, start=0.3,
                      duration=3.4, text="The engineer enters the laboratory.",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs04-examine", duration=4.0, layers=[
                Layer(id="s2-video", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot2.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s2-caption", kind=LayerKind.TEXT, start=0.3,
                      duration=3.4,
                      text="He examines the display, hesitates, then reaches for the control.",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs04-react", duration=4.0, layers=[
                Layer(id="s3-video", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot3.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s3-voice", kind=LayerKind.AUDIO, start=0.8,
                      duration=voice_s, source="assets/voice-line.wav",
                      volume=1.0),
                Layer(id="s3-caption", kind=LayerKind.TEXT, start=0.3,
                      duration=3.4, text="It responds. \"It answered.\"",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
        ])
    project_path = OUT / "project.json"
    write_svg_text(project_path, project.model_dump_json(indent=2) + "\n")
    render_started = time.time()
    film = OUT / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=OUT)
    final_wall = round(time.time() - render_started, 2)
    film_repro = OUT / "film-repro.mp4"
    render_project(project, film_repro, renderer="ffmpeg", source_root=OUT)
    film_identical = sha(film) == sha(film_repro)
    if film_identical:
        film_repro.unlink()
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-show_entries", "stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True).stdout)

    initial = WorldState(objects={"terminal-control": {
        "holder": None, "surface": "terminal", "position": [0.75, 0.0, 0.6]}})
    pressed = initial.pickup("terminal-control", "engineer")
    released = pressed.release("terminal-control", "terminal",
                               [0.75, 0.0, 0.6])
    world = {"initial": initial.model_dump(), "pressed": pressed.model_dump(),
             "released": released.model_dump(),
             "semantics": "symbolic press; visible hand reach is approximate"}

    manifest = {
        "schema_version": "vs-04-production/0.1",
        "actor": "CHAR-VS04-ENGINEER",
        "rig": {"path": "assets/engineer-rig.svg",
                "sha256": rig.source_sha256,
                "joints": len(rig.joints)},
        "source_artwork": {"path": "assets/source-engineer.svg",
                           "sha256": sha(ASSETS / "source-engineer.svg")},
        "frames": {"walk": 60, "shots": 3, "per_shot": 120, "fps": FPS,
                   "total": 360},
        "films": {"walk": {"path": "walk-demo.mp4",
                           "sha256": sha(OUT / "walk-demo.mp4")},
                  "final": {"path": "film.mp4",
                            "sha256": sha(film),
                            "size_bytes": film.stat().st_size,
                            "probe": probe,
                            "render_wall_s": final_wall,
                            "reproducible": film_identical}},
        "timings_s": {"walk_generation": walk_wall,
                      "walk_encode": walk_encode,
                      "shots_generation": shot_walls,
                      "final_render": final_wall,
                      "build_total": round(time.time() - started, 2)},
        "pose_hash_sample": hashes[:3],
        "world_state": world,
        "speech": {"voice": "Microsoft David Desktop",
                   "measured_s": voice_s, "text": "It answered.",
                   "note": "approximate mouth opening; no lip-sync claim"},
        "limitations": [
            "2D cutout rig, not skeletal/mesh",
            "arm/leg pivots are approximate; shoulder/hip seams can appear",
            "speaking is approximate mouth opening, not lip-sync",
            "terminal control interaction is symbolic + visible hand reach",
        ],
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps({
        "film": manifest["films"]["final"],
        "walk": manifest["films"]["walk"],
        "timings": manifest["timings_s"],
        "reproducible": film_identical,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
