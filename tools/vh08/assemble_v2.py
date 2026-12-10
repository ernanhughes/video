"""VH-08: V2 programmatic film assembler (deterministic, no inference).

Builds the animated 30 s Awakening from the frozen v0.1 benchmark plus
deterministic animation directives (spec v0.2). Every animated element is
an IR-native construct (image/text/audio layers, x/y/scale/opacity
animation, fade transitions, looped video) or a pre-rendered deterministic
asset (Blender walk, SAPI WAVs, numpy bed). No generative model involved.

Usage: python tools/vh08/assemble_v2.py  (then video render the project)
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "vh07"))
import storyboard as L0  # noqa: E402 (reuse L0 panel drawing; no duplication)

SPEC = REPO / "productions" / "awakening-v1" / "spec-v0.2.json"
OUT = REPO / "productions" / "awakening-v1" / "v2"
W, H = 1280, 720


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _theo_sprite(path: Path) -> None:
    img = Image.new("RGBA", (120, 220), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    teal = (26, 106, 90, 255)
    draw.line([60, 60, 60, 130], fill=teal, width=10)
    draw.line([60, 130, 38, 215], fill=teal, width=10)
    draw.line([60, 130, 82, 215], fill=teal, width=10)
    draw.line([60, 60, 95, 130], fill=teal, width=9)
    draw.ellipse([36, 8, 84, 56], outline=teal, width=5)
    img.save(path)


def _wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / handle.getframerate()


def _read_wav_mono(path: Path, rate: int) -> np.ndarray:
    with wave.open(str(path), "rb") as handle:
        assert handle.getnchannels() in (1, 2), path
        data = np.frombuffer(handle.readframes(handle.getnframes()), dtype=np.int16)
        if handle.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1).astype(np.int16)
        src_rate = handle.getframerate()
    if src_rate != rate:
        idx = (np.arange(int(len(data) * rate / src_rate)) * src_rate / rate).astype(int)
        data = data[np.clip(idx, 0, len(data) - 1)]
    return data.astype(np.float32) / 32768.0


def _write_wav(path: Path, samples: np.ndarray, rate: int) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes((clipped * 32767).astype(np.int16).tobytes())


def _bed(duration_s: float, rate: int = 22050) -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int(duration_s * rate)
    white = rng.standard_normal(n)
    brown = np.cumsum(white)
    brown = brown / max(1e-6, np.abs(brown).max()) * 0.05
    return brown.astype(np.float32)


def main() -> int:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    assets = OUT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    manifest = {"spec": "spec-v0.2.json", "assets": {}, "shots": []}

    def add_asset(path: Path) -> str:
        manifest["assets"][path.name] = _digest(path)
        return path.name

    for panel in sorted((REPO / "productions" / "awakening-v1" / "level0" / "assets").glob("s?.png")):
        data = panel.read_bytes()
        (assets / panel.name).write_bytes(data)
        add_asset(assets / panel.name)
    _theo_sprite(assets / "theo.png")
    add_asset(assets / "theo.png")
    idle = L0.draw_panel(
        next(s for s in spec["shots"] if s["id"] == "s5"),
        None, None, "idle", 1.8, 950, 350)
    idle.save(assets / "s5-idle.png")
    add_asset(assets / "s5-idle.png")

    cursor = 0.0
    scenes = []
    v2meta = []
    l0assets = REPO / "productions" / "awakening-v1" / "level0" / "assets"
    walk_src = REPO / "build" / "vh07" / "level1" / "shot-baseline.mp4"
    if not walk_src.is_file():
        raise SystemExit(f"missing Level-1 walk clip: {walk_src} (run run_shot first)")
    import shutil as _shutil
    _shutil.copy2(walk_src, assets / "walk-s3.mp4")
    add_asset(assets / "walk-s3.mp4")
    s2clean = L0.draw_panel(
        next(s for s in spec["shots"] if s["id"] == "s2"),
        None, None, "idle", 1.0, 640, 360)
    s2clean.save(assets / "s2-clean.png")
    add_asset(assets / "s2-clean.png")
    from PIL import Image as _Image2
    _Image2.new("RGB", (14, 22), (235, 235, 235)).save(assets / "cursor.png")
    add_asset(assets / "cursor.png")
    for shot in spec["shots"]:
        sid, dur = shot["id"], shot["duration"]
        layers: list[dict] = []
        audio: list[tuple[float, Path]] = []

        def img_layer(lid, src, start, duration, extra=None, native=False):
            props: dict = {}
            fit = "cover"
            if native:
                from PIL import Image as _Image
                with _Image.open(assets / src) as im:
                    props["width"], props["height"] = im.size
                fit = "contain"
            layer = {"id": lid, "kind": "image", "start": start,
                     "duration": duration, "source": f"assets/{src}",
                     "fit": fit, "volume": 1.0, "text": None,
                     "properties": props, "animations": extra or []}
            layers.append(layer)
            return layer

        def text_layer(lid, text, start, duration, anims=None):
            layers.append({"id": lid, "kind": "text", "start": start,
                           "duration": duration, "source": None,
                           "volume": 1.0, "text": text,
                           "properties": {"x": 640, "y": 620, "align": "center",
                                          "font_size": 52, "color": "white"},
                           "animations": anims or []})

        if sid == "s1":
            img_layer("s1-panel", "s1.png", 0.0, dur)
            img_layer("s1-cursor", "cursor.png", 0.0, dur, [
                {"property": "opacity", "from_value": 0.0, "to_value": 1.0,
                 "start": 0.5, "duration": 0.4, "easing": "linear"},
                {"property": "opacity", "from_value": 1.0, "to_value": 0.0,
                 "start": 2.5, "duration": 0.4, "easing": "linear"}], native=True)
            layers[-1]["properties"].update({"x": 1000, "y": 380})
            text_layer("s1-cap", "Late shift. The lab hums.", 0.5, 3.0)
        elif sid == "s2":
            img_layer("s2-panel", "s2-clean.png", 0.0, dur)
            img_layer("s2-theo", "theo.png", 0.0, dur, [
                {"property": "x", "from_value": 90.0, "to_value": 160.0,
                 "start": 0.0, "duration": 2.5, "easing": "linear"},
                {"property": "opacity", "from_value": 0.0, "to_value": 1.0,
                 "start": 0.0, "duration": 0.5, "easing": "linear"}], native=True)
            layers[-1]["properties"]["y"] = 335
            text_layer("s2-cap", "Footsteps. The east door.", 0.5, 2.0)
        elif sid == "s3":
            layers.append({"id": "s3-walk", "kind": "video", "start": 0.0,
                           "duration": dur, "source": "assets/walk-s3.mp4",
                           "loop": True, "volume": 1.0, "text": None,
                           "properties": {}, "animations": []})
            text_layer("s3-cap", "Across the floor, steady pace.", 0.5, 3.0)
        elif sid == "s4":
            img_layer("s4-panel", "s4.png", 0.0, dur)
        elif sid == "s5":
            img_layer("s5-idle", "s5-idle.png", 0.0, dur)
            img_layer("s5-pattern", "s5.png", 1.5, dur - 1.5, [
                {"property": "opacity", "from_value": 0.0, "to_value": 1.0,
                 "start": 0.0, "duration": 1.0, "easing": "linear"}])
            text_layer("s5-cap", "The terminal changes its own display.", 0.5, 3.0)
        elif sid == "s6":
            img_layer("s6-panel", "s6.png", 0.0, dur, [
                {"property": "scale", "from_value": 1.05, "to_value": 1.0,
                 "start": 0.0, "duration": dur, "easing": "linear"}])
            # No generic action caption: the dialogue line itself carries s6.
        else:
            img_layer("s7-panel", "s7.png", 0.0, dur, [
                {"property": "scale", "from_value": 1.0, "to_value": 1.15,
                 "start": 0.0, "duration": dur, "easing": "linear"}])

        t = 0.4
        l0assets = REPO / "productions" / "awakening-v1" / "level0" / "assets"
        pool = sorted(l0assets.glob(f"{sid}-*.wav"), key=lambda p: p.name)
        dialogue = list(shot.get("dialogue", []))
        used: set[Path] = set()
        for i, line in enumerate(dialogue):
            match = next((p for p in pool if p not in used
                          and p.stem.startswith(f"{sid}-{line['speaker'].lower()}")), None)
            if match is None:
                raise SystemExit(
                    f"no SAPI wav for {sid} line {i} ({line['speaker']})")
            used.add(match)
            dur_line = _wav_seconds(match)
            if t + dur_line + 0.25 > dur + 0.001:
                raise SystemExit(
                    f"dialogue overflow in {sid}: line {i} ends at "
                    f"{t + dur_line:.2f}s but scene ends at {dur}s")
            text_layer(f"{sid}-line-{i}", f"{line['speaker']}: {line['line']}",
                       round(t, 3), round(dur_line + 0.25, 3), [{
                           "property": "x", "from_value": 900.0, "to_value": 640.0,
                           "start": 0.0, "duration": 0.5, "easing": "ease_out"}])
            audio.append((cursor + t, match))
            t += dur_line + 0.25

        bed = _bed(dur)
        mixed = bed.copy()
        for at, wav in audio:
            offset = int(round((at - cursor) * 22050))
            voice = _read_wav_mono(wav, 22050)
            end = min(len(mixed), offset + len(voice))
            mixed[offset:end] += voice[:end - offset] * 0.9
        wav_path = assets / f"{sid}-mix.wav"
        _write_wav(wav_path, mixed, 22050)
        add_asset(wav_path)
        layers.append({"id": f"{sid}-audio", "kind": "audio", "start": 0.0,
                       "duration": round(dur, 3), "source": f"assets/{wav_path.name}",
                       "volume": 1.0, "text": None, "properties": {},
                       "animations": []})
        v2meta.append({"shot": sid, "layers": len(layers), "audio_events": len(audio)})
        scenes.append({"id": sid, "duration": dur, "layers": layers,
                       "transition_out": {"kind": "cut", "duration": 0.0},
                       "metadata": {"action": shot["action"]}})
        cursor += dur

    project = {"schema_version": "0.3", "title": spec["production"]["title"] + " (V2 animated)",
               "canvas": {"width": 1280, "height": 720, "fps": 30.0},
               "scenes": scenes,
               "metadata": {"benchmark": "awakening-v0.1", "version": "v0.2-animated",
                            "shots": v2meta}}
    (OUT / "project.json").write_text(json.dumps(project, indent=2), encoding="utf-8")
    manifest["shots"] = v2meta
    (OUT / "build-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"v2 assembled: {len(scenes)} shots, {cursor:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
