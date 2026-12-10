"""VH-09: reusable narrative-to-film compiler.

Versioned narrative interchange -> scene/shots -> measured speech -> timed
timeline -> executable `VideoProject` + build manifest.

Design rules (VH-09):

- No production-specific IDs, dialogue allocations, character counts or
  shot timings. Everything is derived from the `NarrativeExport` input.
- Dialogue is never silently truncated: shot duration is derived from
  *measured* speech, and a line that cannot fit the configured maximum shot
  length raises `CompileError`.
- Speech and panel production go through provider interfaces so models or
  renderers can be replaced without touching the compiler.
- Outputs are deterministic given deterministic providers, and every asset
  is recorded by digest in the manifest.
"""

from __future__ import annotations

import hashlib
import json
import math
import struct
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol

from pydantic import BaseModel, Field

from video_runtime.models import (Animation, Canvas, Layer, LayerKind, Scene,
                                  VideoProject)

COMPILER_VERSION = "vh09-0.1"
NARRATIVE_SCHEMA = "0.1"


class CompileError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Interchange contracts (versioned; no production-specific fields)
# ---------------------------------------------------------------------------

class CharacterExport(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    voice: str | None = None
    rate: int = 0


class DialogueLine(BaseModel):
    speaker: str = Field(min_length=1)
    text: str = Field(min_length=1)
    voice: str | None = None
    rate: int | None = None


class BeatExport(BaseModel):
    id: str = Field(min_length=1)
    kind: Literal["action", "dialogue"]
    summary: str = ""
    dialogue: DialogueLine | None = None
    camera: str = ""
    hold_s: float = Field(default=2.0, gt=0)
    emotional_intent: str = ""


class SceneExport(BaseModel):
    id: str = Field(min_length=1)
    location: str = ""
    time_of_day: str = ""
    mood: str = ""
    beats: list[BeatExport] = Field(min_length=1)


class NarrativeExport(BaseModel):
    schema_version: str = NARRATIVE_SCHEMA
    production_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    characters: list[CharacterExport] = Field(default_factory=list)
    scenes: list[SceneExport] = Field(min_length=1)

    def fingerprint(self) -> str:
        return hashlib.sha256(
            self.model_dump_json().encode("utf-8")).hexdigest()


class CompileOptions(BaseModel):
    width: int = 1280
    height: int = 720
    fps: float = 30.0
    lead_in_s: float = 0.35
    tail_s: float = 0.45
    min_dialogue_s: float = 2.0
    min_action_s: float = 2.0
    max_shot_s: float = 12.0
    actions_per_shot: int = 2
    caption_font_size: int = 46
    max_caption_chars: int = 110
    panel_zoom: float = 1.03
    title_font_size: int = 64


# ---------------------------------------------------------------------------
# Provider interfaces
# ---------------------------------------------------------------------------

class SpeechProvider(Protocol):
    name: str

    def synthesize(self, text: str, *, voice: str, rate: int,
                   dest: Path) -> float:
        """Synthesize speech to dest and return the *measured* duration."""
        ...


class PanelProvider(Protocol):
    name: str

    def render(self, scene: SceneExport, shot_index: int, label: str,
               dest: Path, *, width: int, height: int) -> None:
        ...


class FixtureSpeech:
    """Deterministic offline speech fixture (tests; no TTS engine)."""

    name = "fixture"

    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate

    def synthesize(self, text: str, *, voice: str, rate: int,
                   dest: Path) -> float:
        words = max(1, len(text.split()))
        duration = round(0.30 * words + 0.25, 3)
        frames = int(self.sample_rate * duration)
        amplitude = 1600
        with wave.open(str(dest), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(self.sample_rate)
            samples = b"".join(
                struct.pack("<h", int(amplitude * math.sin(2 * math.pi * 220 * i
                                                           / self.sample_rate)))
                for i in range(frames))
            handle.writeframes(samples)
        return _probe_duration(dest)


class SapiSpeech:
    """Windows SAPI speech, measured from the produced WAV via ffprobe."""

    name = "sapi"

    _SCRIPT = r"""
param([string]$TextFile, [string]$Out, [string]$Voice, [int]$Rate)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SetOutputToWaveFile($Out)
if ($Voice) { $s.SelectVoice($Voice) }
$s.Rate = $Rate
$s.Speak([System.IO.File]::ReadAllText($TextFile))
$s.Dispose()
"""

    def __init__(self, work_dir: Path, timeout_s: float = 120.0):
        self.work_dir = work_dir
        self.timeout_s = timeout_s

    def synthesize(self, text: str, *, voice: str, rate: int,
                   dest: Path) -> float:
        if sys.platform != "win32":
            raise CompileError("SAPI speech is only available on Windows")
        self.work_dir.mkdir(parents=True, exist_ok=True)
        script = self.work_dir / "sapi.ps1"
        if not script.is_file():
            script.write_text(self._SCRIPT, encoding="utf-8")
        text_file = dest.with_suffix(".txt")
        text_file.write_text(text, encoding="utf-8")
        completed = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
             "-File", str(script), "-TextFile", str(text_file),
             "-Out", str(dest), "-Voice", voice, "-Rate", str(rate)],
            capture_output=True, text=True, timeout=self.timeout_s,
            check=False)
        if completed.returncode != 0 or not dest.is_file():
            raise CompileError(
                f"SAPI synthesis failed for {dest.name}: "
                f"{(completed.stderr or completed.stdout or '')[-300:]}")
        return _probe_duration(dest)


