"""ANIME-02 tests: sidecar contracts, asset resolution, failure handling.

No Blender execution here (slow); rendering is exercised by run_shot.py and
recorded in run reports. One negative test invokes Blender with a bad
manifest to prove failure propagation (fast: fails before any render).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime.cinematic import (  # noqa: E402
    CinematicError,
    ShotManifest,
    load_manifest,
    resolve_scope,
)

REPO = Path(__file__).resolve().parents[1]
MANIFESTS = REPO / "tools" / "anime02" / "manifests"
BLENDER = REPO / ".tools" / "blender-4.5.16-windows-x64" / "blender.exe"
PUPPET = REPO / "tools" / "anime02" / "puppet.py"


def _base_dict() -> dict:
    return json.loads((MANIFESTS / "shot_baseline.json").read_text())


def test_all_manifests_validate():
    for name in ("shot_baseline.json", "shot_camera2.json",
                 "shot_winter.json", "shot_street.json"):
        m = load_manifest(MANIFESTS / name)
        assert m.id.startswith("shot-")
        assert m.output.frames == 48
        assert m.character is not None and m.motion is not None


def test_character_motion_reference_consistency():
    m = load_manifest(MANIFESTS / "shot_baseline.json")
    assert m.appearance is not None and m.character is not None
    assert m.appearance.character_ref == m.character.ref
    assert set(m.motion.target_skeleton) <= set(m.character.skeleton)


def test_unknown_costume_rejected():
    d = _base_dict()
    d["appearance"]["costume"] = "ballgown"
    with pytest.raises(Exception, match="costume"):
        ShotManifest.model_validate(d)


def test_appearance_character_mismatch_rejected():
    d = _base_dict()
    d["appearance"]["character_ref"] = "someone-else@v9"
    with pytest.raises(Exception, match="does not match"):
        ShotManifest.model_validate(d)


def test_unknown_target_bone_rejected():
    d = _base_dict()
    d["motion"]["target_skeleton"] = ["root", "hips", "tentacle"]
    with pytest.raises(Exception, match="missing on character"):
        ShotManifest.model_validate(d)


def test_missing_manifest_file():
    with pytest.raises(CinematicError, match="invalid shot manifest"):
        load_manifest(MANIFESTS / "does-not-exist.json")


def test_scope_enforcement():
    m = load_manifest(MANIFESTS / "shot_baseline.json")
    assert resolve_scope(m, "shot-baseline") is m
    with pytest.raises(CinematicError, match="outside the permitted scope"):
        resolve_scope(m, "shot-camera2")


def test_blender_failure_propagates():
    """A bad manifest must fail fast with a nonzero exit (no silent success)."""
    bad = REPO / ".tools" / "anime02" / "bad_manifest.json"
    bad.write_text("{not json", encoding="utf-8")
    completed = subprocess.run(
        # --python-exit-code must precede --python (Blender evaluates in order).
        [str(BLENDER), "--background", "--python-exit-code", "1",
         "--python", str(PUPPET), "--",
         "--manifest", str(bad),
         "--frames-out", str(REPO / ".tools" / "anime02" / "bad_frames")],
        capture_output=True, text=True, timeout=120,
    )
    assert completed.returncode != 0


def test_rendered_shots_exist_and_match_manifest():
    """E01/E02/E03/E06 artifacts recorded by run_shot.py (skipped if not run)."""
    for work, shot in (("baseline", "shot-baseline"), ("camera2", "shot-camera2"),
                       ("winter", "shot-winter"), ("street", "shot-street")):
        report_path = REPO / ".tools" / "anime02" / work / "run_report.json"
        if not report_path.exists():
            pytest.skip(f"{work} not rendered yet")
        report = json.loads(report_path.read_text())
        assert report["blender_returncode"] == 0
        assert report["frames_rendered"] == 48
        manifest = load_manifest(MANIFESTS / f"shot_{work}.json")
        assert report["shot_id"] == manifest.id
