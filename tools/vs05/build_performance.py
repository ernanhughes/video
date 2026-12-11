"""VS-05 production: contact-constrained walk, IK press, audio-driven mouth.

The scene is rebuilt entirely from committed sources and the rig/IK/performance
code in this repository. Intermediate frames are build artifacts, not inputs.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

from video_harness.compiler import SapiSpeech
from video_harness.vector import (VectorComponent, VectorComponentMap,
                                  VectorRevision, apply_vector_revision,
                                  render_svg, sha256_text, write_svg_text)
from video_harness.vector_actor import ActorRig, VectorPose, evaluate_pose
from video_harness.vector_ik import IKResult, solve_two_link
from video_harness.vector_performance import (contact_satisfied,
                                              mouth_open_from_level,
                                              read_wav_envelope)
from video_runtime.cinematic import WorldState
from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "examples" / "harness" / "vector-actor"
V2 = BASE / "v2"
ASSETS = V2 / "assets"
OUT = V2 / "production"
FRAMES = OUT / "frames"
SHOTS = ASSETS / "shots"
ENV = REPO / "examples" / "harness" / "vector-synthesis" / "assets" / "environment-lab.png"
TERMINAL_SRC = ASSETS / "source-terminal.svg"
VOICE = ASSETS / "voice-line.wav"
FPS = 30
SHOT_S = 4.0

# Staging: actor feet and terminal base share one ground line.
GROUND_Y = 470.0
ACTOR_Y = 0
TERM_SCALE = 0.62
TERM_OFFSET_X = 250.0
TERM_HEIGHT = 512 * TERM_SCALE
TERM_Y = GROUND_Y - TERM_HEIGHT
TARGET_LOCAL = (400.0, 285.0)
SHOE_SOLE_OFFSET = 14.0
GROUND_ANKLE_LOCAL = GROUND_Y - SHOE_SOLE_OFFSET
WALK_START_X = 100.0
WALK_CYCLE_S = 1.6
CONTACT_TOLERANCE_PX = 2.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def map_from_groups(svg: str, asset_id: str) -> VectorComponentMap:
    root = ET.fromstring(svg)
    components: list[VectorComponent] = []

    def walk(node, parent):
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


def prepare_terminal() -> tuple[Path, Path, list[dict]]:
    svg = TERMINAL_SRC.read_text(encoding="utf-8")
    mapping = map_from_groups(svg, "VS05-TERMINAL")
    backdrop = ("background", "lab-wall", "wall-panel-a", "wall-panel-b",
                "wall-panel-c", "floor-shadow")
    for element_id in backdrop:
        mapping.components.append(VectorComponent(
            id=element_id, group_id=element_id, role=element_id))
    revisions: list[dict] = []
    clean = svg
    clean_map = mapping
    for element_id in backdrop:
        step = apply_vector_revision(
            clean, clean_map, VectorRevision(
                asset_id="VS05-TERMINAL", component_id=element_id,
                op="visibility", params={"visible": False},
                rationale=f"remove {element_id} from performance terminal"))
        if not step.ok:
            raise SystemExit(f"terminal {element_id}: {step.errors}")
        revisions.append({"op": "visibility", "component": element_id,
                          "visible": False})
        clean = step.svg
        clean_map = clean_map.model_copy(
            update={"source_sha256": sha256_text(clean)})
    layout = apply_vector_revision(
        clean, clean_map, VectorRevision(
            asset_id="VS05-TERMINAL", component_id="screen-group",
            op="set_text_layout",
            params={"element_id": "screen-text", "x": 256, "y": 200,
                    "font_size": 30, "text_anchor": "middle"},
            rationale="deterministic screen-text layout correction"))
    if not layout.ok:
        raise SystemExit(f"terminal layout: {layout.errors}")
    revisions.append({"op": "set_text_layout", "component": "screen-group",
                      "x": 256, "y": 200, "font_size": 30})
    clean = layout.svg
    clean_map = clean_map.model_copy(
        update={"source_sha256": sha256_text(clean)})
    ready = apply_vector_revision(
        clean, clean_map, VectorRevision(
            asset_id="VS05-TERMINAL", component_id="screen-group",
            op="update_text", params={"element_id": "screen-text", "text": "OK"},
            rationale="terminal state after geometric contact"))
    if not ready.ok:
        raise SystemExit(f"terminal state: {ready.errors}")
    revisions.append({"op": "update_text", "component": "screen-group",
                      "text": "OK"})
    write_svg_text(ASSETS / "terminal-signal.svg", clean)
    write_svg_text(ASSETS / "terminal-ready.svg", ready.svg)
    render_svg(ASSETS / "terminal-signal.svg", ASSETS / "terminal-signal.png",
               size=(512, 512))
    render_svg(ASSETS / "terminal-ready.svg", ASSETS / "terminal-ready.png",
               size=(512, 512))
    return ASSETS / "terminal-signal.png", ASSETS / "terminal-ready.png", revisions


def ankle_local(side: str, rotations: dict[str, float]) -> tuple[float, float]:
    if side == "left":
        hip, upper, lower = (232.0, 300.0), (-6.0, 80.0), (-6.0, 76.0)
    else:
        hip, upper, lower = (280.0, 300.0), (6.0, 80.0), (6.0, 76.0)
    first = math.radians(rotations.get(f"leg-{side}-thigh", 0.0))
    second = math.radians(rotations.get(f"leg-{side}-shin", 0.0))

    def rotate(vector, angle):
        return (vector[0] * math.cos(angle) - vector[1] * math.sin(angle),
                vector[0] * math.sin(angle) + vector[1] * math.cos(angle))

    part_one = rotate(upper, first)
    part_two = rotate(lower, first + second)
    return (hip[0] + part_one[0] + part_two[0],
            hip[1] + part_one[1] + part_two[1])


def gait_pose(t: float) -> VectorPose:
    phase = (t / WALK_CYCLE_S) % 1.0
    p = (phase % 0.5) / 0.5
    stance = "left" if phase < 0.5 else "right"
    swing = "right" if stance == "left" else "left"
    stance_angle = -14.0 + 28.0 * p
    # Quintic ease keeps the swing foot near the ground at toe-off and
    # landing while still lifting it clearly through mid-swing.
    ease = 6 * p ** 5 - 15 * p ** 4 + 10 * p ** 3
    swing_angle = 14.0 - 28.0 * ease
    knee = -25.0 * math.sin(math.pi * p) ** 3
    arm = 8.0 * math.sin(2 * math.pi * phase)
    rotations = {
        f"leg-{stance}-thigh": stance_angle,
        f"leg-{stance}-shin": 0.0,
        f"foot-{stance}": -(stance_angle),
        f"leg-{swing}-thigh": swing_angle,
        f"leg-{swing}-shin": knee,
        f"foot-{swing}": -(swing_angle + knee),
        "arm-left-upper": arm,
        "arm-right-upper": -arm,
        "arm-left-fore": 10.0,
        "arm-right-fore": -10.0,
        "torso-joint": 1.0 * math.sin(2 * math.pi * p),
        "head-joint": -0.8 * math.sin(2 * math.pi * p),
    }
    return VectorPose(root=[0.0, 0.0], rotations=rotations,
                      expression="neutral", gaze=[0.0, 0.0])


def simulate_walk(duration: float) -> dict:
    x = WALK_START_X
    stance = None
    contact_x = None
    roots: list[float] = []
    trajectory: list[tuple[float, float, VectorPose]] = []
    contacts: list[dict] = []
    slides: list[float] = []
    vertical: list[float] = []
    swing_lifts: list[float] = []
    penetrations: list[float] = []
    previous_x = None
    speeds: list[float] = []
    trace_frames: list[dict] = []
    for index in range(int(duration * FPS)):
        t = index / FPS
        phase = (t / WALK_CYCLE_S) % 1.0
        side = "left" if phase < 0.5 else "right"
        pose = gait_pose(t)
        ankle = ankle_local(side, pose.rotations)
        if side != stance:
            stance = side
            contact_x = x + ankle[0]
            contacts.append({"frame": index, "time_s": round(t, 3),
                             "side": side, "x": round(contact_x, 3)})
        x = contact_x - ankle[0]
        root_y = GROUND_ANKLE_LOCAL - ankle[1]
        pose.root = [0.0, round(root_y, 3)]
        trajectory.append((round(x, 3), round(root_y, 3), pose))
        roots.append(root_y)
        slides.append(abs((x + ankle[0]) - contact_x))
        vertical.append(abs((root_y + ankle[1] + SHOE_SOLE_OFFSET) - GROUND_Y))
        swing = "right" if stance == "left" else "left"
        swing_ankle = ankle_local(swing, pose.rotations)
        swing_sole = root_y + swing_ankle[1] + SHOE_SOLE_OFFSET
        swing_lifts.append(max(0.0, GROUND_Y - swing_sole))
        penetrations.append(max(0.0, (root_y + ankle[1] + SHOE_SOLE_OFFSET)
                                - GROUND_Y))
        penetrations.append(max(0.0, swing_sole - GROUND_Y))
        trace_frames.append({
            "frame": index, "time_s": round(t, 4),
            "actor_x": round(x, 3), "root_y": round(root_y, 3),
            "stance": stance, "contact_x": round(contact_x, 3),
            "stance_ankle": [round(ankle[0], 3), round(ankle[1], 3)],
            "sole_y": round(root_y + ankle[1] + SHOE_SOLE_OFFSET, 3),
            "slide_px": round(abs((x + ankle[0]) - contact_x), 6),
            "swing_lift_px": round(max(0.0, GROUND_Y - swing_sole), 3),
        })
        if previous_x is not None:
            speeds.append(abs(x - previous_x) * FPS)
        previous_x = x
    final_x = trajectory[-1][0]
    return {
        "trajectory": trajectory,
        "contacts": contacts,
        "final_x": final_x,
        "root_y_min": min(roots),
        "root_y_max": max(roots),
        "slide_max_px": max(slides),
        "vertical_error_max_px": max(vertical),
        "swing_lift_max_px": max(swing_lifts),
        "penetration_max_px": max(penetrations),
        "root_speed_mean_px_s": (final_x - WALK_START_X) / duration,
        "root_speed_max_px_s": max(speeds),
        "duration_s": duration,
        "frames": len(trajectory),
        "trace_frames": trace_frames,
    }


def ik_reach(target: tuple[float, float], blend: float = 1.0) -> tuple[VectorPose, IKResult]:
    result = solve_two_link(
        (316.0, 192.0), target, 67.05, 63.15, elbow_up=True,
        rest_upper_deg=72.65, rest_lower_relative_deg=6.35,
        upper_limits=(-120, 95), lower_limits=(-145, 0),
        tolerance=CONTACT_TOLERANCE_PX)
    pose = VectorPose(rotations={
        "arm-right-upper": (result.upper_angle_deg or 0.0) * blend,
        "arm-right-fore": (result.lower_angle_deg or 0.0) * blend,
        "torso-joint": 3.0 * blend,
        "head-joint": 5.0 * blend,
    }, expression="concerned", gaze=[2.5, 1.5])
    return pose, result


def compose(env: Image.Image, terminal: Image.Image, actor: Image.Image,
            actor_x: float, term_x: float) -> Image.Image:
    frame = env.copy()
    term = terminal.resize((round(512 * TERM_SCALE), round(512 * TERM_SCALE)),
                           Image.LANCZOS)
    frame.paste(term, (round(term_x), round(TERM_Y)), term)
    actor = actor.resize((512, 512), Image.LANCZOS)
    frame.paste(actor, (round(actor_x), ACTOR_Y), actor)
    return frame


def render_frame(rig_svg, rig, pose, actor_x, env, terminal, path,
                 term_x: float) -> None:
    svg = evaluate_pose(rig_svg, rig, pose)
    svg_path = path.with_suffix(".svg")
    write_svg_text(svg_path, svg)
    actor_png = render_svg(svg_path, path.with_name(path.stem + "-actor.png"),
                           size=(512, 512))
    actor = Image.open(actor_png).convert("RGBA")
    compose(env, terminal, actor, actor_x, term_x).save(path)


def encode(frames: Path, out: Path, count: int) -> float:
    started = time.time()
    process = subprocess.run(
        ["ffmpeg", "-y", "-framerate", str(FPS), "-i",
         str(frames / "frame_%04d.png"), "-frames:v", str(count),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)],
        capture_output=True, text=True, check=False)
    if process.returncode != 0:
        raise SystemExit(process.stderr[-800:])
    return round(time.time() - started, 2)


def ensure_voice() -> tuple[float, list[float], str]:
    if not VOICE.exists() or os.environ.get("VS05_RESYNTH_VOICE") == "1":
        voice = SapiSpeech(OUT / ".compiler")
        voice.synthesize("It answered.", voice="Microsoft David Desktop",
                         rate=2, dest=VOICE)
        source = "synthesised in this build"
    else:
        source = "committed voice-line.wav reused for deterministic rebuild"
    duration, envelope = read_wav_envelope(VOICE, FPS)
    return duration, envelope, source


def correlation(xs: list[float], ys: list[float]) -> float:
    if len(xs) < 2 or len(xs) != len(ys):
        return 0.0
    mean_x = sum(xs) / len(xs)
    mean_y = sum(ys) / len(ys)
    cov = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    var_x = sum((x - mean_x) ** 2 for x in xs)
    var_y = sum((y - mean_y) ** 2 for y in ys)
    if var_x <= 0 or var_y <= 0:
        return 0.0
    return round(cov / math.sqrt(var_x * var_y), 4)


def main() -> int:
    for directory in (ASSETS, OUT, FRAMES, SHOTS):
        directory.mkdir(parents=True, exist_ok=True)
    started = time.time()
    rig = ActorRig.model_validate_json(
        (ASSETS / "rig-v2.json").read_text(encoding="utf-8"))
    rig_svg = (ASSETS / "engineer-rig-v2.svg").read_text(encoding="utf-8")
    signal_png, ready_png, revisions = prepare_terminal()
    signal = Image.open(signal_png).convert("RGBA")
    ready = Image.open(ready_png).convert("RGBA")
    env = Image.open(ENV).convert("RGB")
    voice_s, envelope, voice_source = ensure_voice()

    walk = simulate_walk(SHOT_S)
    final_x = walk["final_x"]
    term_x = final_x + TERM_OFFSET_X
    target_world = (round(final_x + TARGET_LOCAL[0], 3),
                    round(TARGET_LOCAL[1], 3))
    target_terminal = (
        round((TARGET_LOCAL[0] - TERM_OFFSET_X) / TERM_SCALE, 2),
        round((TARGET_LOCAL[1] - TERM_Y) / TERM_SCALE, 2),
    )
    probe = solve_two_link(
        (316.0, 192.0), TARGET_LOCAL, 67.05, 63.15, elbow_up=True,
        rest_upper_deg=72.65, rest_lower_relative_deg=6.35,
        upper_limits=(-120, 95), lower_limits=(-145, 0),
        tolerance=CONTACT_TOLERANCE_PX)
    if not probe.reachable:
        raise SystemExit(f"contact target unreachable: {probe}")

    walk_dir = FRAMES / "walk"
    walk_dir.mkdir(parents=True, exist_ok=True)
    walk_started = time.time()
    for index, (x, _root_y, pose) in enumerate(walk["trajectory"]):
        render_frame(rig_svg, rig, pose, x, env, signal,
                     walk_dir / f"frame_{index + 1:04d}.png", term_x)
    walk_encode = encode(walk_dir, V2 / "walk-contact.mp4", walk["frames"])
    walk_wall = round(time.time() - walk_started, 2)

    shot_walls = []
    first_contact_frame = None
    shot_contact_frame = None
    mouth_during_speech: list[float] = []
    audio_during_speech: list[float] = []
    reach_trace: list[dict] = []
    speech_trace: list[dict] = []
    for shot in range(3):
        directory = FRAMES / f"shot{shot + 1}"
        directory.mkdir(parents=True, exist_ok=True)
        shot_started = time.time()
        for index in range(int(SHOT_S * FPS)):
            t = index / FPS
            contact = False
            if shot == 0:
                x, _root_y, pose = walk["trajectory"][index]
                terminal = signal
            elif shot == 1:
                x = final_x
                blend = None
                result = None
                if t < 1.0:
                    breathe = 0.6 * math.sin(2 * math.pi * 0.5 * t)
                    pose = VectorPose(
                        expression="neutral", gaze=[2.0, 1.0],
                        rotations={"head-joint": breathe,
                                   "torso-joint": breathe * 0.5})
                elif t < 2.4:
                    pose = VectorPose(
                        expression="concerned", gaze=[2.5, 1.5],
                        rotations={"head-joint": 6.0, "torso-joint": -1.0})
                else:
                    blend = min(1.0, (t - 2.4) / 1.0)
                    pose, result = ik_reach(TARGET_LOCAL, blend)
                    pose.rotations["head-joint"] = 5.0
                    contact = contact_satisfied(
                        result, tolerance_px=CONTACT_TOLERANCE_PX,
                        blend=blend)
                    if contact and first_contact_frame is None:
                        first_contact_frame = index
                        shot_contact_frame = index
                terminal = ready if contact else signal
                reach_trace.append({
                    "frame": index, "time_s": round(t, 4),
                    "blend": None if blend is None else round(blend, 4),
                    "reachable": None if result is None else result.reachable,
                    "residual_px": None if result is None else result.residual,
                    "violations": [] if result is None else result.violations,
                    "contact": contact,
                    "terminal_state": "OK" if contact else "SIGNAL",
                })
            else:
                x = final_x
                if t < 0.8:
                    pose = VectorPose(expression="surprised",
                                      rotations={"head-joint": -5.0,
                                                 "torso-joint": 2.0},
                                      gaze=[2.0, 1.0])
                elif t < 0.8 + voice_s:
                    position = min(len(envelope) - 1,
                                   int((t - 0.8) * FPS))
                    level = envelope[position]
                    mouth = mouth_open_from_level(level)
                    mouth_during_speech.append(mouth)
                    audio_during_speech.append(level)
                    speech_trace.append({
                        "frame": index, "time_s": round(t, 4),
                        "audio_level": level, "mouth_open": mouth,
                    })
                    pose = VectorPose(
                        expression="neutral", mouth_open=mouth,
                        rotations={"head-joint": 1.5,
                                   "torso-joint": 1.0},
                        gaze=[1.5, 0.5])
                else:
                    pose = VectorPose(
                        expression="happy",
                        rotations={"head-joint": 2.0, "torso-joint": 1.0},
                        gaze=[2.0, 1.0])
                terminal = ready
            render_frame(rig_svg, rig, pose, x, env, terminal,
                         directory / f"frame_{index + 1:04d}.png", term_x)
        shot_path = SHOTS / f"shot{shot + 1}.mp4"
        encode(directory, shot_path, int(SHOT_S * FPS))
        shot_walls.append(round(time.time() - shot_started, 2))

    if first_contact_frame is None:
        raise SystemExit("terminal state never gated by measured contact")

    trace_path = V2 / "trace.json"
    trace = {
        "schema_version": "vs-05-trace/0.1",
        "fps": FPS,
        "walk": walk["trace_frames"],
        "reach": reach_trace,
        "speech": speech_trace,
        "contact": {
            "shot_local_frame": shot_contact_frame,
            "world_target": list(target_world),
            "terminal_state_before": "SIGNAL",
            "terminal_state_after": "OK",
            "release": None,
            "semantic": "press; no release event",
        },
    }
    trace_path.write_text(json.dumps(trace, indent=2) + "\n",
                          encoding="utf-8")

    project = VideoProject(
        title="VS-05 Articulated Performance (IK/contact)",
        canvas=Canvas(width=1280, height=720, fps=FPS),
        scenes=[
            Scene(id="vs05-enter", duration=4.0, layers=[
                Layer(id="s1-v", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot1.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s1-c", kind=LayerKind.TEXT, start=0.3, duration=3.4,
                      text="Contact-constrained entry toward the terminal.",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs05-examine", duration=4.0, layers=[
                Layer(id="s2-v", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot2.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s2-c", kind=LayerKind.TEXT, start=0.3, duration=3.4,
                      text="Gaze, concern, and a measured reach to the control.",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
            Scene(id="vs05-react", duration=4.0, layers=[
                Layer(id="s3-v", kind=LayerKind.VIDEO, start=0, duration=4.0,
                      source="assets/shots/shot3.mp4", fit="cover",
                      properties={"width": 1280, "height": 720}),
                Layer(id="s3-a", kind=LayerKind.AUDIO, start=0.8,
                      duration=voice_s, source="assets/voice-line.wav",
                      volume=1.0),
                Layer(id="s3-c", kind=LayerKind.TEXT, start=0.3, duration=3.4,
                      text="The terminal answers: \"It answered.\"",
                      properties={"x": 640, "y": 665, "align": "center",
                                  "font_size": 30, "color": "white"}),
            ]),
        ])
    project_path = V2 / "project.json"
    project_path.write_text(project.model_dump_json(indent=2) + "\n",
                            encoding="utf-8")
    render_started = time.time()
    film = V2 / "film.mp4"
    render_project(project, film, renderer="ffmpeg", source_root=V2)
    final_wall = round(time.time() - render_started, 2)
    film_repro = V2 / "film-repro.mp4"
    render_project(project, film_repro, renderer="ffmpeg", source_root=V2)
    reproducible = sha(film) == sha(film_repro)
    if reproducible:
        film_repro.unlink()
    probe_json = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size",
         "-show_entries", "stream=codec_type,width,height,r_frame_rate",
         "-of", "json", str(film)], capture_output=True, text=True).stdout)

    initial = WorldState(objects={"terminal-control": {
        "holder": None, "surface": "terminal", "position": [0.75, 0.0, 0.6]}})
    manifest = {
        "schema_version": "vs-05-production/0.2",
        "rig": {"path": "assets/engineer-rig-v2.svg",
                "sha256": rig.source_sha256, "joints": len(rig.joints),
                "segments": ["upper/lower arm", "thigh/shin", "foot",
                             "torso", "head"]},
        "source": {"engineer": "assets/source-engineer.svg",
                   "engineer_sha256": sha(ASSETS / "source-engineer.svg"),
                   "terminal": "assets/source-terminal.svg",
                   "terminal_sha256": sha(ASSETS / "source-terminal.svg")},
        "staging": {"ground_y": GROUND_Y, "actor_y": ACTOR_Y,
                    "terminal_scale": TERM_SCALE,
                    "terminal_offset_x": TERM_OFFSET_X,
                    "terminal_y": round(TERM_Y, 2),
                    "target_local": list(TARGET_LOCAL),
                    "target_world": list(target_world),
                    "target_terminal_local": list(target_terminal),
                    "note": "hand target lands on the terminal screen; "
                            "terminal is fixed in world space"},
        "walk": {
            "start_x": WALK_START_X, "final_x": final_x,
            "duration_s": SHOT_S, "frames": walk["frames"],
            "cycle_s": WALK_CYCLE_S, "stance_count": len(walk["contacts"]),
            "contacts": walk["contacts"],
            "slide_max_px": round(walk["slide_max_px"], 6),
            "vertical_error_max_px": round(walk["vertical_error_max_px"], 6),
            "swing_lift_max_px": round(walk["swing_lift_max_px"], 3),
            "penetration_max_px": round(walk["penetration_max_px"], 6),
            "root_speed_mean_px_s": round(walk["root_speed_mean_px_s"], 2),
            "root_speed_max_px_s": round(walk["root_speed_max_px_s"], 2),
            "root_y_range": [round(walk["root_y_min"], 3),
                             round(walk["root_y_max"], 3)],
            "note": "endpoint foot planting (x and y) with sole counter-"
                    "rotation; not a full foot-roll gait",
        },
        "contact": {
            "tolerance_px": CONTACT_TOLERANCE_PX,
            "shot_local_frame": shot_contact_frame,
            "shot_local_time_s": round((shot_contact_frame or 0) / FPS, 3),
            "world_target": list(target_world),
            "terminal_local_target": list(target_terminal),
            "ik": {"reachable": probe.reachable,
                   "residual_px": probe.residual,
                   "elbow": probe.elbow,
                   "note": probe.note},
            "gated": True,
            "semantic": "reachable IK with residual <= tolerance and full "
                        "authored blend gates the terminal revision and the "
                        "recorded press interaction; not rigid-body physics",
        },
        "terminal_revisions": revisions,
        "trace": {"path": "trace.json", "sha256": sha(trace_path),
                  "walk_frames": len(walk["trace_frames"]),
                  "reach_frames": len(reach_trace),
                  "speech_frames": len(speech_trace)},
        "interaction": {
            "type": "press",
            "control": "terminal-control",
            "anchor": "screen",
            "contact_frame": shot_contact_frame,
            "state_before": "SIGNAL",
            "state_after": "OK",
            "gated_by": "IK reachability, residual <= tolerance, full blend",
            "note": "a screen press is not a pickup; WorldState is kept for "
                    "object bookkeeping only and is not mutated by the press",
        },
        "world_state": {
            "initial": initial.model_dump(),
            "note": "WorldState models pickup/release only; the terminal press "
                    "is recorded as an interaction and asset revision instead "
                    "of a misleading pickup/release pair",
        },
        "speech": {
            "path": "assets/voice-line.wav", "sha256": sha(VOICE),
            "voice": "Microsoft David Desktop", "rate": 2,
            "measured_s": voice_s, "source": voice_source,
            "text": "It answered.",
            "mouth_frames": len(mouth_during_speech),
            "mouth_open_range": [min(mouth_during_speech),
                                 max(mouth_during_speech)],
            "audio_level_range": [min(audio_during_speech),
                                  max(audio_during_speech)],
            "envelope_correlation": correlation(audio_during_speech,
                                                mouth_during_speech),
            "note": "amplitude-driven mouth activity from the SAPI waveform; "
                    "not lip-sync",
        },
        "films": {
            "final": {"path": "film.mp4", "sha256": sha(film),
                      "size_bytes": film.stat().st_size,
                      "probe": probe_json, "reproducible": reproducible,
                      "render_wall_s": final_wall},
            "walk": {"path": "walk-contact.mp4",
                     "sha256": sha(V2 / "walk-contact.mp4"),
                     "size_bytes": (V2 / "walk-contact.mp4").stat().st_size},
        },
        "timing_s": {"walk_generation": walk_wall,
                     "walk_encode": walk_encode,
                     "shot_generation": shot_walls,
                     "final_render": final_wall,
                     "build_total": round(time.time() - started, 2)},
        "limitations": [
            "2D cutout rig; not mesh/skeletal anatomy",
            "contact is a geometric 2D hand/screen target, not rigid-body simulation",
            "walking plants foot endpoints with sole counter-rotation; no foot roll/heel-toe",
            "mouth activity is amplitude-driven from speech audio, not lip-sync",
            "the press is recorded as an interaction + terminal revision; "
            "WorldState is not mutated with a misleading pickup/release",
            "emotion is authored through observable channels; no observer study",
        ],
    }
    (V2 / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                       encoding="utf-8")
    print(json.dumps({
        "film": manifest["films"]["final"],
        "walk": {key: manifest["walk"][key] for key in (
            "final_x", "slide_max_px", "vertical_error_max_px",
            "swing_lift_max_px", "penetration_max_px",
            "root_speed_mean_px_s", "root_speed_max_px_s")},
        "contact": manifest["contact"],
        "speech": manifest["speech"],
        "timings": manifest["timing_s"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
