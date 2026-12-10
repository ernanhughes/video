"""VH-07 WP-C: Level 0 storyboard renderer (deterministic, no inference).

Reads productions/awakening-v1/spec.json, draws one panel PNG per shot
(stick figures with programmed positions, doorway, terminal with state,
dialogue text), synthesizes dialogue WAVs via offline Windows SAPI voices,
assembles a canonical VideoProject (image + text + audio layers), and
writes everything under productions/awakening-v1/level0/.

Run: python tools/vh07/storyboard.py  (then video render the project)
"""

from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
SPEC = REPO / "productions" / "awakening-v1" / "spec.json"
OUT = REPO / "productions" / "awakening-v1" / "level0"

W, H = 1280, 720
FLOOR = 550
MAYA = (26, 47, 90)      # dark blue
THEO = (26, 106, 90)     # teal (distinct silhouette + color)
INK = (235, 235, 235)
TERMINAL_IDLE = (20, 30, 40)
TERMINAL_ACTIVE = (40, 180, 200)


def stick(draw: ImageDraw.ImageDraw, x: int, y_feet: int, color: tuple,
          seated: bool = False, ghost: bool = False, phase: float = 0.0,
          scale: float = 1.0) -> None:
    import math

    w = 6 if not ghost else 3
    alpha = 90 if ghost else 255
    col = color + ((alpha,) if len(color) == 3 else ())
    if seated:
        hip, head, knee = y_feet - 70 * scale, y_feet - 150 * scale, y_feet - 35 * scale
        draw.line([x, hip, x, head - 25 * scale], fill=color, width=w)
        draw.line([x, hip, x + 40 * scale, knee], fill=color, width=w)
        draw.line([x + 40 * scale, knee, x + 40 * scale, y_feet], fill=color, width=w)
        draw.line([x, head - 45 * scale, x + 45 * scale, y_feet - 40 * scale],
                 fill=color, width=w)
    else:
        hip, head = y_feet - 95 * scale, y_feet - 175 * scale
        swing = math.sin(phase) * 28 * scale
        draw.line([x, hip, x, head - 28 * scale], fill=color, width=w)
        draw.line([x, hip, x - 22 * scale + swing, y_feet], fill=color, width=w)
        draw.line([x, hip, x + 22 * scale - swing, y_feet], fill=color, width=w)
        draw.line([x, hip - 30 * scale, x + 30 * scale, hip + 10 * scale],
                 fill=color, width=w)
    draw.ellipse([x - 24 * scale, head - 56 * scale,
                  x + 24 * scale, head - 8 * scale],
                 outline=color, width=w)


def draw_panel(shot: dict, theo_x: int | None, theo_ghost: int | None,
               terminal_state: str, zoom: float, cx: float, cy: float) -> Image.Image:
    vw, vh = W / zoom, H / zoom
    vx, vy = cx - vw / 2, cy - vh / 2
    img = Image.new("RGB", (W, H), (16, 20, 28))
    draw = ImageDraw.Draw(img, "RGBA")

    def X(x: float) -> float:
        return (x - vx) / vw * W

    def Y(y: float) -> float:
        return (y - vy) / vh * H

    def S(v: float) -> float:
        return v / vw * W

    draw.rectangle([X(100), Y(330), X(200), Y(FLOOR)], outline=(120, 120, 120), width=3)
    draw.text((X(108), Y(300)), "EAST DOOR", fill=(150, 150, 150))
    desk_col = TERMINAL_ACTIVE if terminal_state != "idle" else TERMINAL_IDLE
    draw.rectangle([X(850), Y(430), X(1050), Y(470)], fill=(60, 60, 70))
    draw.rectangle([X(860), Y(280), X(1040), Y(425)], fill=desk_col)
    if terminal_state == "pattern-b":
        for i in range(4):
            draw.rectangle([X(880 + i * 40), Y(300), X(905 + i * 40), Y(405)],
                           fill=(120, 230, 240))
    draw.line([0, Y(FLOOR), W, Y(FLOOR)], fill=(80, 80, 90), width=3)
    stick(draw, X(950), Y(FLOOR), MAYA, seated=True)
    if theo_ghost is not None:
        stick(draw, X(theo_ghost), Y(FLOOR), THEO, ghost=True)
    if theo_x is not None:
        stick(draw, X(theo_x), Y(FLOOR), THEO, phase=1.1)
    draw.text((X(40), Y(40)), f"{shot['id']}: {shot['action'][:72]}", fill=INK)
    return img


