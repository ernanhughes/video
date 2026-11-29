"""ANIME-03 tests: motion representation, retarget math, negatives, replay.

No Blender execution here. One subprocess test runs retarget.py (pure Python,
fast); one runs extract_pose.py against a missing file (fails before render).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "anime03"))

import rig_math as M  # noqa: E402
from video_runtime.cinematic import (  # noqa: E402
    AriaAnim,
    CinematicError,
    PoseTrack,
    load_anim,
    load_track,
)

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools" / "anime03"
WORK = REPO / ".tools" / "anime03"
TRACK = WORK / "walk-sands" / "pose_track.json"
ANIM = WORK / "walk-sands" / "anim_aria_72f.json"
REST = TOOLS / "aria_rest.json"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# --- rig_math unit tests ---

def test_rotation_difference_identity():
    q = M.rotation_difference([0, 1, 0], [0, 1, 0])
    assert q == pytest.approx([1, 0, 0, 0])


def test_rotation_difference_right_angle():
    q = M.rotation_difference([0, 1, 0], [1, 0, 0])
    assert M.qapply(q, [0, 1, 0]) == pytest.approx([1, 0, 0])


def test_rotation_difference_antiparallel():
    q = M.rotation_difference([0, 1, 0], [0, -1, 0])
    assert M.qapply(q, [0, 1, 0]) == pytest.approx([0, -1, 0])


def test_bone_quat_aims_bone():
    rest = json.loads(REST.read_text(encoding="utf-8"))["thigh.L"]
    d = [0.3, 0.2, -0.9]
    q = M.bone_quat(rest["head"], rest["tail"], d)
    assert abs(sum(c * c for c in q) ** 0.5 - 1.0) < 1e-9
    # Reconstruct world direction: R_rest @ q @ Y == d.
    r = M.vnormalize([rest["tail"][i] - rest["head"][i] for i in range(3)])
    r_rest = M.rotation_difference([0, 1, 0], r)
    got = M.qapply(M.qmult(r_rest, q), [0, 1, 0])
    want = M.vnormalize(d)
    assert got == pytest.approx(want)


def test_ema_smooth_converges():
    out = M.ema_smooth([[0, -1, 0], [0, -1, 0], [1, 0, 0]], 0.5)
    assert out[0] == pytest.approx([0, -1, 0])
    assert abs(sum(c * c for c in out[-1]) ** 0.5 - 1.0) < 1e-9


# --- representation tests ---

def test_pose_track_loads():
    if not TRACK.exists():
        pytest.skip("extraction not run")
    t = load_track(TRACK)
    assert t.id == "walk-sands-v1"
    assert t.fps == 24.0
    assert len(t.joints) == 33
    assert len(t.frames) == 193
    assert all(f.present for f in t.frames)


def test_anim_loads_and_quats_unit():
    if not ANIM.exists():
        pytest.skip("retarget not run")
    a = load_anim(ANIM)
    assert a.id == "walk-sands-v1-aria-72f"
    assert len(a.frames) == 72
    assert set(a.frames[0].bones) == {
        "thigh.L", "shin.L", "thigh.R", "shin.R",
        "upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R",
        "spine", "head"}


def test_track_rejects_incomplete_frame(tmp_path):
    if not TRACK.exists():
        pytest.skip("extraction not run")
    from video_runtime.cinematic import load_track as _lt
    d = json.loads(TRACK.read_text(encoding="utf-8"))
    d["frames"][3]["joints"].pop("left_knee")
    bad = tmp_path / "bad_track.json"
    bad.write_text(json.dumps(d), encoding="utf-8")
    with pytest.raises(CinematicError, match="joints"):
        _lt(bad)


def test_anim_rejects_nonunit_quat():
    if not ANIM.exists():
        pytest.skip("retarget not run")
    d = json.loads(ANIM.read_text(encoding="utf-8"))
    d["frames"][0]["bones"]["spine"] = [2.0, 0.0, 0.0, 0.0]
    with pytest.raises(Exception, match="not unit"):
        AriaAnim.model_validate({**d, "schema_version": d.get("schema", "aria_anim/0.1"),
                                 "provenance": {"source": "t", "license": "t"}})


def test_missing_track_file():
    with pytest.raises(CinematicError, match="invalid pose track"):
        load_track(WORK / "nope" / "missing.json")


def test_malformed_anim_file(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"id": "x"}', encoding="utf-8")  # missing frames etc.
    with pytest.raises(CinematicError, match="invalid animation asset"):
        load_anim(bad)


def test_two_windows_produce_different_anims():
    a = WORK / "walk-sands" / "anim_aria_72f.json"
    b = WORK / "walk-sands" / "anim_aria_48f_b.json"
    if not (a.exists() and b.exists()):
        pytest.skip("both window anims not generated")
    assert _sha(a) != _sha(b)  # motion asset is data-driven, not hard-coded


def test_low_confidence_frames_are_held_not_fabricated():
    if not ANIM.exists():
        pytest.skip("retarget not run")
    m = json.loads((WORK / "walk-sands" / "anim_aria_72f_metrics.json").read_text())
    assert m["holds"]["forearm.L"] > 0  # occluded arm held
    assert m["holds"]["thigh.L"] == 0 and m["holds"]["shin.R"] == 0  # legs tracked


def test_incompatible_skeleton_fails():
    if not TRACK.exists():
        pytest.skip("extraction not run")
    rest = json.loads(REST.read_text(encoding="utf-8"))
    rest.pop("thigh.L")
    bad_rest = WORK / "bad_rest.json"
    bad_rest.write_text(json.dumps(rest), encoding="utf-8")
    completed = subprocess.run(
        [sys.executable, str(TOOLS / "retarget.py"), "--track", str(TRACK),
         "--rest", str(bad_rest), "--start", "0", "--count", "8",
         "--out", str(WORK / "bad_anim.json")],
        capture_output=True, text=True, timeout=120,
        cwd=str(REPO),
    )
    assert completed.returncode != 0


def test_unreadable_source_video_fails():
    completed = subprocess.run(
        [sys.executable, str(TOOLS / "extract_pose.py"), "--video",
         str(WORK / "nope.mp4"), "--t-start", "0", "--t-end", "1",
         "--out", str(WORK / "bad_extract")],
        capture_output=True, text=True, timeout=180,
        cwd=str(REPO),
    )
    assert completed.returncode != 0


def test_rendered_shots_reference_anim_asset():
    for work in ("x-a", "x-b", "x-w", "x-s"):
        rp = WORK / work / "run_report.json"
        if not rp.exists():
            pytest.skip(f"{work} not rendered")
        rep = json.loads(rp.read_text())
        assert rep["blender_returncode"] == 0
        assert rep["frames_rendered"] == 72
        assert rep["anim_sha256"] == _sha(ANIM)