class TemplatePanels:
    """Deterministic procedural panel painter (no layout model)."""

    name = "template"

    def render(self, scene: SceneExport, shot_index: int, label: str,
               dest: Path, *, width: int, height: int) -> None:
        from PIL import Image, ImageDraw, ImageFont

        seed = int(hashlib.sha256(
            f"{scene.id}:{shot_index}".encode()).hexdigest()[:8], 16)
        top = (20 + seed % 40, 28 + (seed >> 8) % 40, 45 + (seed >> 16) % 60)
        bottom = (8, 10, 16 + (seed >> 24) % 30)
        image = Image.new("RGB", (width, height), top)
        draw = ImageDraw.Draw(image)
        horizon = int(height * 0.62)
        draw.rectangle([0, horizon, width, height], fill=bottom)
        # Deterministic framing marks.
        draw.rectangle([int(width * 0.08), int(height * 0.12),
                        int(width * 0.92), int(height * 0.88)],
                       outline=(90, 100, 120), width=2)
        for i in range(4):
            x = int(width * (0.16 + 0.2 * i))
            draw.line([(x, horizon - 40), (x, horizon + 80)],
                      fill=(70, 80, 100), width=3)
        try:
            font = ImageFont.truetype("arial.ttf", 34)
            small = ImageFont.truetype("arial.ttf", 22)
        except OSError:
            font = ImageFont.load_default()
            small = font
        location = scene.location or scene.id
        draw.text((int(width * 0.10), int(height * 0.18)), location,
                  fill=(225, 230, 240), font=font)
        subtitle = " · ".join(part for part in (
            scene.time_of_day, scene.mood) if part)
        if subtitle:
            draw.text((int(width * 0.10), int(height * 0.18) + 44),
                      subtitle, fill=(160, 175, 195), font=small)
        draw.text((int(width * 0.10), int(height * 0.80)), label,
                  fill=(200, 210, 225), font=small)
        dest.parent.mkdir(parents=True, exist_ok=True)
        image.save(dest)


# ---------------------------------------------------------------------------
# Compiled output
# ---------------------------------------------------------------------------

class CompiledShot(BaseModel):
    id: str
    scene_id: str
    kind: str
    duration_s: float
    start_s: float
    dialogue: str = ""
    speaker: str = ""
    speech_duration_s: float | None = None
    speech_asset: str = ""
    caption: str = ""
    panel_asset: str = ""


class CompiledProduction(BaseModel):
    production_id: str
    title: str
    project_path: str
    manifest_path: str
    shots: list[CompiledShot] = Field(default_factory=list)
    total_duration_s: float = 0.0
    validation_issues: list[str] = Field(default_factory=list)


@dataclass
class CompileResult:
    production: CompiledProduction
    project: VideoProject
    manifest: dict[str, Any] = field(default_factory=dict)
    output_dir: Path = Path(".")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _probe_duration(path: Path) -> float:
    completed = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, timeout=60, check=False)
    if completed.returncode != 0 or not completed.stdout.strip():
        raise CompileError(f"cannot measure audio duration: {path}")
    try:
        return round(float(completed.stdout.strip()), 3)
    except ValueError as exc:
        raise CompileError(f"invalid duration for {path}: {completed.stdout!r}") from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _round(value: float) -> float:
    return round(value + 1e-9, 3)


# ---------------------------------------------------------------------------
# Grouping beats into shots (generic; no production assumptions)
# ---------------------------------------------------------------------------

def plan_shots(narrative: NarrativeExport,
               options: CompileOptions) -> list[tuple[SceneExport, list[BeatExport]]]:
    shots: list[tuple[SceneExport, list[BeatExport]]] = []
    for scene in narrative.scenes:
        pending: list[BeatExport] = []
        for beat in scene.beats:
            if beat.kind == "dialogue":
                if pending:
                    shots.append((scene, pending))
                    pending = []
                shots.append((scene, [beat]))
            else:
                pending.append(beat)
                if len(pending) >= options.actions_per_shot:
                    shots.append((scene, pending))
                    pending = []
        if pending:
            shots.append((scene, pending))
    if not shots:
        raise CompileError("narrative produced no shots")
    return shots


