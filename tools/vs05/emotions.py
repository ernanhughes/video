"""VS-05 emotional performances and baseline comparison.

Authored observable channels are reported separately from intended emotion.
No audience measurement or model direction is claimed.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_performance as bp  # noqa: E402

from video_harness.vector_actor import ActorRig, VectorPose  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
BASE = REPO / "examples" / "harness" / "vector-actor"
V2 = BASE / "v2"
ASSETS = V2 / "assets"
OUT = V2 / "emotions"
FPS = 30
DURATION = 5.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def excited(t: float) -> VectorPose:
    bob = math.sin(2 * math.pi * 1.4 * t)
    return VectorPose(
        root=[0, -2.5 * abs(bob)],
        rotations={"arm-left-upper": 85 + 8 * bob,
                   "arm-right-upper": -85 - 8 * bob,
                   "arm-left-fore": 15, "arm-right-fore": -15,
                   "head-joint": 3 * bob, "torso-joint": 2 * bob},
        expression="happy", gaze=[2, -1])


def frightened(t: float) -> VectorPose:
    recoil = min(1.0, t / 0.8)
    shake = 2.5 * math.sin(2 * math.pi * 2.2 * t) * recoil
    return VectorPose(
        root=[-3 * recoil + shake, 0],
        rotations={"torso-joint": -8, "head-joint": -10,
                   "arm-left-upper": 68, "arm-right-upper": -68,
                   "arm-left-fore": 45, "arm-right-fore": -45},
        expression="tense", gaze=[2, 1.5])


def concealed(t: float) -> VectorPose:
    if t < 0.7:
        return VectorPose(expression="surprised",
                          rotations={"head-joint": -5, "torso-joint": 2,
                                     "arm-left-upper": 40,
                                     "arm-right-upper": -40,
                                     "arm-left-fore": 28,
                                     "arm-right-fore": -28},
                          gaze=[2, 1])
    if t < 1.6:
        return VectorPose(expression="tense",
                          rotations={"head-joint": -3, "torso-joint": -3,
                                     "arm-left-upper": 18,
                                     "arm-right-upper": -18,
                                     "arm-left-fore": 12,
                                     "arm-right-fore": -12},
                          gaze=[2, 1])
    if t < 3.2:
        return VectorPose(expression="tense",
                          rotations={"head-joint": 1, "torso-joint": 0,
                                     "arm-left-upper": 4,
                                     "arm-right-upper": -4},
                          gaze=[0.5, 0])
    return VectorPose(expression="neutral",
                      rotations={"head-joint": 2, "torso-joint": 0},
                      gaze=[0, 0])


def sample_channels(pose_fn) -> dict:
    arms, forearms, torso, head, gaze, mouths, roots = ([] for _ in range(7))
    expressions: list[str] = []
    for index in range(int(DURATION * FPS)):
        pose = pose_fn(index / FPS)
        arms.append(max(abs(pose.rotations.get("arm-left-upper", 0.0)),
                        abs(pose.rotations.get("arm-right-upper", 0.0))))
        forearms.append(max(abs(pose.rotations.get("arm-left-fore", 0.0)),
                            abs(pose.rotations.get("arm-right-fore", 0.0))))
        torso.append(pose.rotations.get("torso-joint", 0.0))
        head.append(pose.rotations.get("head-joint", 0.0))
        gaze.append(math.hypot(pose.gaze[0], pose.gaze[1]))
        mouths.append(pose.mouth_open)
        roots.append(math.hypot(pose.root[0], pose.root[1]))
        expression = pose.expression
        if not expressions or expressions[-1] != expression:
            expressions.append(expression)
    return {
        "upper_arm_max_deg": round(max(arms), 2),
        "forearm_max_deg": round(max(forearms), 2),
        "torso_range_deg": [round(min(torso), 2), round(max(torso), 2)],
        "head_range_deg": [round(min(head), 2), round(max(head), 2)],
        "gaze_max_px": round(max(gaze), 2),
        "mouth_open_range": [round(min(mouths), 3), round(max(mouths), 3)],
        "root_offset_max_px": round(max(roots), 2),
        "expression_sequence": expressions,
    }


def render_clip(name: str, pose_fn, rig_svg, rig, env, terminal,
                actor_x: float, term_x: float) -> dict:
    frames = OUT / name / "frames"
    frames.mkdir(parents=True, exist_ok=True)
    started = time.time()
    for index in range(int(DURATION * FPS)):
        pose = pose_fn(index / FPS)
        bp.render_frame(rig_svg, rig, pose, actor_x, env, terminal,
                        frames / f"frame_{index + 1:04d}.png", term_x)
    encode_wall = bp.encode(frames, OUT / f"{name}.mp4", int(DURATION * FPS))
    return {"path": f"{name}.mp4", "sha256": sha(OUT / f"{name}.mp4"),
            "frames": int(DURATION * FPS),
            "channels": sample_channels(pose_fn),
            "generation_wall_s": round(time.time() - started, 2),
            "encode_wall_s": encode_wall}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((V2 / "manifest.json").read_text(encoding="utf-8"))
    actor_x = manifest["walk"]["final_x"]
    term_x = actor_x + bp.TERM_OFFSET_X
    rig = ActorRig.model_validate_json(
        (ASSETS / "rig-v2.json").read_text(encoding="utf-8"))
    rig_svg = (ASSETS / "engineer-rig-v2.svg").read_text(encoding="utf-8")
    signal_png, ready_png, _revisions = bp.prepare_terminal()
    signal = Image.open(signal_png).convert("RGBA")
    ready = Image.open(ready_png).convert("RGBA")
    env = Image.open(bp.ENV).convert("RGB")
    started = time.time()
    clips = {
        "excited": render_clip("excited", excited, rig_svg, rig, env, signal,
                               actor_x, term_x),
        "frightened": render_clip("frightened", frightened, rig_svg, rig, env,
                                  signal, actor_x, term_x),
        "concealed": render_clip("concealed", concealed, rig_svg, rig, env,
                                 ready, actor_x, term_x),
    }

    moments = {"excited": (0.9, 3.4), "frightened": (0.8, 3.0),
               "concealed": (0.35, 3.9)}
    sheet = Image.new("RGB", (3 * 420 + 24, 2 * 280 + 40), (18, 22, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    for index, name in enumerate(("excited", "frightened", "concealed")):
        for row, moment in enumerate(moments[name]):
            frame_index = int(moment * FPS)
            frame = OUT / name / "frames" / f"frame_{frame_index:04d}.png"
            image = Image.open(frame).convert("RGB").resize((400, 225))
            x = 12 + index * 420
            y = 12 + row * 280
            sheet.paste(image, (x, y))
            draw.text((x + 4, y + 232),
                      f"{name} @ {moment:.2f}s", fill=(225, 230, 238),
                      font=font)
    sheet.save(OUT / "contact-sheet.png")

    spec = {
        "schema_version": "vs-05-performance/0.2",
        "actor": "CHAR-VS05-ENGINEER",
        "narrative": "The engineer approaches a terminal and reacts to it.",
        "staging": {"actor_x": actor_x, "terminal_x": term_x,
                    "ground_y": bp.GROUND_Y},
        "intended_emotions": {
            "excited": "quick posture bob, arms held out, smile, gaze on terminal",
            "frightened": "recoil, raised guard, tense mouth, gaze held on terminal",
            "concealed": "startle, controlled tension, delayed return to neutral",
        },
        "observable_channels": ["root", "torso", "head", "upper arm",
                                "forearm", "gaze", "eyebrows", "mouth"],
        "disclaimer": "intended emotion is separated from observable actions; "
                      "no audience emotion recognition is claimed",
        "clips": clips,
    }
    (OUT / "performance-spec.json").write_text(
        json.dumps(spec, indent=2) + "\n", encoding="utf-8")

    comparison = V2 / "comparison.mp4"
    font_filter = "fontfile='C\\:/Windows/Fonts/arial.ttf'"
    process = subprocess.run(
        ["ffmpeg", "-y", "-i", str(BASE / "film.mp4"),
         "-i", str(V2 / "film.mp4"),
         "-filter_complex",
         f"[0:v]scale=640:360,drawtext={font_filter}:text='VS-04 baseline':"
         "x=20:y=20:fontsize=24:fontcolor=white[a];"
         f"[1:v]scale=640:360,drawtext={font_filter}:text='VS-05 IK contact':"
         "x=20:y=20:fontsize=24:fontcolor=white[b];"
         "[a][b]hstack=shortest=1",
         "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         str(comparison)], capture_output=True, text=True, check=False)
    if process.returncode != 0 or not comparison.exists():
        raise SystemExit("comparison encode failed: " + process.stderr[-400:])

    def frame_at(source: Path, seconds: float, dest: Path) -> Image.Image:
        subprocess.run(["ffmpeg", "-y", "-ss", str(seconds), "-i", str(source),
                        "-frames:v", "1", str(dest), "-loglevel", "error"],
                       check=True)
        return Image.open(dest).convert("RGB")

    left = frame_at(BASE / "film.mp4", 7.5, OUT / "vs04-contact.png")
    right = frame_at(V2 / "film.mp4", 7.5, OUT / "vs05-contact.png")
    pair = Image.new("RGB", (1280, 390), (18, 22, 28))
    pair.paste(left.resize((620, 349)), (10, 30))
    pair.paste(right.resize((620, 349)), (650, 30))
    pair_draw = ImageDraw.Draw(pair)
    pair_draw.text((10, 6), "VS-04 baseline @ 7.5s", fill=(230, 235, 240),
                   font=font)
    pair_draw.text((650, 6), "VS-05 IK contact @ 7.5s", fill=(230, 235, 240),
                   font=font)
    pair.save(V2 / "comparison-frame.png")

    report = {
        "clips": clips,
        "contact_sheet": "emotions/contact-sheet.png",
        "comparison": {"path": "comparison.mp4", "sha256": sha(comparison),
                       "baseline": "film.mp4 (VS-04)",
                       "improved": "film.mp4 (VS-05)"},
        "comparison_frame": {"path": "comparison-frame.png",
                             "sha256": sha(V2 / "comparison-frame.png")},
        "total_wall_s": round(time.time() - started, 2),
        "blind_assessment": "NOT_EVALUATED - no independent observer used",
        "model_direction": "NOT_EVALUATED in this bounded run",
    }
    (OUT / "manifest.json").write_text(json.dumps(report, indent=2) + "\n",
                                        encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
