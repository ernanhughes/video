"""VH-06 tests: components CLI, continuity inspect, evaluate --region parsing.

All fixtures; no models, no GPU. Real executions are retained receipts.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.components import components_app
from video_cli.continuity import continuity_app
from video_cli.evaluate import evaluate_app

runner = CliRunner()


def _asset(tmp_path: Path, name: str = "asset.png") -> Path:
    from PIL import Image

    path = tmp_path / name
    Image.new("RGB", (32, 32), (10, 20, 30)).save(path)
    return path


def test_components_register_inspect_list(tmp_path: Path) -> None:
    asset = _asset(tmp_path)
    result = runner.invoke(components_app, [
        "register", "--id", "comp-test-v1", "--category", "label",
        "--character", "CHAR-001", "--asset", str(asset),
        "--anchor", "center,0.5,0.5,middle",
        "--store", str(tmp_path / "components")])
    assert result.exit_code == 0, result.output
    assert "registered comp-test-v1" in result.output
    result = runner.invoke(components_app, [
        "inspect", "comp-test-v1", "--store", str(tmp_path / "components")])
    assert result.exit_code == 0, result.output
    assert "CHAR-001" in result.output
    result = runner.invoke(components_app, [
        "register", "--id", "comp-test-v1", "--category", "label",
        "--asset", str(asset), "--store", str(tmp_path / "components")])
    assert result.exit_code == 1  # no duplicates
    result = runner.invoke(components_app, ["list", "--store", str(tmp_path / "components")])
    assert "comp-test-v1" in result.output
    result = runner.invoke(components_app, ["inspect", "ghost", "--store", str(tmp_path)])
    assert result.exit_code == 1


def test_components_register_missing_asset(tmp_path: Path) -> None:
    result = runner.invoke(components_app, [
        "register", "--id", "x", "--category", "label",
        "--asset", str(tmp_path / "ghost.png"),
        "--store", str(tmp_path)])
    assert result.exit_code == 1
    assert "not found" in result.output


def test_continuity_missing_project(tmp_path: Path) -> None:
    result = runner.invoke(continuity_app, [
        "--project", str(tmp_path / "ghost.json"),
        "--character", "CHAR-001", "--store", str(tmp_path)])
    assert result.exit_code == 1


def test_continuity_flags_unregistered_assets(tmp_path: Path) -> None:
    from PIL import Image

    asset = tmp_path / "known.png"
    Image.new("RGB", (64, 64), (1, 2, 3)).save(asset)
    import hashlib
    import json

    digest = hashlib.sha256(asset.read_bytes()).hexdigest()
    project = {"schema_version": "0.3", "title": "t",
               "canvas": {"width": 640, "height": 480, "fps": 30.0},
               "scenes": [{"id": "s1", "duration": 1.0,
                            "layers": [{"id": "l1", "kind": "image", "start": 0.0,
                                        "duration": 1.0,
                                        "source": "assets/known.png",
                                        "properties": {}, "animations": []}],
                            "transition_out": {"kind": "cut", "duration": 0.0},
                            "metadata": {}}],
               "metadata": {}}
    assets = tmp_path / "assets"
    assets.mkdir()
    (tmp_path / "proj.json").write_text(json.dumps(project), encoding="utf-8")
    Image.new("RGB", (64, 64), (9, 9, 9)).save(assets / "known.png")  # different bytes
    store = tmp_path / "characters"
    store.mkdir()
    (store / "CHAR-001.json").write_text(json.dumps({
        "id": "CHAR-001", "version": "1.0",
        "narrative": {"source": "t", "description": "d"},
        "appearances": [{"version": "1.0", "constraints": {},
                         "references": [{"role": "primary-portrait",
                                         "path": str(asset),
                                         "digest": digest}]}],
        "provenance": {}, "qualification": {"status": "unqualified"}}),
        encoding="utf-8")
    result = runner.invoke(continuity_app, [
        "--project", str(tmp_path / "proj.json"),
        "--character", "CHAR-001", "--store", str(store)])
    # An unregistered asset is a real continuity problem -> FAIL, exit 2.
    assert result.exit_code == 2, result.output
    assert "unregistered" in result.output


def test_evaluate_rejects_bad_region(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from PIL import Image as _Image

    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    image = tmp_path / "img.png"
    _Image.new("RGB", (64, 64), (1, 2, 3)).save(image)
    result = runner.invoke(evaluate_app, [
        "--model", "qwen-vl-local", "--image", str(image),
        "--region", "0.9,0.9,0.1,0.1", "--authorize"])
    assert result.exit_code == 2
    assert "x0,y0,x1,y1" in result.output