# ---------------------------------------------------------------------------
# Compiler
# ---------------------------------------------------------------------------

class FilmCompiler:
    def __init__(self, *, speech: SpeechProvider, panels: PanelProvider,
                 options: CompileOptions | None = None):
        self.speech = speech
        self.panels = panels
        self.options = options or CompileOptions()

    def compile(self, narrative: NarrativeExport, output_dir: Path,
                *, render_to: Path | None = None) -> CompileResult:
        options = self.options
        output_dir = Path(output_dir)
        assets = output_dir / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        self._validate_narrative(narrative)

        characters = {c.id: c for c in narrative.characters}
        planned = plan_shots(narrative, options)
        scenes: list[Scene] = []
        compiled_shots: list[CompiledShot] = []
        manifest_shots: list[dict[str, Any]] = []
        cursor = 0.0

        for index, (scene, beats) in enumerate(planned):
            shot_id = f"{scene.id}-{index + 1:02d}"
            dialogue_beats = [b for b in beats if b.kind == "dialogue"]
            if len(dialogue_beats) > 1:
                raise CompileError(
                    f"{shot_id}: dialogue shots carry exactly one line")
            layers: list[Layer] = []
            shot_duration: float
            speech_duration: float | None = None
            speech_asset = ""
            caption = ""
            speaker = ""
            dialogue_text = ""

            if dialogue_beats:
                beat = dialogue_beats[0]
                assert beat.dialogue is not None
                line = beat.dialogue
                character = characters.get(line.speaker)
                if character is None:
                    raise CompileError(
                        f"{shot_id}: unknown speaker {line.speaker!r}")
                voice = line.voice or character.voice
                if not voice:
                    raise CompileError(
                        f"{shot_id}: speaker {line.speaker!r} has no voice")
                rate = line.rate if line.rate is not None else character.rate
                audio_name = f"{shot_id}-voice.wav"
                speech_path = assets / audio_name
                speech_duration = self.speech.synthesize(
                    line.text, voice=voice, rate=rate, dest=speech_path)
                if speech_duration <= 0:
                    raise CompileError(f"{shot_id}: measured speech is empty")
                caption = f"{character.name}: {line.text}"
                if len(caption) > options.max_caption_chars:
                    raise CompileError(
                        f"{shot_id}: caption needs {len(caption)} chars "
                        f"(max {options.max_caption_chars}); refusing to "
                        "truncate dialogue")
                shot_duration = _round(max(
                    options.min_dialogue_s,
                    options.lead_in_s + speech_duration + options.tail_s))
                if shot_duration > options.max_shot_s:
                    raise CompileError(
                        f"{shot_id}: dialogue needs {shot_duration:.3f}s "
                        f"(max shot {options.max_shot_s:.3f}s); refusing to "
                        "truncate or overrun")
                speech_asset = f"assets/{audio_name}"
                speaker = line.speaker
                dialogue_text = line.text
                layers.append(Layer(
                    id=f"{shot_id}-voice", kind=LayerKind.AUDIO,
                    start=options.lead_in_s, duration=speech_duration,
                    source=speech_asset, volume=1.0))
                layers.append(Layer(
                    id=f"{shot_id}-caption", kind=LayerKind.TEXT,
                    start=options.lead_in_s, duration=speech_duration,
                    text=caption,
                    properties={"x": options.width // 2,
                                "y": int(options.height * 0.86),
                                "align": "center",
                                "font_size": options.caption_font_size,
                                "color": "white"}))
            else:
                hold = sum(beat.hold_s for beat in beats)
                shot_duration = _round(max(options.min_action_s, hold))
                if shot_duration > options.max_shot_s:
                    raise CompileError(
                        f"{shot_id}: action needs {shot_duration:.3f}s "
                        f"(max shot {options.max_shot_s:.3f}s)")

            panel_name = f"{shot_id}-panel.png"
            panel_path = assets / panel_name
            label = beats[0].summary or " / ".join(
                b.summary for b in beats if b.summary)
            self.panels.render(scene, index, label, panel_path,
                               width=options.width, height=options.height)
            animations: list[Animation] = []
            if options.panel_zoom > 1.0:
                animations.append(Animation(
                    property="scale", from_value=1.0,
                    to_value=options.panel_zoom, start=0.0,
                    duration=shot_duration, easing="linear"))
            layers.insert(0, Layer(
                id=f"{shot_id}-panel", kind=LayerKind.IMAGE, start=0.0,
                duration=shot_duration, source=f"assets/{panel_name}",
                fit="cover", animations=animations))

            scenes.append(Scene(id=shot_id, duration=shot_duration,
                                layers=layers))
            compiled_shots.append(CompiledShot(
                id=shot_id, scene_id=scene.id,
                kind="dialogue" if dialogue_beats else "action",
                duration_s=shot_duration, start_s=_round(cursor),
                dialogue=dialogue_text, speaker=speaker,
                speech_duration_s=speech_duration,
                speech_asset=speech_asset, caption=caption,
                panel_asset=f"assets/{panel_name}"))
            manifest_shots.append({
                "id": shot_id, "scene_id": scene.id,
                "kind": "dialogue" if dialogue_beats else "action",
                "start_s": _round(cursor), "duration_s": shot_duration,
                "speech_duration_s": speech_duration,
                "speech_asset": speech_asset,
                "caption": caption, "speaker": speaker,
                "beats": [b.id for b in beats],
                "emotional_intent": [b.emotional_intent for b in beats
                                     if b.emotional_intent],
            })
            cursor = _round(cursor + shot_duration)

        project = VideoProject(
            title=narrative.title,
            canvas=Canvas(width=options.width, height=options.height,
                          fps=options.fps),
            scenes=scenes,
            metadata={"compiler": COMPILER_VERSION,
                      "production_id": narrative.production_id})
        project_path = output_dir / "project.json"
        project_path.write_text(
            project.model_dump_json(indent=2) + "\n", encoding="utf-8")

        # Validate deterministically against the written project and assets.
        from video_runtime.validation import validate_project
        report = validate_project(project, project_path=project_path.resolve(),
                                  probe_assets=True)
        issues = [f"{i.severity}:{i.code}:{i.path}" for i in report.issues
                  if i.severity == "error"]
        if issues:
            raise CompileError("compiled project failed validation: "
                               + "; ".join(issues))

        assets_digests = {
            path.name: sha256_file(path)
            for path in sorted(assets.iterdir()) if path.is_file()}
        manifest = {
            "schema_version": "0.1",
            "compiler": {"name": "vh09", "version": COMPILER_VERSION},
            "production_id": narrative.production_id,
            "title": narrative.title,
            "narrative_fingerprint": narrative.fingerprint(),
            "narrative_schema": narrative.schema_version,
            "options": options.model_dump(),
            "speech_provider": getattr(self.speech, "name", "unknown"),
            "panel_provider": getattr(self.panels, "name", "unknown"),
            "voices": {c.id: {"voice": c.voice, "rate": c.rate}
                       for c in narrative.characters},
            "shots": manifest_shots,
            "total_duration_s": _round(cursor),
            "project_sha256": sha256_file(project_path),
            "assets": assets_digests,
            "reproducibility": {
                "replay": True,
                "rebuild": True,
                "regenerate": getattr(self.speech, "name", "") == "sapi",
            },
        }
        manifest_path = output_dir / "build-manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

        production = CompiledProduction(
            production_id=narrative.production_id, title=narrative.title,
            project_path=str(project_path),
            manifest_path=str(manifest_path),
            shots=compiled_shots, total_duration_s=_round(cursor),
            validation_issues=[f"{i.severity}:{i.code}:{i.path}"
                               for i in report.issues])

        if render_to is not None:
            from video_runtime.rendering import render_project
            render_project(project, Path(render_to), renderer="ffmpeg",
                           source_root=project_path.parent)
        return CompileResult(production=production, project=project,
                             manifest=manifest, output_dir=output_dir)

    @staticmethod
    def _validate_narrative(narrative: NarrativeExport) -> None:
        if narrative.schema_version != NARRATIVE_SCHEMA:
            raise CompileError(
                f"unsupported narrative schema {narrative.schema_version!r}; "
                f"expected {NARRATIVE_SCHEMA!r}")
        character_ids = [c.id for c in narrative.characters]
        if len(character_ids) != len(set(character_ids)):
            raise CompileError("duplicate character ids")
        scene_ids = [s.id for s in narrative.scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise CompileError("duplicate scene ids")
        beat_ids: list[str] = []
        for scene in narrative.scenes:
            for beat in scene.beats:
                beat_ids.append(beat.id)
                if beat.kind == "dialogue":
                    if beat.dialogue is None:
                        raise CompileError(
                            f"beat {beat.id}: dialogue beat has no dialogue")
                    if not beat.dialogue.text.strip():
                        raise CompileError(
                            f"beat {beat.id}: empty dialogue text")
                elif beat.dialogue is not None:
                    raise CompileError(
                        f"beat {beat.id}: action beat carries dialogue")
        if len(beat_ids) != len(set(beat_ids)):
            raise CompileError("duplicate beat ids")


def load_narrative(path: Path) -> NarrativeExport:
    try:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CompileError(f"cannot read narrative {path}: {exc}") from exc
    return NarrativeExport.model_validate(payload)
