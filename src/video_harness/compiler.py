"""VH-09A: narrative-to-film compiler with timing policy, actions, staging.

This extends the frozen VH-09 compiler (compatible with v0.1 narratives)
with:

- versioned NarrativeExport v0.2: typed action directives and scene props;
- cinematic timing policies (compact / natural / dramatic / fixed target);
- multiple dialogue turns per shot without clipping speech;
- deterministic object ownership transitions via the canonical
  `video_runtime.cinematic.WorldState` (pickup/release/teleport checks);
- visible 2D staging (character translation, reach offset, prop attachment
  and hand-over) built from existing Video IR layer animations;
- explicit capability diagnostics: unsupported or approximated actions are
  reported, never silently claimed as full performance.

It deliberately does not create a second world-state or motion abstraction:
ownership is `WorldState`; animation is the existing `Animation` IR.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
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

COMPILER_VERSION = "vh09a-0.2"
NARRATIVE_SCHEMA = "0.2"
SUPPORTED_SCHEMAS = ("0.1", "0.2")

_HEX_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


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
    color: str | None = None
    stage: str = "ground"


class DialogueLine(BaseModel):
    speaker: str = Field(min_length=1)
    text: str = Field(min_length=1)
    voice: str | None = None
    rate: int | None = None


class ActionDirective(BaseModel):
    """A typed physical/cinematic action attached to a beat.

    Kinds map onto capabilities that either exist (walk via 2D stage
    translation; ownership via WorldState) or are explicitly approximated
    (turn/look/reach/reaction have no articulated pose in this pipeline).
    """

    kind: Literal["walk", "turn", "look", "reach", "pickup", "release",
                  "transfer", "reaction", "step_back", "step_lateral",
                  "restage_cut", "set_view"]
    actor: str = Field(min_length=1)
    target_actor: str | None = None
    object_id: str | None = None
    surface: str | None = None
    position: list[float] | None = None
    distance: float = 0.20
    view: str | None = None
    label: str = ""


class PropExport(BaseModel):
    id: str = Field(min_length=1)
    label: str = ""
    color: str = "#d8c07a"
    initial_holder: str | None = None
    initial_surface: str | None = None
    initial_position: list[float] | None = None


class BeatExport(BaseModel):
    id: str = Field(min_length=1)
    kind: Literal["action", "dialogue"]
    summary: str = ""
    dialogue: DialogueLine | None = None
    action: ActionDirective | None = None
    camera: str = ""
    hold_s: float = Field(default=2.0, gt=0)
    emotional_intent: str = ""


class SceneExport(BaseModel):
    id: str = Field(min_length=1)
    location: str = ""
    time_of_day: str = ""
    mood: str = ""
    props: list[PropExport] = Field(default_factory=list)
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


class TimingPolicy(BaseModel):
    """Reusable pacing policy; not a production-specific duration."""

    name: Literal["compact", "natural", "dramatic", "fixed"] = "natural"
    target_duration_s: float | None = None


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
    dialogue_turns_per_shot: int = 1
    pause_between_turns_s: float | None = None
    reaction_hold_s: float | None = None
    caption_font_size: int = 46
    max_caption_chars: int = 110
    panel_zoom: float = 1.03
    timing_policy: Literal["compact", "natural", "dramatic", "fixed"] = "natural"
    target_duration_s: float | None = None
    staging: bool = True


@dataclass
class ResolvedTiming:
    lead_s: float
    tail_s: float
    min_dialogue_s: float
    pause_s: float
    reaction_s: float


def resolve_timing(options: CompileOptions) -> ResolvedTiming:
    policy = options.timing_policy
    if policy == "compact":
        base = ResolvedTiming(0.15, 0.20, 1.20, 0.05, 0.0)
    elif policy == "dramatic":
        base = ResolvedTiming(0.50, 0.70, 2.50, 0.60, 0.90)
    elif policy in ("natural", "fixed"):
        base = ResolvedTiming(options.lead_in_s, options.tail_s,
                              options.min_dialogue_s, 0.25, 0.0)
    else:
        raise CompileError(f"unknown timing policy {policy!r}")
    if options.pause_between_turns_s is not None:
        base.pause_s = options.pause_between_turns_s
    if options.reaction_hold_s is not None:
        base.reaction_s = options.reaction_hold_s
    return base


# ---------------------------------------------------------------------------
# Provider interfaces
# ---------------------------------------------------------------------------

class SpeechProvider(Protocol):
    name: str

    def synthesize(self, text: str, *, voice: str, rate: int,
                   dest: Path) -> float:
        ...


class PanelProvider(Protocol):
    name: str

    def render(self, scene: SceneExport, shot_index: int, label: str,
               dest: Path, *, width: int, height: int) -> None:
        ...


class FixtureSpeech:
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
                struct.pack("<h", int(amplitude * math.sin(
                    2 * math.pi * 220 * i / self.sample_rate)))
                for i in range(frames))
            handle.writeframes(samples)
        return _probe_duration(dest)


class SapiSpeech:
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
    dialogue_lines: list[dict] = Field(default_factory=list)
    actions: list[dict] = Field(default_factory=list)
    extra_hold_s: float = 0.0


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


def _clamp(value: float, low: float = 0.12, high: float = 0.88) -> float:
    return max(low, min(high, value))


def _color(value: str | None, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    if value and _HEX_RE.match(value):
        return (int(value[1:3], 16), int(value[3:5], 16), int(value[5:7], 16))
    return fallback


# ---------------------------------------------------------------------------
# Grouping beats into shots (generic; no production assumptions)
# ---------------------------------------------------------------------------

def plan_shots(narrative: NarrativeExport,
               options: CompileOptions) -> list[tuple[SceneExport, list[BeatExport]]]:
    shots: list[tuple[SceneExport, list[BeatExport]]] = []
    max_turns = max(1, options.dialogue_turns_per_shot)
    for scene in narrative.scenes:
        pending_actions: list[BeatExport] = []
        pending_dialogue: list[BeatExport] = []

        def flush_actions() -> None:
            nonlocal pending_actions
            if pending_actions:
                shots.append((scene, pending_actions))
                pending_actions = []

        def flush_dialogue() -> None:
            nonlocal pending_dialogue
            if pending_dialogue:
                shots.append((scene, pending_dialogue))
                pending_dialogue = []

        for beat in scene.beats:
            if beat.kind == "dialogue":
                flush_actions()
                pending_dialogue.append(beat)
                if len(pending_dialogue) >= max_turns:
                    flush_dialogue()
            else:
                flush_dialogue()
                pending_actions.append(beat)
                if len(pending_actions) >= options.actions_per_shot:
                    flush_actions()
        flush_dialogue()
        flush_actions()
    if not shots:
        raise CompileError("narrative produced no shots")
    return shots


# ---------------------------------------------------------------------------
# World-state helpers (canonical cinematic.WorldState only)
# ---------------------------------------------------------------------------

def _initial_world(scene: SceneExport, characters: dict[str, CharacterExport]):
    from video_runtime.cinematic import WorldState

    objects: dict[str, dict] = {}
    for prop in scene.props:
        if prop.initial_holder is not None:
            if prop.initial_holder not in characters:
                raise CompileError(
                    f"{scene.id}/{prop.id}: unknown initial holder "
                    f"{prop.initial_holder!r}")
            holder = prop.initial_holder
            surface = None
            position = None
        else:
            holder = None
            surface = prop.initial_surface or "surface"
            position = prop.initial_position or [0.5, 0.0, 0.9]
        objects[prop.id] = {"holder": holder, "surface": surface,
                            "position": position, "env_ref": scene.id}
    return WorldState(objects=objects) if objects else None


def _apply_action(world, action: ActionDirective, *, scene_id: str,
                  characters: dict[str, CharacterExport]) -> None:
    from video_runtime.cinematic import CinematicError

    if action.actor not in characters:
        raise CompileError(f"{scene_id}: action actor {action.actor!r} unknown")
    if action.target_actor is not None and action.target_actor not in characters:
        raise CompileError(
            f"{scene_id}: action target_actor {action.target_actor!r} unknown")
    if world is None:
        if action.kind in ("pickup", "release", "transfer"):
            raise CompileError(
                f"{scene_id}: {action.kind} requires a scene prop")
        return
    obj = action.object_id
    if action.kind in ("pickup", "release", "transfer"):
        if not obj or obj not in world.objects:
            raise CompileError(
                f"{scene_id}: {action.kind} references unknown object {obj!r}")
    try:
        if action.kind == "pickup":
            world.objects = world.pickup(obj, action.actor).objects
        elif action.kind == "release":
            world.objects = world.release(
                obj, action.surface or "surface",
                action.position or [0.5, 0.0, 0.9]).objects
        elif action.kind == "transfer":
            if not action.target_actor:
                raise CompileError(
                    f"{scene_id}: transfer requires target_actor")
            holder = world.objects[obj].get("holder")
            if holder is None:
                world.objects = world.pickup(obj, action.actor).objects
            elif holder != action.actor:
                raise CompileError(
                    f"{scene_id}: transfer of {obj!r} from {holder!r}, "
                    f"not actor {action.actor!r}")
            world.objects = world.release(
                obj, "handoff", action.position or [0.5, 0.0, 0.9]).objects
            world.objects = world.pickup(obj, action.target_actor).objects
    except CinematicError as exc:
        raise CompileError(f"{scene_id}: invalid {action.kind}: {exc}") from exc


def _prop_screen_x(scene_props: dict[str, PropExport], obj: str,
                   world, positions: dict[str, float],
                   width: int) -> tuple[float, float]:
    """Return (x_pixels, y_pixels) for a prop under current state."""
    if world is None or obj not in world.objects:
        return width * 0.5, 720 * 0.70
    state = world.objects[obj]
    holder = state.get("holder")
    if holder:
        return positions.get(holder, 0.5) * width, 720 * 0.55
    position = state.get("position") or [0.5, 0.0, 0.9]
    return float(position[0]) * width, 720 * 0.70


def _sprite_character(character: CharacterExport, dest: Path,
                      fallback: tuple[int, int, int]) -> None:
    from PIL import Image, ImageDraw, ImageFont

    width, height = 180, 320
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    color = _color(character.color, fallback)
    dark = tuple(max(0, c - 45) for c in color)
    draw.ellipse([55, 18, 125, 88], fill=(232, 210, 190, 255),
                 outline=dark + (255,), width=3)
    draw.polygon([(45, 100), (135, 100), (155, 250), (25, 250)],
                 fill=color + (255,), outline=dark + (255,))
    draw.rectangle([52, 250, 78, 308], fill=dark + (255,))
    draw.rectangle([102, 250, 128, 308], fill=dark + (255,))
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    draw.text((10, 290), character.name, fill=(240, 240, 240, 255), font=font)
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest)


def _sprite_prop(prop: PropExport, dest: Path) -> None:
    from PIL import Image, ImageDraw

    width, height = 90, 66
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    color = _color(prop.color, (216, 192, 122))
    draw.rounded_rectangle([4, 8, 86, 58], radius=6,
                           fill=color + (255,),
                           outline=(90, 75, 40, 255), width=3)
    draw.line([20, 20, 70, 20], fill=(110, 95, 55, 255), width=2)
    draw.line([20, 32, 64, 32], fill=(110, 95, 55, 255), width=2)
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest)


# ---------------------------------------------------------------------------
# Compiler
# ---------------------------------------------------------------------------

@dataclass
class ShotDraft:
    scene: SceneExport
    beats: list[BeatExport]
    shot_id: str
    kind: str
    dialogue_lines: list[dict] = field(default_factory=list)
    speech_total_s: float = 0.0
    duration_s: float = 0.0
    extra_hold_s: float = 0.0
    caption: str = ""
    speaker: str = ""
    speech_asset: str = ""
    panel_name: str = ""


class FilmCompiler:
    def __init__(self, *, speech: SpeechProvider, panels: PanelProvider,
                 options: CompileOptions | None = None):
        self.speech = speech
        self.panels = panels
        self.options = options or CompileOptions()

    # -- planning / speech -------------------------------------------------
    def _draft_shots(self, narrative: NarrativeExport, assets: Path,
                     characters: dict[str, CharacterExport]) -> list[ShotDraft]:
        options = self.options
        timing = resolve_timing(options)
        planned = plan_shots(narrative, options)
        drafts: list[ShotDraft] = []
        for index, (scene, beats) in enumerate(planned):
            shot_id = f"{scene.id}-{index + 1:02d}"
            dialogue_beats = [b for b in beats if b.kind == "dialogue"]
            draft = ShotDraft(scene=scene, beats=beats, shot_id=shot_id,
                              kind="dialogue" if dialogue_beats else "action")
            if dialogue_beats:
                for beat in dialogue_beats:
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
                    audio_name = f"{shot_id}-line{len(draft.dialogue_lines) + 1}.wav"
                    speech_path = assets / audio_name
                    measured = self.speech.synthesize(
                        line.text, voice=voice, rate=rate, dest=speech_path)
                    if measured <= 0:
                        raise CompileError(f"{shot_id}: measured speech is empty")
                    caption = f"{character.name}: {line.text}"
                    if len(caption) > options.max_caption_chars:
                        raise CompileError(
                            f"{shot_id}: caption needs {len(caption)} chars "
                            f"(max {options.max_caption_chars}); refusing to "
                            "truncate dialogue")
                    draft.dialogue_lines.append({
                        "speaker": line.speaker,
                        "speaker_name": character.name,
                        "text": line.text,
                        "voice": voice,
                        "rate": rate,
                        "measured_s": measured,
                        "asset": f"assets/{audio_name}",
                        "caption": caption,
                    })
                pauses = timing.pause_s * (len(draft.dialogue_lines) - 1)
                draft.speech_total_s = _round(
                    sum(line["measured_s"] for line in draft.dialogue_lines) + pauses)
                reaction = timing.reaction_s if beats[0].emotional_intent else 0.0
                draft.duration_s = _round(max(
                    timing.min_dialogue_s,
                    timing.lead_s + draft.speech_total_s + timing.tail_s + reaction))
                if draft.duration_s > options.max_shot_s:
                    raise CompileError(
                        f"{shot_id}: dialogue needs {draft.duration_s:.3f}s "
                        f"(max shot {options.max_shot_s:.3f}s); refusing to "
                        "truncate or overrun")
                draft.caption = draft.dialogue_lines[0]["caption"]
                draft.speaker = draft.dialogue_lines[0]["speaker"]
                draft.speech_asset = draft.dialogue_lines[0]["asset"]
            else:
                hold = sum(beat.hold_s for beat in beats)
                reaction = timing.reaction_s if any(
                    b.emotional_intent for b in beats) else 0.0
                draft.duration_s = _round(max(options.min_action_s, hold + reaction))
                if draft.duration_s > options.max_shot_s:
                    raise CompileError(
                        f"{shot_id}: action needs {draft.duration_s:.3f}s "
                        f"(max shot {options.max_shot_s:.3f}s)")
            drafts.append(draft)
        return drafts

    def _apply_target(self, drafts: list[ShotDraft],
                      diagnostics: list[dict]) -> None:
        options = self.options
        target = options.target_duration_s
        if target is None:
            if options.timing_policy == "fixed":
                raise CompileError("fixed timing policy requires target_duration_s")
            return
        current = _round(sum(draft.duration_s for draft in drafts))
        if target < current - 0.05:
            diagnostics.append({
                "kind": "timing_target_impossible",
                "target_s": target, "minimum_s": current,
                "detail": "target shorter than measured dialogue minimum; "
                          "refusing to clip speech",
            })
            raise CompileError(
                f"target {target:.3f}s is impossible without clipping: "
                f"minimum measured duration is {current:.3f}s")
        slack = _round(target - current)
        if slack <= 0:
            return
        per = _round(slack / len(drafts))
        for index, draft in enumerate(drafts):
            extra = per
            if index == len(drafts) - 1:
                extra = _round(slack - per * (len(drafts) - 1))
            draft.extra_hold_s = extra
            draft.duration_s = _round(draft.duration_s + extra)
        actual = _round(sum(d.duration_s for d in drafts))
        diagnostics.append({
            "kind": "timing_target_met",
            "target_s": target, "actual_s": actual,
            "added_hold_s": slack,
            "detail": "target achieved by adding non-speech hold; no "
                      "dialogue was clipped",
        })

    # -- project assembly -------------------------------------------------
    def compile(self, narrative: NarrativeExport, output_dir: Path,
                *, render_to: Path | None = None) -> CompileResult:
        options = self.options
        output_dir = Path(output_dir)
        assets = output_dir / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        self._validate_narrative(narrative)
        characters = {c.id: c for c in narrative.characters}
        drafts = self._draft_shots(narrative, assets, characters)
        diagnostics: list[dict] = []
        self._apply_target(drafts, diagnostics)

        scenes: list[Scene] = []
        compiled_shots: list[CompiledShot] = []
        manifest_shots: list[dict[str, Any]] = []
        staging_manifest: list[dict] = []
        cursor = 0.0
        sprite_assets: dict[str, Path] = {}

        # Sprite assets are created once, deterministically.
        palette = [(72, 132, 168), (168, 72, 96), (96, 160, 112),
                   (160, 132, 72), (120, 104, 176)]
        for index, character in enumerate(narrative.characters):
            path = assets / f"char-{character.id}.png"
            _sprite_character(character, path, palette[index % len(palette)])
            sprite_assets[f"char:{character.id}"] = path
            prop_palette = {}

        for scene in narrative.scenes:
            for prop in scene.props:
                path = assets / f"prop-{prop.id}.png"
                _sprite_prop(prop, path)
                sprite_assets[f"prop:{prop.id}"] = path

        per_scene_drafts: dict[str, list[ShotDraft]] = {}
        for draft in drafts:
            per_scene_drafts.setdefault(draft.scene.id, []).append(draft)

        animation_index = 0
        for scene in narrative.scenes:
            scene_drafts = per_scene_drafts.get(scene.id, [])
            if not scene_drafts:
                continue
            characters_in_scene = [c for c in narrative.characters if any(
                (b.dialogue and b.dialogue.speaker == c.id) or
                (b.action and (b.action.actor == c.id or
                               b.action.target_actor == c.id))
                for b in scene.beats)]
            if not characters_in_scene:
                characters_in_scene = narrative.characters[:2]
            positions = {
                character.id: (0.30 + 0.40 * i / max(1, len(characters_in_scene) - 1))
                for i, character in enumerate(characters_in_scene)}
            world = _initial_world(scene, characters)
            initial_state = world.model_dump() if world is not None else None
            previous_boundary = world.model_copy(deep=True) if world is not None else None
            scene_props = {prop.id: prop for prop in scene.props}
            staging = options.staging and (
                bool(scene.props) or any(b.action for b in scene.beats))
            prop_x: dict[str, float] = {}
            for prop_id in scene_props:
                x, _y = _prop_screen_x(scene_props, prop_id, world, positions,
                                       options.width)
                prop_x[prop_id] = x
            action_records: list[dict] = []
            transitions: list[dict] = []

            for draft in scene_drafts:
                shot_id = draft.shot_id
                start_positions = dict(positions)
                start_world = world.model_copy(deep=True) if world is not None else None
                start_prop_x = dict(prop_x)
                shot_actions: list[dict] = []
                for beat in draft.beats:
                    if beat.action is None:
                        continue
                    _apply_action(world, beat.action, scene_id=scene.id,
                                  characters=characters)
                    kind = beat.action.kind
                    if kind == "walk":
                        delta = beat.action.distance
                        positions[beat.action.actor] = _clamp(
                            positions.get(beat.action.actor, 0.5) + delta)
                        status = "visible_2d_translation"
                        detail = "2D stage translation; no articulated rig"
                    elif kind == "reach":
                        target_x = positions.get(
                            beat.action.target_actor or beat.action.actor, 0.5)
                        here = positions.get(beat.action.actor, 0.5)
                        positions[beat.action.actor] = _clamp(
                            here + max(-0.05, min(0.05, target_x - here)))
                        status = "approximated_2d_offset"
                        detail = "reach approximated by a small stage offset"
                    elif kind == "step_back":
                        positions[beat.action.actor] = _clamp(
                            positions.get(beat.action.actor, 0.5) -
                            abs(beat.action.distance))
                        status = "visible_2d_translation"
                        detail = ("direction-aware backward step; facing "
                                  "unchanged; no root slide")
                    elif kind == "step_lateral":
                        status = "unsupported_approximation"
                        detail = ("true lateral stepping is unsupported; use "
                                  "restage_cut for a cut-based reposition")
                    elif kind == "restage_cut":
                        if beat.action.position:
                            positions[beat.action.actor] = _clamp(
                                beat.action.position[0])
                        else:
                            positions[beat.action.actor] = _clamp(
                                positions.get(beat.action.actor, 0.5) +
                                beat.action.distance)
                        status = "edit_restaging"
                        detail = ("cut-based restaging; no physical lateral "
                                  "movement or hip-abduction claim")
                    elif kind == "set_view":
                        status = "view_selection"
                        detail = f"view={beat.action.view or 'front'}"
                    elif kind in ("turn", "look", "reaction"):
                        status = "approximated_static"
                        detail = "no articulated pose/facial performance; intent recorded"
                    else:
                        status = "visible_2d_attachment"
                        detail = ("ownership via WorldState; prop attached in 2D"
                                  if kind != "release" else
                                  "ownership via WorldState; prop placed on surface in 2D")
                    shot_actions.append({
                        "beat_id": beat.id, "kind": kind,
                        "actor": beat.action.actor,
                        "target_actor": beat.action.target_actor,
                        "object_id": beat.action.object_id,
                        "status": status, "detail": detail,
                        "state_after": (world.model_dump()
                                        if world is not None else None),
                    })
                if world is not None:
                    if previous_boundary is not None:
                        try:
                            previous_boundary.check_teleport(world)
                        except Exception as exc:
                            raise CompileError(
                                f"{shot_id}: world continuity violation: {exc}") from exc
                    transitions.append({
                        "shot_id": shot_id,
                        "before": start_world.model_dump() if start_world else None,
                        "after": world.model_dump(),
                    })
                    previous_boundary = world.model_copy(deep=True)
                for prop_id in scene_props:
                    x, _y = _prop_screen_x(scene_props, prop_id, world, positions,
                                           options.width)
                    prop_x[prop_id] = x

                duration = draft.duration_s
                layers: list[Layer] = []
                panel_name = f"{shot_id}-panel.png"
                label = draft.beats[0].summary or " / ".join(
                    b.summary for b in draft.beats if b.summary)
                self.panels.render(scene, animation_index, label,
                                   assets / panel_name,
                                   width=options.width, height=options.height)
                draft.panel_name = panel_name
                animations: list[Animation] = []
                if options.panel_zoom > 1.0:
                    animations.append(Animation(
                        property="scale", from_value=1.0,
                        to_value=options.panel_zoom, start=0.0,
                        duration=duration, easing="linear"))
                layers.append(Layer(
                    id=f"{shot_id}-panel", kind=LayerKind.IMAGE, start=0.0,
                    duration=duration, source=f"assets/{panel_name}",
                    fit="cover", animations=animations))

                if staging:
                    for character in characters_in_scene:
                        start_x = start_positions.get(character.id, 0.5)
                        end_x = positions.get(character.id, start_x)
                        char_anim: list[Animation] = []
                        if abs(end_x - start_x) > 1e-4:
                            char_anim.append(Animation(
                                property="x",
                                from_value=start_x * options.width,
                                to_value=end_x * options.width,
                                start=0.0, duration=duration,
                                easing="ease_in_out"))
                        layers.append(Layer(
                            id=f"{shot_id}-char-{character.id}",
                            kind=LayerKind.IMAGE, start=0.0,
                            duration=duration,
                            source=f"assets/char-{character.id}.png",
                            fit="contain",
                            properties={
                                "x": start_x * options.width,
                                "y": options.height * 0.64,
                                "width": 180, "height": 320},
                            animations=char_anim))
                    for prop in scene.props:
                        x0 = start_prop_x.get(prop.id, options.width * 0.5)
                        x1 = prop_x.get(prop.id, x0)
                        holder = None
                        if world is not None and prop.id in world.objects:
                            holder = world.objects[prop.id].get("holder")
                        y = options.height * (0.55 if holder else 0.70)
                        prop_anim: list[Animation] = []
                        if abs(x1 - x0) > 0.5:
                            prop_anim.append(Animation(
                                property="x", from_value=x0, to_value=x1,
                                start=0.0, duration=duration,
                                easing="ease_in_out"))
                        layers.append(Layer(
                            id=f"{shot_id}-prop-{prop.id}",
                            kind=LayerKind.IMAGE, start=0.0,
                            duration=duration,
                            source=f"assets/prop-{prop.id}.png",
                            fit="contain",
                            properties={"x": x0, "y": y,
                                        "width": 90, "height": 66},
                            animations=prop_anim))

                if draft.dialogue_lines:
                    offset = resolve_timing(options).lead_s
                    for line in draft.dialogue_lines:
                        layers.append(Layer(
                            id=f"{shot_id}-voice-{len([l for l in layers if l.kind == LayerKind.AUDIO]) + 1}",
                            kind=LayerKind.AUDIO, start=offset,
                            duration=line["measured_s"],
                            source=line["asset"], volume=1.0))
                        layers.append(Layer(
                            id=f"{shot_id}-cap-{len([l for l in layers if l.kind == LayerKind.TEXT]) + 1}",
                            kind=LayerKind.TEXT, start=offset,
                            duration=line["measured_s"],
                            text=line["caption"],
                            properties={"x": options.width // 2,
                                        "y": int(options.height * 0.86),
                                        "align": "center",
                                        "font_size": options.caption_font_size,
                                        "color": "white"}))
                        offset = _round(
                            offset + line["measured_s"] + resolve_timing(options).pause_s)
                scenes.append(Scene(id=shot_id, duration=duration, layers=layers))
                compiled = CompiledShot(
                    id=shot_id, scene_id=scene.id, kind=draft.kind,
                    duration_s=duration, start_s=_round(cursor),
                    dialogue=draft.dialogue_lines[0]["text"] if draft.dialogue_lines else "",
                    speaker=draft.speaker,
                    speech_duration_s=(draft.speech_total_s
                                       if draft.dialogue_lines else None),
                    speech_asset=draft.speech_asset,
                    caption=draft.caption,
                    panel_asset=f"assets/{panel_name}",
                    dialogue_lines=[{
                        "speaker": line["speaker"],
                        "speaker_name": line["speaker_name"],
                        "text": line["text"],
                        "measured_s": line["measured_s"],
                        "asset": line["asset"],
                        "caption": line["caption"],
                    } for line in draft.dialogue_lines],
                    actions=shot_actions,
                    extra_hold_s=draft.extra_hold_s)
                compiled_shots.append(compiled)
                manifest_shots.append({
                    "id": shot_id, "scene_id": scene.id, "kind": draft.kind,
                    "start_s": _round(cursor), "duration_s": duration,
                    "speech_duration_s": compiled.speech_duration_s,
                    "speech_asset": draft.speech_asset,
                    "dialogue_lines": compiled.dialogue_lines,
                    "caption": draft.caption, "speaker": draft.speaker,
                    "extra_hold_s": draft.extra_hold_s,
                    "beats": [b.id for b in draft.beats],
                    "actions": shot_actions,
                    "emotional_intent": [b.emotional_intent for b in draft.beats
                                         if b.emotional_intent],
                })
                action_records.extend(shot_actions)
                cursor = _round(cursor + duration)
                animation_index += 1

            staging_manifest.append({
                "scene_id": scene.id,
                "enabled": staging,
                "characters": [c.id for c in characters_in_scene],
                "props": [p.id for p in scene.props],
                "initial_state": initial_state,
                "final_state": world.model_dump() if world is not None else None,
                "transitions": transitions,
                "actions": action_records,
                "prop_screen_x": {k: round(v, 2) for k, v in prop_x.items()},
            })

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
        timing = resolve_timing(options)
        manifest = {
            "schema_version": "0.2",
            "compiler": {"name": "vh09a", "version": COMPILER_VERSION},
            "production_id": narrative.production_id,
            "title": narrative.title,
            "narrative_fingerprint": narrative.fingerprint(),
            "narrative_schema": narrative.schema_version,
            "options": options.model_dump(),
            "timing": {
                "policy": options.timing_policy,
                "target_duration_s": options.target_duration_s,
                "resolved": timing.__dict__,
                "diagnostics": diagnostics,
                "actual_duration_s": _round(cursor),
            },
            "speech_provider": getattr(self.speech, "name", "unknown"),
            "panel_provider": getattr(self.panels, "name", "unknown"),
            "voices": {c.id: {"voice": c.voice, "rate": c.rate}
                       for c in narrative.characters},
            "shots": manifest_shots,
            "staging": staging_manifest,
            "action_coverage": action_records,
            "capabilities": {
                "walk": "visible_2d_translation",
                "reach": "approximated_2d_offset",
                "turn/look/reaction": "approximated_static",
                "pickup/release/transfer": "world_state_plus_visible_2d_attachment",
                "articulated_rig": "existing Blender puppet (single character); "
                                   "not integrated in this compiler",
                "facial_performance": "unsupported",
                "director_model": "not_evaluated",
            },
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
        if narrative.schema_version not in SUPPORTED_SCHEMAS:
            raise CompileError(
                f"unsupported narrative schema {narrative.schema_version!r}; "
                f"supported: {list(SUPPORTED_SCHEMAS)}")
        character_ids = [c.id for c in narrative.characters]
        if len(character_ids) != len(set(character_ids)):
            raise CompileError("duplicate character ids")
        scene_ids = [s.id for s in narrative.scenes]
        if len(scene_ids) != len(set(scene_ids)):
            raise CompileError("duplicate scene ids")
        beat_ids: list[str] = []
        for scene in narrative.scenes:
            prop_ids = [p.id for p in scene.props]
            if len(prop_ids) != len(set(prop_ids)):
                raise CompileError(f"{scene.id}: duplicate prop ids")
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
