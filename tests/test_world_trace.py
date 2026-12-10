"""VH-07 WP-G + WP-A tests: world-state trace, teleport semantics, cut model."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import CinematicError, WorldState  # noqa: E402


def _state(objects: dict):
    return WorldState(objects={
        name: {"position": list(pos) if pos is not None else None,
               "holder": None, "surface": "floor", "env_ref": "lab"}
        for name, pos in objects.items()})


def test_teleport_detected_and_clean_pass() -> None:
    calm = _state({"terminal": [1.0, 0.0, 0.0]})
    calm.check_teleport(_state({"terminal": [1.02, 0.0, 0.0]}), max_jump=0.05)
    with pytest.raises(CinematicError, match="jumped"):
        calm.check_teleport(_state({"terminal": [5.0, 0.0, 0.0]}), max_jump=0.05)


def test_holder_change_is_not_position_teleport() -> None:
    before = _state({"cup": [0.0, 0.0, 0.7]})
    after = WorldState(objects={"cup": {"position": None, "holder": "aria",
                                        "surface": None, "env_ref": "lab"}})
    before.check_teleport(after)  # pickup: no position comparison, no error


def test_world_trace_runs_and_reports_cuts(tmp_path: Path) -> None:
    completed = subprocess.run(
        [sys.executable, str(REPO / "tools" / "vh07" / "world_trace.py"),
         "--out", str(tmp_path / "trace.json")],
        capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    report = json.loads((tmp_path / "trace.json").read_text(encoding="utf-8"))
    assert len(report["boundaries"]) == 6
    assert all(b["type"] == "cut" and b["verdict"] == "PASS" for b in report["boundaries"])
    assert report["s3_walk"]["verdict"] == "PASS"


def test_storyboard_project_validates(tmp_path: Path) -> None:
    pytest.importorskip("typer")
    from typer.testing import CliRunner

    from video_cli.main import app

    result = CliRunner().invoke(app, ["validate",
                                      "productions/awakening-v1/level0/project.json"])
    assert result.exit_code == 0, result.output
