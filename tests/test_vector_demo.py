"""VS-01 production demo artifact checks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from video_harness.vector import (VectorComponentMap, validate_component_map,
                                  validate_svg_file)
from video_runtime.project_io import load_project
from video_runtime.validation import validate_project

REPO = Path(__file__).resolve().parents[1]
DEMO = REPO / "examples" / "harness" / "vector-synthesis"


def _sha(path: Path) -> str:
    if path.suffix.lower() in (".svg", ".json", ".txt"):
        from video_harness.vector import sha256_text
        return sha256_text(path.read_text(encoding="utf-8"))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_demo_svg_assets_and_component_maps() -> None:
    for name in ("character-avery", "environment-lab", "prop-signal-lamp"):
        svg = DEMO / "assets" / f"{name}.svg"
        assert svg.is_file(), svg
        validation = validate_svg_file(svg)
        assert validation.ok, (name, validation.errors)
    for name, asset in (("character-avery", "CHAR-AVERY"),
                        ("prop-signal-lamp", "PROP-SIGNAL-LAMP")):
        svg = DEMO / "assets" / f"{name}.svg"
        mapping = VectorComponentMap.model_validate_json(
            (DEMO / "assets" / f"{name}.components.json").read_text(encoding="utf-8"))
        assert mapping.asset_id == asset
        result = validate_component_map(svg.read_text(encoding="utf-8"), mapping)
        assert result.ok, (name, result.errors)


def test_demo_project_validates() -> None:
    project_path = DEMO / "project.json"
    project = load_project(project_path)
    report = validate_project(project, project_path=project_path.resolve(),
                              probe_assets=True)
    assert report.ok, [issue.model_dump() for issue in report.issues]


def test_demo_manifest_digests_and_film() -> None:
    manifest = json.loads((DEMO / "manifest.json").read_text(encoding="utf-8"))
    for asset in manifest["assets"]:
        path = DEMO / asset["path"]
        assert _sha(path) == asset["sha256"]
    assert _sha(DEMO / "project.json") == manifest["project"]["sha256"]
    film = DEMO / "film.mp4"
    assert film.is_file()
    assert _sha(film) == manifest["film"]["sha256"]
    probe = manifest["film"]["probe"]
    assert probe["format"]["duration"] == "6.000000"
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    assert (video["width"], video["height"]) == (1280, 720)


def test_demo_revisions_are_retained() -> None:
    manifest = json.loads((DEMO / "manifest.json").read_text(encoding="utf-8"))
    assert {r["revision"] for r in manifest["revisions"]} == {
        "costume-recolour", "emblem-hidden"}
    for revision in manifest["revisions"]:
        path = DEMO / revision["path"]
        assert path.is_file()
        assert _sha(path) == revision["revised_sha256"]
        assert revision["diff"]
