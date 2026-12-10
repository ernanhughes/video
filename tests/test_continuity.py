"""VH-08R: divided continuity inspections with fail-closed verdicts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.continuity import continuity_app, inspect_continuity, NOT_EVALUATED, PASS, FAIL
from video_harness.characters import (AppearanceVersion, CharacterRecord,
                                      CharacterStore, NarrativeIdentity,
                                      ReferenceAsset)
from video_runtime.models import Canvas, Layer, LayerKind, Scene, VideoProject

runner = CliRunner()


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_project(tmp_path: Path, layers: list[tuple[str, str, str]]) -> Path:
    """layers: list of (scene_id, layer_id, source_rel_path)."""
    project_path = tmp_path / "video.json"
    scenes = []
    for scene_id, layer_id, source in layers:
        scenes.append(Scene(
            id=scene_id, duration=1.0,
            layers=[Layer(id=layer_id, kind=LayerKind.IMAGE, start=0.0,
                          duration=1.0, source=source)]))
    project = VideoProject(title="continuity-test", scenes=scenes,
                           canvas=Canvas(width=1280, height=720))
    from video_runtime.project_io import save_project
    save_project(project, project_path)
    return project_path


def _make_character(store_root: Path, char_id: str,
                    refs: list[tuple[str, str, str]]) -> None:
    """refs: list of (version, role, source_abs_path)."""
    versions = {}
    for version, role, source in refs:
        versions.setdefault(version, []).append(
            ReferenceAsset(role=role, path=source, digest=_digest(Path(source))))
    store_root.mkdir(parents=True, exist_ok=True)
    record = CharacterRecord(
        id=char_id, version="1.0",
        narrative=NarrativeIdentity(source="test", description="a person"),
        appearances=[
            AppearanceVersion(version=v, references=rs)
            for v, rs in versions.items()])
    CharacterStore(store_root).save(record)


def test_no_character_evidence_is_not_evaluated(tmp_path: Path) -> None:
    project_path = _make_project(tmp_path, [("s1", "l1", "assets/x.png")])
    report = inspect_continuity(project_path, character="CHAR-001",
                                store=tmp_path / "chars")
    assert report["verdict"] == NOT_EVALUATED
    assert report["assessments"]["asset_integrity"]["verdict"] == NOT_EVALUATED
    assert report["assessments"]["visual_identity"]["verdict"] == NOT_EVALUATED


def test_asset_integrity_pass_reference_level(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    img = assets / "hero.png"
    img.write_bytes(b"\x89PNG fixture")
    project_path = _make_project(tmp_path, [("s1", "l1", f"assets/{img.name}")])
    _make_character(tmp_path / "chars", "CHAR-001",
                    [("v1", "primary-portrait", str(img))])
    report = inspect_continuity(project_path, character="CHAR-001",
                                store=tmp_path / "chars")
    assert report["verdict"] == PASS
    assert report["assessments"]["asset_integrity"]["verdict"] == PASS
    assert report["assessments"]["reference_continuity"]["verdict"] == PASS
    # Deferred aspects are NOT_EVALUATED, never inferred as correct.
    assert report["assessments"]["visual_identity"]["verdict"] == NOT_EVALUATED
    assert report["assessments"]["temporal_continuity"]["verdict"] == NOT_EVALUATED


def test_missing_image_layer_fails(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    hero = assets / "hero.png"
    hero.write_bytes(b"\x89PNG fixture")
    # Project references a path that does not exist on disk.
    project_path = _make_project(tmp_path, [("s1", "l1", "assets/missing.png")])
    _make_character(tmp_path / "chars", "CHAR-001",
                    [("v1", "primary-portrait", str(hero))])
    report = inspect_continuity(project_path, character="CHAR-001",
                                store=tmp_path / "chars")
    assert report["verdict"] == FAIL
    assert report["assessments"]["asset_integrity"]["verdict"] == FAIL
    findings = report["assessments"]["asset_integrity"]["findings"]
    assert any(f["reference"] == "MISSING" for f in findings)


def test_unregistered_asset_fails(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    hero = assets / "hero.png"
    hero.write_bytes(b"\x89PNG fixture")
    other = assets / "other.png"
    other.write_bytes(b"\x89PNG different")
    # Project references hero.png, but the character record only knows
    # other.png (a different digest) -> unregistered asset.
    project_path = _make_project(tmp_path, [("s1", "l1", f"assets/{hero.name}")])
    _make_character(tmp_path / "chars", "CHAR-001",
                    [("v1", "primary-portrait", str(other))])
    report = inspect_continuity(project_path, character="CHAR-001",
                                store=tmp_path / "chars")
    assert report["verdict"] == FAIL
    assert report["assessments"]["asset_integrity"]["verdict"] == FAIL
    assert any(f["reference"] == "unregistered-asset"
               for f in report["assessments"]["asset_integrity"]["findings"])


def test_multiple_appearance_versions_fail_reference(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    assets.mkdir()
    img = assets / "hero.png"
    img.write_bytes(b"\x89PNG fixture")
    project_path = _make_project(tmp_path, [("s1", "l1", f"assets/{img.name}")])
    _make_character(tmp_path / "chars", "CHAR-001",
                    [("v1", "primary-portrait", str(img)),
                     ("v2", "primary-portrait", str(img))])
    report = inspect_continuity(project_path, character="CHAR-001",
                                store=tmp_path / "chars")
    assert report["verdict"] == FAIL
    assert report["assessments"]["reference_continuity"]["verdict"] == FAIL


def test_inspect_cli_not_evaluated_exit_zero(tmp_path: Path) -> None:
    project_path = _make_project(tmp_path, [("s1", "l1", "assets/x.png")])
    result = runner.invoke(
        continuity_app,
        ["--project", str(project_path), "--character", "CHAR-001",
         "--store", str(tmp_path / "chars")],
        standalone_mode=False)
    # Single-command app: options invoke the command directly.
    assert result.output is not None
    assert "NOT_EVALUATED" in result.output


def test_inspect_cli_json_shape(tmp_path: Path) -> None:
    project_path = _make_project(tmp_path, [("s1", "l1", "assets/x.png")])
    result = runner.invoke(
        continuity_app,
        ["--project", str(project_path), "--character", "CHAR-001",
         "--store", str(tmp_path / "chars"), "--json"],
        standalone_mode=False)
    payload = json.loads(result.output)
    assert "assessments" in payload
    assert set(payload["assessments"]) >= {
        "asset_integrity", "reference_continuity", "visual_identity",
        "costume_continuity", "world_continuity", "temporal_continuity"}
    assert payload["verdict"] == NOT_EVALUATED
