"""VH-09: reusable narrative-to-film compiler tests.

No production-specific assumptions: two structurally different narratives
compile through the same code path. Speech is a deterministic fixture; the
SAPI path is covered by a separate Windows-only measured test.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.compile import compile_app
from video_cli.main import app as video_app
from video_harness.compiler import (CompileError, CompileOptions,
                                    FixtureSpeech, FilmCompiler,
                                    NarrativeExport, SapiSpeech, TemplatePanels,
                                    load_narrative, plan_shots)

runner = CliRunner()


def _narrative(**overrides) -> dict:
    payload = {
        "schema_version": "0.1",
        "production_id": "unseen-demo-v1",
        "title": "The Quiet Machine",
        "characters": [
            {"id": "CHAR-A", "name": "Iris", "voice": "Microsoft Zira Desktop",
             "rate": 0},
            {"id": "CHAR-B", "name": "Noor", "voice": "Microsoft David Desktop",
             "rate": 0},
        ],
        "scenes": [
            {
                "id": "sc1", "location": "A narrow archive room",
                "time_of_day": "night", "mood": "restrained hope",
                "beats": [
                    {"id": "b1", "kind": "action", "hold_s": 2.2,
                     "summary": "Iris enters and sets down a lamp",
                     "emotional_intent": "cautious relief"},
                    {"id": "b2", "kind": "action", "hold_s": 1.8,
                     "summary": "Noor slides a drawer open"},
                    {"id": "b3", "kind": "dialogue",
                     "dialogue": {"speaker": "CHAR-A",
                                  "text": "You kept the archive warm."}},
                    {"id": "b4", "kind": "dialogue",
                     "dialogue": {"speaker": "CHAR-B",
                                  "text": "Someone had to remember it."}},
                    {"id": "b5", "kind": "action", "hold_s": 2.5,
                     "summary": "They exchange the lamp; neither speaks"},
                ],
            }
        ],
    }
    payload.update(overrides)
    return payload


def _narrative_alt() -> dict:
    return {
        "schema_version": "0.1",
        "production_id": "unseen-alt-v1",
        "title": "Signal Fade",
        "characters": [
            {"id": "P1", "name": "Ada", "voice": "v-a", "rate": 0},
            {"id": "P2", "name": "Bo", "voice": "v-b", "rate": 0},
            {"id": "P3", "name": "Cy", "voice": "v-c", "rate": 0},
        ],
        "scenes": [
            {"id": "roof", "location": "Rooftop", "beats": [
                {"id": "x1", "kind": "action", "hold_s": 1.5,
                 "summary": "Wind crosses the antenna"},
                {"id": "x2", "kind": "dialogue",
                 "dialogue": {"speaker": "P1", "text": "Do you hear that?"}},
            ]},
            {"id": "stair", "location": "Stairwell", "beats": [
                {"id": "y1", "kind": "dialogue",
                 "dialogue": {"speaker": "P3", "text": "It is only the city."}},
                {"id": "y2", "kind": "action", "hold_s": 2.0,
                 "summary": "The signal dies"},
            ]},
        ],
    }


def _compile(payload: dict, out: Path, **options):
    export = NarrativeExport.model_validate(payload)
    compiler = FilmCompiler(speech=FixtureSpeech(), panels=TemplatePanels(),
                            options=CompileOptions(**options))
    return compiler.compile(export, out)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_compile_produces_valid_timed_project(tmp_path: Path) -> None:
    result = _compile(_narrative(), tmp_path / "out")
    production = result.production
    # b1+b2 grouped action, b3 dialogue, b4 dialogue, b5 action.
    assert [shot.kind for shot in production.shots] == [
        "action", "dialogue", "dialogue", "action"]
    assert production.total_duration_s == pytest.approx(
        sum(shot.duration_s for shot in production.shots), abs=1e-6)
    # Dialogue shots derive duration from measured speech.
    for shot in production.shots:
        if shot.kind == "dialogue":
            assert shot.speech_duration_s is not None
            assert shot.duration_s == pytest.approx(
                round(0.35 + shot.speech_duration_s + 0.45, 3), abs=1e-3)
            scene = next(s for s in result.project.scenes if s.id == shot.id)
            caption = next(l for l in scene.layers if l.kind.value == "text")
            assert caption.duration == shot.speech_duration_s
            audio = next(l for l in scene.layers if l.kind.value == "audio")
            assert audio.start == 0.35
    # Timeline is contiguous.
    cursor = 0.0
    for shot in production.shots:
        assert shot.start_s == pytest.approx(cursor, abs=1e-6)
        cursor = round(cursor + shot.duration_s, 3)
    assert cursor == pytest.approx(production.total_duration_s)
    # Manifest digests match on-disk assets and project.
    manifest = json.loads(Path(production.manifest_path).read_text())
    assert manifest["narrative_fingerprint"]
    assert manifest["project_sha256"] == _sha(Path(production.project_path))
    assets_dir = Path(production.project_path).parent / "assets"
    for name, digest in manifest["assets"].items():
        assert _sha(assets_dir / name) == digest


def test_compile_is_byte_deterministic(tmp_path: Path) -> None:
    first = _compile(_narrative(), tmp_path / "a")
    second = _compile(_narrative(), tmp_path / "b")
    assert _sha(Path(first.production.project_path)) == _sha(
        Path(second.production.project_path))
    assert _sha(Path(first.production.manifest_path)) == _sha(
        Path(second.production.manifest_path))
    names_a = sorted(p.name for p in (Path(first.production.project_path).parent
                                      / "assets").iterdir())
    names_b = sorted(p.name for p in (Path(second.production.project_path).parent
                                      / "assets").iterdir())
    assert names_a == names_b
    for name in names_a:
        assert _sha(Path(first.production.project_path).parent / "assets" / name) == \
            _sha(Path(second.production.project_path).parent / "assets" / name)


def test_dialogue_overflow_refuses_to_truncate(tmp_path: Path) -> None:
    payload = _narrative()
    payload["scenes"][0]["beats"][2]["dialogue"]["text"] = (
        "one two three four five six seven eight nine ten eleven twelve")
    with pytest.raises(CompileError, match="refusing to truncate or overrun"):
        _compile(payload, tmp_path / "out", max_shot_s=4.5)
    assert not (tmp_path / "out" / "project.json").exists()


def test_overlong_caption_refuses_to_truncate(tmp_path: Path) -> None:
    payload = _narrative()
    payload["scenes"][0]["beats"][2]["dialogue"]["text"] = "word " * 40
    with pytest.raises(CompileError, match="refusing to truncate dialogue"):
        _compile(payload, tmp_path / "out", max_caption_chars=60)


def test_unknown_speaker_rejected(tmp_path: Path) -> None:
    payload = _narrative()
    payload["scenes"][0]["beats"][2]["dialogue"]["speaker"] = "GHOST"
    with pytest.raises(CompileError, match="unknown speaker"):
        _compile(payload, tmp_path / "out")


def test_dialogue_beat_without_line_rejected(tmp_path: Path) -> None:
    payload = _narrative()
    del payload["scenes"][0]["beats"][2]["dialogue"]
    with pytest.raises(CompileError, match="has no dialogue"):
        _compile(payload, tmp_path / "out")


def test_unseen_second_narrative_uses_same_code(tmp_path: Path) -> None:
    result = _compile(_narrative_alt(), tmp_path / "alt")
    ids = [shot.id for shot in result.production.shots]
    assert ids == ["roof-01", "roof-02", "stair-03", "stair-04"]
    assert result.production.total_duration_s > 0
    # No Awakening-specific ids exist anywhere.
    assert all("s1" not in shot_id for shot_id in ids)


def test_plan_shots_groups_actions_generically() -> None:
    export = NarrativeExport.model_validate(_narrative())
    planned = plan_shots(export, CompileOptions())
    assert len(planned) == 4
    assert [b.kind for b in planned[0][1]] == ["action", "action"]


def test_cli_compile_json_and_render(tmp_path: Path) -> None:
    narrative_path = tmp_path / "narrative.json"
    narrative_path.write_text(json.dumps(_narrative()), encoding="utf-8")
    out = tmp_path / "film"
    render = tmp_path / "film.mp4"
    result = runner.invoke(video_app, [
        "compile", "film", "--narrative", str(narrative_path), "--out", str(out),
        "--speech", "fixture", "--render", str(render), "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["total_duration_s"] > 0
    assert render.is_file() and render.stat().st_size > 0
    # Rendered media is audiovisual and matches the compiled timeline.
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_entries", "stream=codec_type", "-of", "json", str(render)],
        capture_output=True, text=True)
    info = json.loads(probe.stdout)
    kinds = {stream["codec_type"] for stream in info["streams"]}
    assert kinds == {"video", "audio"}
    assert abs(float(info["format"]["duration"])
               - payload["total_duration_s"]) < 0.1


def test_cli_rejects_bad_narrative(tmp_path: Path) -> None:
    narrative_path = tmp_path / "bad.json"
    narrative_path.write_text("{ not json", encoding="utf-8")
    result = runner.invoke(video_app, [
        "compile", "film", "--narrative", str(narrative_path),
        "--out", str(tmp_path / "out"), "--speech", "fixture"])
    assert result.exit_code == 1
    assert "cannot read narrative" in result.output


def test_load_narrative_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "narrative.json"
    path.write_text(json.dumps(_narrative()), encoding="utf-8")
    export = load_narrative(path)
    assert export.production_id == "unseen-demo-v1"
    assert export.fingerprint() == export.fingerprint()


@pytest.mark.skipif(sys.platform != "win32", reason="SAPI is Windows-only")
def test_sapi_speech_is_measured(tmp_path: Path) -> None:
    provider = SapiSpeech(tmp_path / "work")
    dest = tmp_path / "voice.wav"
    duration = provider.synthesize(
        "We are awake.", voice="Microsoft Zira Desktop", rate=2, dest=dest)
    assert dest.is_file() and dest.stat().st_size > 0
    assert duration > 0.2
