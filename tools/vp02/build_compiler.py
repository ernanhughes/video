"""VP-02 generic compiler animatic using the actual retained dialogue WAVs."""

from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

from video_harness.compiler import (CompileOptions, FilmCompiler,
                                    TemplatePanels, load_narrative)
from video_runtime.media_probe import probe_media
from video_runtime.project_io import load_project
from video_runtime.rendering import render_project

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"
COMPILED = PROD / "compiled"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class MappedSpeech:
    name = "retained-vp02-dialogue"

    def __init__(self, lines: list[dict]):
        self.by_text = {line["text"]: line for line in lines}

    def synthesize(self, text: str, *, voice: str, rate: int,
                   dest: Path) -> float:
        line = self.by_text.get(text)
        if line is None:
            raise RuntimeError(f"no retained WAV for text: {text[:40]}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PROD / line["wav"], dest)
        return float(line["duration_s"])


def main() -> int:
    COMPILED.mkdir(parents=True, exist_ok=True)
    dialogue = json.loads((PROD / "audio" / "dialogue.json").read_text(
        encoding="utf-8"))["lines"]
    export = load_narrative(PROD / "narrative.json")
    options = CompileOptions(
        width=1280, height=720, fps=24, max_shot_s=12,
        timing_policy="natural", max_caption_chars=260,
        dialogue_turns_per_shot=1, staging=True)
    compiler = FilmCompiler(speech=MappedSpeech(dialogue),
                            panels=TemplatePanels(), options=options)
    result = compiler.compile(export, COMPILED)
    project_path = COMPILED / "project.json"
    film = COMPILED / "film-panel.mp4"
    project = load_project(project_path)
    render_project(project, film, renderer="ffmpeg", source_root=COMPILED)
    info = probe_media(film)
    record = {
        "schema_version": "vp-02-compiler/0.1",
        "narrative": "narrative.json",
        "project": "compiled/project.json",
        "film": "compiled/film-panel.mp4",
        "film_sha256": sha(film),
        "film_bytes": film.stat().st_size,
        "shots": len(result.production.shots),
        "duration_s": result.production.total_duration_s,
        "media_probe": info.model_dump(mode="json"),
        "speech_provider": MappedSpeech.name,
        "batch_manifest": "compiled/film-panel.batches.json",
        "batch_manifest_sha256": sha(
            COMPILED / "film-panel.batches.json"),
        "note": "compiler panel animatic, not the selected vector production",
    }
    (COMPILED / "compiler.json").write_text(json.dumps(record, indent=2) +
                                            "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in
                      ("shots", "duration_s", "film_sha256", "film_bytes")},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
