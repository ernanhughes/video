"""ANIME-08 tests: film manifests, project, continuity, revisions, outputs."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime.cinematic import load_manifest  # noqa: E402
from video_runtime.library import load_catalogue  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
M = REPO / "tools/anime08/manifests"
FILM = REPO / ".tools/anime08/film/The_Forgotten_Book.mp4"


def test_film_spec_and_shots():
    spec = json.loads((M / "film_spec.json").read_text())
    assert len(spec["shots"]) == 7
    assert sum(s["duration_s"] for s in spec["shots"]) == 26.0
    for s in spec["shots"]:
        m = load_manifest(M / f"{s['id']}.json")
        assert m.output.width == 1280 and m.output.height == 720
        assert m.output.frames == s["frames"]


def test_film_project_validates():
    from video_runtime.project_io import load_project
    p = REPO / "tools/anime08/film_project.json"
    project = load_project(p)
    assert project.canvas.width == 1280
    assert project.canvas.height == 720
    assert project.canvas.fps == 24.0
    assert len(project.scenes) == 9
    assert 30 <= project.duration <= 60
    report = validate_project(project, project_path=p.resolve(),
                              probe_assets=True)
    if report.issues and all(i.code == "missing_asset" for i in report.issues):
        pytest.skip("media copies not assembled")
    assert report.ok, [i.code for i in report.issues]


def test_continuity_clean():
    p = REPO / ".tools/anime08/continuity.json"
    if not p.exists():
        pytest.skip("continuity not run")
    data = json.loads(p.read_text())
    assert data["issues"] == []


def test_book_state_across_acts():
    rest = "shot_f05_pickup"
    placed = ("shot_f06_placed", "shot_f07_settle", "shot_f08_close")
    for name in placed:
        m = load_manifest(M / f"{name}.json")
        pos = [i for i in m.world.environment.instances
               if i.instance_id == "book-1"][0].position
        assert pos == [0.55, -0.35, 0.691], name
    m = load_manifest(M / "shot_f03_book.json")
    pos = [i for i in m.world.environment.instances
           if i.instance_id == "book-1"][0].position
    assert pos == [0.24, -0.41, 0.691]
    assert (M / f"{rest}.json").exists()


def test_revision_records_preserve_originals():
    rev = M / "revisions"
    assert (rev / "shot_f08_close.v1.json").exists()
    assert (rev / "shot_f06_placed.v1.json").exists()
    r8 = json.loads((rev / "revision_record.json").read_text())
    r6 = json.loads((rev / "revision_record_f06.json").read_text())
    assert r8["attempt"] == 1 and r6["attempt"] == 2
    assert "continuity" in r8["issue"]
    assert "cropped" in r6["issue"]


def test_revised_shots_differ_from_originals():
    # f08 must not render identically to f02 after the state fix.
    def sha(tag):
        mp4 = next((REPO / f".tools/anime08/{tag}").glob("*.mp4"))
        import hashlib
        return hashlib.sha256(mp4.read_bytes()).hexdigest()
    if not (REPO / ".tools/anime08/f08").exists():
        pytest.skip("shots not rendered")
    assert sha("f08") != sha("f02")


def test_audio_and_film_outputs():
    audio = REPO / ".tools/anime08/audio/audio_manifest.json"
    if not audio.exists():
        pytest.skip("audio not generated")
    a = json.loads(audio.read_text())
    assert len(a["lines"]) == 3
    if not FILM.exists():
        pytest.skip("film not assembled")
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,r_frame_rate", "-of", "json",
         str(FILM)], capture_output=True, text=True)
    streams = json.loads(r.stdout)["streams"]
    video = [s for s in streams if s["codec_type"] == "video"][0]
    assert video["width"] == 1280 and video["height"] == 720
    assert video["r_frame_rate"] == "24/1"
    assert any(s["codec_type"] == "audio" for s in streams)


def test_library_film_recipes_present():
    cat = load_catalogue(REPO / "tools/anime07/library/catalogue.json")
    ids = {r.id for r in cat.recipes}
    for rid in ("walk-establish", "interaction-window", "book-detail",
                "room-settle"):
        assert rid in ids