def say(text: str, path: Path, voice: str, rate: int = 2) -> None:
    ps = path.with_suffix(".ps1")
    ps.write_text(
        "Add-Type -AssemblyName System.Speech\n"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
        f"$s.SelectVoice('{voice}')\n$s.Rate = {rate}\n"
        f"$s.SetOutputToWaveFile('{path}')\n"
        f"$s.Speak('{text}')\n$s.Dispose()\n", encoding="utf-8")
    completed = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
         "-File", str(ps)], capture_output=True, check=False)
    if completed.returncode != 0 or not path.is_file():
        raise SystemExit(f"SAPI synthesis failed for: {text[:40]}")


VOICES = {"Maya": "Microsoft Zira Desktop", "Theo": "Microsoft David Desktop"}


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / handle.getframerate()


def main() -> int:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    assets = OUT / "assets"
    (assets).mkdir(parents=True, exist_ok=True)
    scenes = []
    cursor = 0.0
    audio_events = []
    for shot in spec["shots"]:
        sid = shot["id"]
        if sid == "s1":
            theo, ghost, term, zoom, cx, cy = None, None, "idle", 1.0, 640, 360
        elif sid == "s2":
            theo, ghost, term, zoom, cx, cy = 220, 150, "idle", 1.0, 640, 360
        elif sid == "s3":
            theo, ghost, term, zoom, cx, cy = 800, 220, "idle", 1.0, 640, 360
        elif sid == "s4":
            theo, ghost, term, zoom, cx, cy = 800, None, "self-updating", 1.6, 880, 380
        elif sid == "s5":
            theo, ghost, term, zoom, cx, cy = 800, None, "pattern-b", 1.8, 950, 350
        elif sid == "s6":
            theo, ghost, term, zoom, cx, cy = 700, None, "pattern-b", 1.6, 880, 380
        else:
            theo, ghost, term, zoom, cx, cy = 700, None, "pattern-b", 2.2, 950, 350
        panel = draw_panel(shot, theo, ghost, term, zoom, cx, cy)
        panel_path = assets / f"{sid}.png"
        panel.save(panel_path)
        layers = [{
            "id": f"{sid}-panel", "kind": "image", "start": 0.0,
            "duration": shot["duration"], "source": f"assets/{sid}.png",
            "fit": "cover", "volume": 1.0, "text": None,
            "properties": {}, "animations": [],
        }]
        if sid == "s7":
            layers[0]["animations"] = [{
                "property": "scale", "from_value": 1.0, "to_value": 1.15,
                "start": 0.0, "duration": shot["duration"], "easing": "linear"}]
        t = cursor + 0.5
        for line in shot.get("dialogue", []):
            wav = assets / f"{sid}-{line['speaker'].lower()}-{len(audio_events)}.wav"
            say(line["line"], wav, VOICES[line["speaker"]])
            dur = wav_duration(wav)
            start_rel = round(t - cursor, 3)
            if start_rel + dur > shot["duration"] + 0.001:
                raise SystemExit(
                    f"dialogue overflow in {sid}: line ends at "
                    f"{start_rel + dur:.2f}s but scene ends at {shot['duration']}s")
            layers.append({
                "id": f"{sid}-audio-{len(audio_events)}", "kind": "audio",
                "start": start_rel, "duration": round(dur, 3),
                "source": f"assets/{wav.name}", "volume": 1.0,
                "text": None, "properties": {}, "animations": []})
            audio_events.append({"shot": sid, "at": round(t, 2),
                                  "speaker": line["speaker"], "line": line["line"]})
            t += dur + 0.4
        scenes.append({"id": sid, "duration": shot["duration"], "layers": layers,
                       "transition_out": {"kind": "cut", "duration": 0.0},
                       "metadata": {"action": shot["action"],
                                    "camera": shot.get("camera", "")}})
        cursor += shot["duration"]
    project = {"schema_version": "0.3", "title": spec["production"]["title"],
               "canvas": {"width": 1280, "height": 720, "fps": 30.0},
               "scenes": scenes,
               "metadata": {"benchmark": "awakening-v0.1", "level": 0,
                            "audio_events": audio_events}}
    (OUT / "project.json").write_text(json.dumps(project, indent=2), encoding="utf-8")
    print(f"level-0 storyboard: {len(scenes)} shots, {cursor:.1f}s, "
          f"{len(audio_events)} dialogue lines")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
