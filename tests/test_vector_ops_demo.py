"""VS-03 operation-built production artifact checks."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from video_harness.vector import validate_svg_file
from video_runtime.project_io import load_project
from video_runtime.validation import validate_project

REPO = Path(__file__).resolve().parents[1]
DEMO = REPO / "examples" / "harness" / "vector-operations"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_operation_assets_validate() -> None:
    for name in ("character-avery-ops", "door", "terminal", "lamp"):
        result = validate_svg_file(DEMO / "assets" / f"{name}.svg")
        assert result.ok, (name, result.errors)


def test_operation_project_and_film() -> None:
    project_path = DEMO / "project.json"
    project = load_project(project_path)
    report = validate_project(project, project_path=project_path.resolve(),
                              probe_assets=True)
    assert report.ok, [issue.model_dump() for issue in report.issues]
    manifest = json.loads((DEMO / "manifest.json").read_text(encoding="utf-8"))
    for asset in manifest["assets"].values():
        assert _sha(DEMO / asset["svg"]) == asset["sha256"]
    film = DEMO / "film.mp4"
    assert _sha(film) == manifest["film"]["sha256"]
    probe = manifest["film"]["probe"]
    assert probe["format"]["duration"] == "6.000000"
    assert manifest["model_execution"].startswith("NOT_EVALUATED")
    assert set(manifest["revisions"]) == {
        "arm", "door-open", "terminal-received", "lamp-off"}
