from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

from .models import (
    Animation,
    AnimationProperty,
    Easing,
    Layer,
    LayerKind,
    MediaFit,
    TransitionKind,
    VideoProject,
)
from .rendering import RenderError, RenderResult


class FFmpegRenderer:
    """Deterministic FFmpeg compiler for the canonical Video IR.

    Scenes are rendered independently and then composed with cut/fade
    transitions. This keeps scene-transition semantics above individual layers
    and prevents renderer-specific transition hacks from leaking into the IR.
    """

    name = "ffmpeg"

    def __init__(self) -> None:
        self._text_dir = Path(tempfile.gettempdir()) / "video-harness-text"

    supported_kinds = {
        LayerKind.TEXT,
        LayerKind.SHAPE,
        LayerKind.IMAGE,
        LayerKind.VIDEO,
        LayerKind.AUDIO,
    }
    supported_animation_properties = {
        AnimationProperty.X,
        AnimationProperty.Y,
        AnimationProperty.OPACITY,
        AnimationProperty.SCALE,
        AnimationProperty.ROTATION,
    }

    @classmethod
    def _default_font_candidates(cls) -> tuple[Path, ...]:
        windir = Path(os.environ.get("WINDIR", "C:/Windows"))
        return (
            windir / "Fonts" / "segoeui.ttf",
            windir / "Fonts" / "arial.ttf",
            windir / "Fonts" / "calibri.ttf",
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/Library/Fonts/Arial.ttf"),
        )

    @classmethod
    def _default_font(cls) -> Path:
        for candidate in cls._default_font_candidates():
            if candidate.is_file():
                return candidate
        raise RenderError(
            "no usable default font was found for FFmpeg drawtext; "
            "install Segoe UI/Arial, DejaVu Sans, or Liberation Sans"
        )

    @staticmethod
    def _escape_font_path(path: Path) -> str:
        # FFmpeg filter syntax treats ':' specially. Forward slashes also avoid
        # backslash escaping problems on Windows.
        return path.as_posix().replace(":", "\\:").replace("'", "\\'")

    def render(
        self,
        project: VideoProject,
        output_path: Path,
        *,
        source_root: Path = Path("."),
    ) -> RenderResult:
        executable = shutil.which("ffmpeg")
        if executable is None:
            raise RenderError("ffmpeg was not found on PATH")

        unsupported = [
            layer
            for scene in project.scenes
            for layer in scene.layers
            if layer.kind not in self.supported_kinds
        ]
        if unsupported:
            details = ", ".join(f"{layer.id}:{layer.kind.value}" for layer in unsupported)
            raise RenderError(f"ffmpeg renderer does not yet support layer: {details}")

        unsupported_animations = [
            (layer, animation)
            for scene in project.scenes
            for layer in scene.layers
            for animation in layer.animations
            if animation.property not in self.supported_animation_properties
            or (
                animation.property
                in {AnimationProperty.OPACITY, AnimationProperty.SCALE, AnimationProperty.ROTATION}
                and layer.kind not in {LayerKind.IMAGE, LayerKind.VIDEO}
            )
        ]
        if unsupported_animations:
            details = ", ".join(
                f"{layer.id}:{animation.property.value}/{animation.easing.value}"
                for layer, animation in unsupported_animations
            )
            raise RenderError(f"ffmpeg renderer does not support animation for layer: {details}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._text_dir = output_path.parent / f".{output_path.stem}.text"
        self._text_dir.mkdir(parents=True, exist_ok=True)
        command = self.build_command(
            project,
            output_path,
            executable=executable,
            source_root=source_root,
        )
        if len(subprocess.list2cmdline(command)) > self._command_limit():
            if not self._can_batch(project):
                raise RenderError(
                    "ffmpeg command exceeds the platform command-line limit "
                    "and the project has non-cut transitions; scene batching "
                    "is only qualified for cut-only projects")
            return self._render_batched(
                project, output_path, executable=executable,
                source_root=source_root)
        completed = subprocess.run(command, capture_output=True, text=True, check=False)
        if completed.returncode != 0:
            diagnostic = completed.stderr.strip().splitlines()
            tail = "\n".join(diagnostic[-16:])
            raise RenderError(f"ffmpeg render failed ({completed.returncode})\n{tail}")

        return RenderResult(output_path=output_path, renderer=self.name, duration=project.duration)

    def build_command(
        self,
        project: VideoProject,
        output_path: Path,
        *,
        executable: str = "ffmpeg",
        source_root: Path = Path("."),
    ) -> list[str]:
        command = [executable, "-y"]

        media_inputs: dict[str, int] = {}
        next_input = 0
        for scene in project.scenes:
            for layer in scene.layers:
                if layer.kind not in {LayerKind.IMAGE, LayerKind.VIDEO, LayerKind.AUDIO}:
                    continue
                resolved = self._resolve_source(layer, source_root)
                # Forward slashes are accepted by FFmpeg on every platform and
                # keep command graphs stable across Windows and POSIX hosts.
                resolved_arg = resolved.as_posix()
                if layer.kind == LayerKind.IMAGE:
                    command.extend(["-loop", "1", "-i", resolved_arg])
                elif layer.loop:
                    command.extend(["-stream_loop", "-1", "-i", resolved_arg])
                else:
                    command.extend(["-i", resolved_arg])
                media_inputs[layer.id] = next_input
                next_input += 1

        filters: list[str] = []
        scene_labels: list[str] = []
        audio_labels: list[str] = []
        global_scene_offset = 0.0

        for scene_index, scene in enumerate(project.scenes):
            visual_label = f"scene{scene_index}_0"
            background = str(scene.metadata.get("background", project.metadata.get("background", "black")))
            filters.append(
                f"color=c={background}:s={project.canvas.width}x{project.canvas.height}:"
                f"r={project.canvas.fps}:d={scene.duration:g}[{visual_label}]"
            )
            visual_index = 0

            for layer in scene.layers:
                local_start = layer.start
                local_end = layer.start + layer.duration
                next_visual = f"scene{scene_index}_{visual_index + 1}"

                if layer.kind == LayerKind.TEXT:
                    filters.append(
                        f"[{visual_label}]{self._text_filter(layer, local_start, local_end)}[{next_visual}]"
                    )
                    visual_label = next_visual
                    visual_index += 1
                elif layer.kind == LayerKind.SHAPE:
                    filters.append(
                        f"[{visual_label}]{self._shape_filter(layer, local_start, local_end)}[{next_visual}]"
                    )
                    visual_label = next_visual
                    visual_index += 1
                elif layer.kind in {LayerKind.IMAGE, LayerKind.VIDEO}:
                    input_index = media_inputs[layer.id]
                    media_label = f"m{scene_index}_{input_index}"
                    filters.append(
                        self._prepare_visual_media(
                            layer,
                            input_index,
                            media_label,
                            local_start,
                            project,
                        )
                    )
                    x_expr = self._position_expr(
                        layer,
                        AnimationProperty.X,
                        layer.properties.get("x", 0),
                        local_start,
                    )
                    y_expr = self._position_expr(
                        layer,
                        AnimationProperty.Y,
                        layer.properties.get("y", 0),
                        local_start,
                    )
                    filters.append(
                        f"[{visual_label}][{media_label}]overlay=x='{x_expr}':y='{y_expr}':"
                        f"eof_action=pass:enable='between(t,{local_start:g},{local_end:g})'[{next_visual}]"
                    )
                    visual_label = next_visual
                    visual_index += 1
                elif layer.kind == LayerKind.AUDIO:
                    input_index = media_inputs[layer.id]
                    audio_label = f"a{scene_index}_{input_index}"
                    global_start = global_scene_offset + layer.start
                    delay_ms = max(0, round(global_start * 1000))
                    filters.append(
                        self._audio_filter(
                            project,
                            scene_index,
                            layer,
                            input_index,
                            audio_label,
                            delay_ms,
                        )
                    )
                    audio_labels.append(audio_label)

            scene_output = f"scene{scene_index}"
            filters.append(
                f"[{visual_label}]trim=duration={scene.duration:g},setpts=PTS-STARTPTS[{scene_output}]"
            )
            scene_labels.append(scene_output)

            global_scene_offset += scene.duration
            if scene_index < len(project.scenes) - 1:
                global_scene_offset -= scene.transition_out.duration

        visual_output = self._compose_scenes(project, scene_labels, filters)

        final_audio: str | None = None
        if audio_labels:
            joined = "".join(f"[{label}]" for label in audio_labels)
            filters.append(
                f"{joined}amix=inputs={len(audio_labels)}:duration=longest:normalize=0[aout]"
            )
            final_audio = "aout"

        command.extend(["-filter_complex", ";".join(filters), "-map", f"[{visual_output}]"])
        if final_audio:
            command.extend(["-map", f"[{final_audio}]", "-c:a", "aac", "-b:a", "192k"])
        command.extend(
            [
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-t",
                f"{project.duration:g}",
                "-movflags",
                "+faststart",
                str(output_path),
            ]
        )
        return command

    @staticmethod
    def _command_limit() -> int:
        return 28_000 if os.name == "nt" else 120_000

    @staticmethod
    def _can_batch(project: VideoProject) -> bool:
        return all(scene.transition_out.kind == TransitionKind.CUT
                   for scene in project.scenes)

    @staticmethod
    def _write_silence(path: Path, duration_s: float) -> None:
        """Write a mono 44.1 kHz silence track for scenes without audio."""
        frames = int(round(duration_s * 44100))
        with wave.open(str(path), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(44100)
            chunk = b"\x00\x00" * 44100
            remaining = frames
            while remaining > 0:
                count = min(remaining, 44100)
                handle.writeframes(chunk[:count * 2])
                remaining -= count

    def _render_batched(
        self,
        project: VideoProject,
        output_path: Path,
        *,
        executable: str,
        source_root: Path,
    ) -> RenderResult:
        """Render cut-only scenes separately and concat the intermediates.

        This is the smallest compatible repair for the Windows command-line
        limit: each scene has a short filtergraph, and the canonical
        VideoProject semantics (one scene, one local timeline) are preserved.
        """
        output_path = output_path.resolve()
        batch_dir = output_path.parent / f".{output_path.stem}.batches"
        batch_dir.mkdir(parents=True, exist_ok=True)
        silent_path: Path | None = None
        if any(not any(layer.kind == LayerKind.AUDIO for layer in scene.layers)
               for scene in project.scenes):
            silent_path = batch_dir / "silence.wav"
            self._write_silence(
                silent_path, max(scene.duration for scene in project.scenes) + 1.0)
        scene_paths: list[Path] = []
        scene_commands: list[dict] = []
        for index, scene in enumerate(project.scenes):
            if silent_path is not None and not any(
                    layer.kind == LayerKind.AUDIO for layer in scene.layers):
                scene = scene.model_copy(update={"layers": [
                    *scene.layers,
                    Layer(id=f"{scene.id}-silence", kind=LayerKind.AUDIO,
                          duration=scene.duration,
                          source=silent_path.as_posix(),
                          fit=MediaFit.CONTAIN),
                ]})
            subproject = VideoProject(
                title=f"{project.title} / scene {index + 1}",
                canvas=project.canvas,
                scenes=[scene],
                metadata={**project.metadata, "batch_parent": project.title},
            )
            scene_path = batch_dir / f"scene-{index + 1:04d}.mp4"
            command = self.build_command(
                subproject, scene_path, executable=executable,
                source_root=source_root)
            command_length = len(subprocess.list2cmdline(command))
            if command_length > self._command_limit():
                raise RenderError(
                    f"scene {scene.id} still exceeds the command-line limit "
                    f"({command_length} chars)")
            completed = subprocess.run(command, capture_output=True, text=True,
                                       check=False)
            if completed.returncode != 0:
                diagnostic = completed.stderr.strip().splitlines()
                raise RenderError(
                    f"batched scene {scene.id} failed ({completed.returncode})\n"
                    + "\n".join(diagnostic[-12:]))
            scene_paths.append(scene_path)
            scene_commands.append({"scene": scene.id,
                                   "command_length": command_length,
                                   "path": scene_path.name})
        concat_list = batch_dir / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{path.as_posix()}'" for path in scene_paths) +
            "\n", encoding="utf-8", newline="\n")
        concat_command = [
            executable, "-y", "-f", "concat", "-safe", "0",
            "-i", concat_list.as_posix(), "-c", "copy",
            "-movflags", "+faststart", output_path.as_posix(),
        ]
        completed = subprocess.run(concat_command, capture_output=True,
                                   text=True, check=False)
        if completed.returncode != 0:
            diagnostic = completed.stderr.strip().splitlines()
            raise RenderError(
                f"batched concat failed ({completed.returncode})\n"
                + "\n".join(diagnostic[-12:]))
        (output_path.parent / f"{output_path.stem}.batches.json").write_text(
            json.dumps(
                {"schema_version": "ffmpeg-batches/0.1",
                 "reason": "command line exceeded platform limit",
                 "scenes": scene_commands,
                 "concat": concat_command},
                indent=2) + "\n", encoding="utf-8")
        return RenderResult(output_path=output_path, renderer=self.name,
                            duration=project.duration)

    def _compose_scenes(
        self,
        project: VideoProject,
        scene_labels: list[str],
        filters: list[str],
    ) -> str:
        if not scene_labels:
            raise RenderError("cannot render a project with no scenes")
        if len(scene_labels) == 1:
            return scene_labels[0]

        current = scene_labels[0]
        current_duration = project.scenes[0].duration
        for index in range(1, len(scene_labels)):
            previous_scene = project.scenes[index - 1]
            next_label = scene_labels[index]
            output = f"timeline{index}"
            transition = previous_scene.transition_out

            if transition.kind == TransitionKind.FADE:
                offset = current_duration - transition.duration
                filters.append(
                    f"[{current}][{next_label}]xfade=transition=fade:"
                    f"duration={transition.duration:g}:offset={offset:g}[{output}]"
                )
                current_duration += project.scenes[index].duration - transition.duration
            else:
                filters.append(
                    f"[{current}][{next_label}]concat=n=2:v=1:a=0[{output}]"
                )
                current_duration += project.scenes[index].duration
            current = output
        return current

    def _audio_filter(
        self,
        project: VideoProject,
        scene_index: int,
        layer: Layer,
        input_index: int,
        output_label: str,
        delay_ms: int,
    ) -> str:
        operations = [
            f"atrim=start={layer.source_start:g}:duration={layer.duration:g}",
            "asetpts=PTS-STARTPTS",
            f"volume={layer.volume:g}",
        ]
        scene = project.scenes[scene_index]

        if scene_index > 0:
            incoming = project.scenes[scene_index - 1].transition_out
            if incoming.kind == TransitionKind.FADE and layer.start < incoming.duration:
                fade_duration = min(layer.duration, incoming.duration - layer.start)
                if fade_duration > 0:
                    operations.append(f"afade=t=in:st=0:d={fade_duration:g}")

        outgoing = scene.transition_out
        if outgoing.kind == TransitionKind.FADE:
            transition_start = scene.duration - outgoing.duration
            layer_end = layer.start + layer.duration
            if layer_end > transition_start:
                fade_start = max(0.0, transition_start - layer.start)
                fade_duration = min(outgoing.duration, layer.duration - fade_start)
                if fade_duration > 0:
                    operations.append(
                        f"afade=t=out:st={fade_start:g}:d={fade_duration:g}"
                    )

        operations.append(f"adelay={delay_ms}|{delay_ms}")
        return f"[{input_index}:a]{','.join(operations)}[{output_label}]"

    def _prepare_visual_media(
        self,
        layer: Layer,
        input_index: int,
        output_label: str,
        local_start: float,
        project: VideoProject,
    ) -> str:
        width = int(layer.properties.get("width", project.canvas.width))
        height = int(layer.properties.get("height", project.canvas.height))
        if layer.fit == MediaFit.CONTAIN:
            sizing = f"scale={width}:{height}:force_original_aspect_ratio=decrease"
        elif layer.fit == MediaFit.COVER:
            sizing = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height}"
            )
        else:
            sizing = f"scale={width}:{height}"

        trim = f"trim=duration={layer.duration:g}"
        if layer.kind == LayerKind.VIDEO and layer.source_start:
            trim = f"trim=start={layer.source_start:g}:duration={layer.duration:g}"

        operations = [trim, "setpts=PTS-STARTPTS", sizing, "format=rgba"]
        scale_animation = self._animation(layer, AnimationProperty.SCALE)
        if scale_animation:
            expr = self._value_expression(scale_animation, 0.0, time_symbol="t")
            operations.append(f"scale=w='iw*({expr})':h='ih*({expr})':eval=frame")

        rotation_animation = self._animation(layer, AnimationProperty.ROTATION)
        if rotation_animation:
            expr = self._value_expression(rotation_animation, 0.0, time_symbol="t")
            operations.append(f"rotate=angle='({expr})*PI/180':fillcolor=none")

        opacity_animation = self._animation(layer, AnimationProperty.OPACITY)
        if opacity_animation is None:
            operations.append(f"setpts=PTS+{local_start:g}/TB")
            return f"[{input_index}:v]{','.join(operations)}[{output_label}]"
        # Animated opacity must scale the SOURCE alpha per frame. geq's own
        # alpha accessors do not expose it, so: split off a copy, extract its
        # alpha as gray, scale that by the animated expression, and merge it
        # back. Transparent regions stay transparent instead of turning into
        # opaque black (their RGB is 0,0,0); opaque inputs are unaffected.
        expr = self._value_expression(opacity_animation, 0.0, time_symbol="T")
        base, mask = f"{output_label}_base", f"{output_label}_mask"
        # rotate/scale may drop the alpha plane; reassert rgba so the
        # extracted mask always exists (opaque inputs yield a full mask).
        operations.append("format=rgba")
        return (
            f"[{input_index}:v]{','.join(operations)},split=2[{base}][{output_label}_src];"
            f"[{output_label}_src]alphaextract,format=gray,"
            f"geq=lum='p(X,Y)*({expr})'[{mask}];"
            f"[{base}]format=yuv420p[{base}_v];"
            f"[{base}_v][{mask}]alphamerge,format=rgba,"
            f"setpts=PTS+{local_start:g}/TB[{output_label}]"
        )

    def _text_filter(self, layer: Layer, start: float, end: float) -> str:
        props = layer.properties
        text = layer.text or ""
        text_path = self._text_dir / f"{layer.id}.txt"
        text_path.parent.mkdir(parents=True, exist_ok=True)
        text_path.write_text(text, encoding="utf-8")
        textfile = self._escape_font_path(text_path)
        fontsize = int(props.get("font_size", 64))
        color = str(props.get("color", "white"))
        align = str(props.get("align", "left"))
        x_expr = self._position_expr(layer, AnimationProperty.X, props.get("x", "center"), start)
        y_expr = self._position_expr(layer, AnimationProperty.Y, props.get("y", "center"), start)

        if not self._has_animation(layer, AnimationProperty.X):
            if x_expr == "center":
                x_expr = "(w-text_w)/2"
            elif align == "center":
                x_expr = f"{float(x_expr):g}-text_w/2"
            elif align == "right":
                x_expr = f"{float(x_expr):g}-text_w"
        elif align == "center":
            x_expr = f"({x_expr})-text_w/2"
        elif align == "right":
            x_expr = f"({x_expr})-text_w"
        if not self._has_animation(layer, AnimationProperty.Y) and y_expr == "center":
            y_expr = "(h-text_h)/2"

        fontfile = self._escape_font_path(self._default_font())
        return (
            "drawtext="
            f"fontfile='{fontfile}':textfile='{textfile}':"
            f"x='{x_expr}':y='{y_expr}':"
            f"fontsize={fontsize}:fontcolor={color}:enable='between(t,{start:g},{end:g})'"
        )

    def _shape_filter(self, layer: Layer, start: float, end: float) -> str:
        props = layer.properties
        x_expr = self._position_expr(layer, AnimationProperty.X, props.get("x", 0), start)
        y_expr = self._position_expr(layer, AnimationProperty.Y, props.get("y", 0), start)
        width = float(props.get("width", 100))
        height = float(props.get("height", 100))
        color = str(props.get("color", "white"))
        opacity = float(props.get("opacity", 1.0))
        return (
            "drawbox="
            f"x='{x_expr}':y='{y_expr}':w={width:g}:h={height:g}:"
            f"color={color}@{opacity:g}:t=fill:enable='between(t,{start:g},{end:g})'"
        )

    def _position_expr(
        self,
        layer: Layer,
        property_name: AnimationProperty,
        default: object,
        layer_start: float,
    ) -> str:
        animation = self._animation(layer, property_name)
        if animation is None:
            if default == "center":
                return "center"
            return f"{float(default):g}"
        return self._value_expression(animation, layer_start, time_symbol="t")

    def _value_expression(
        self,
        animation: Animation,
        layer_start: float,
        *,
        time_symbol: str,
    ) -> str:
        animation_start = layer_start + animation.start
        animation_end = animation_start + animation.duration
        progress = f"({time_symbol}-{animation_start:g})/{animation.duration:g}"
        eased = self._easing_expression(animation.easing, progress)
        delta = animation.to_value - animation.from_value
        moving = f"{animation.from_value:g}+({delta:g})*({eased})"
        return (
            f"if(lt({time_symbol},{animation_start:g}),{animation.from_value:g},"
            f"if(gt({time_symbol},{animation_end:g}),{animation.to_value:g},{moving}))"
        )

    @staticmethod
    def _easing_expression(easing: Easing, progress: str) -> str:
        if easing == Easing.LINEAR:
            return progress
        if easing == Easing.EASE_IN:
            return f"({progress})*({progress})"
        if easing == Easing.EASE_OUT:
            return f"1-(1-({progress}))*(1-({progress}))"
        return f"({progress})*({progress})*(3-2*({progress}))"

    @staticmethod
    def _animation(layer: Layer, property_name: AnimationProperty) -> Animation | None:
        return next((item for item in layer.animations if item.property == property_name), None)

    @staticmethod
    def _resolve_source(layer: Layer, source_root: Path) -> Path:
        source = Path(layer.source or "")
        return source if source.is_absolute() else source_root / source

    @staticmethod
    def _has_animation(layer: Layer, property_name: AnimationProperty) -> bool:
        return any(animation.property == property_name for animation in layer.animations)

    @staticmethod
    def _escape_filter_text(value: str) -> str:
        return (
            value.replace("\\", "\\\\")
            .replace("'", "\\'")
            .replace(":", "\\:")
            .replace("%", "\\%")
        )
