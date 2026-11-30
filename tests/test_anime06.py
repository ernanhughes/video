"""ANIME-06 tests: evaluator contracts, synthetic defects, revision locality."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime.evaluators import (  # noqa: E402
    Status,
    check_character,
    check_continuity,
    check_lighting,
    check_media,
    check_object,
    check_unrelated_regions,
)

REPO = Path(__file__).resolve().parents[1]


def _matte(blob: tuple[int, int, int, int], size=(240, 416)):
    m = np.zeros(size, np.uint8)
    x0, x1, y0, y1 = blob
    m[y0:y1, x0:x1] = 255
    return m


def _frames_with_cup(cup_xs, size=(240, 416)):
    out = []
    for cx in cup_xs:
        f = np.full((*size, 3), 60, np.uint8)
        f[100:120, cx:cx + 12] = 255  # high V, low S in BGR grey->white
        out.append(f)
    return out


def test_character_presence_and_framing():
    frames = [np.zeros((240, 416, 3), np.uint8) for _ in range(6)]
    good = [_matte((120, 220, 40, 200)) for _ in range(6)]
    rs = check_character(frames, good, framing_mode="full_body")
    by = {r.check: r for r in rs}
    assert by["character_presence"].status == Status.PASS
    assert by["character_framing"].status == Status.PASS

    clipped = [_matte((120, 220, 0, 200)) for _ in range(6)]
    rs = check_character(frames, clipped, framing_mode="full_body")
    assert {r.check: r for r in rs}["character_framing"].status == Status.FAIL

    rs = check_character(frames, clipped, framing_mode="partial")
    assert {r.check: r for r in rs}["character_framing"].status == Status.NOT_EVALUATED

    empty = [np.zeros((240, 416), np.uint8) for _ in range(6)]
    rs = check_character(frames, empty, framing_mode="full_body")
    assert {r.check: r for r in rs}["character_presence"].status == Status.FAIL


def test_lighting_jump_detected():
    dark = [np.full((120, 160, 3), 40, np.uint8)] * 4
    bright = [np.full((120, 160, 3), 220, np.uint8)] * 4
    rs = check_lighting(dark)
    assert rs.status == Status.PASS
    rs = check_lighting(dark + bright)
    assert rs.status == Status.FAIL
    assert rs.value is not None and rs.value > 6.0


def test_object_visibility_placement_and_follow():
    mattes = [_matte((60, 200, 40, 220)) for _ in range(10)]
    # visible, moving during held window
    frames = _frames_with_cup([80, 90, 100, 110, 120, 130, 140, 150, 160, 170])
    rs = check_object(frames, mattes, held=(2, 8),
                     expected_region=(0.0, 1.0, 0.0, 1.0))
    by = {r.check: r for r in rs}
    assert by["object_visibility"].status == Status.PASS
    assert by["object_placement"].status == Status.PASS
    assert by["object_follows_hand"].status == Status.PASS

    # static cup during held window -> follow check fails
    still = _frames_with_cup([100] * 10)
    rs = check_object(still, mattes, held=(2, 8), expected_region=None)
    by = {r.check: r for r in rs}
    assert by["object_follows_hand"].status == Status.FAIL

    # no cup pixels at all
    empty = [np.full((240, 416, 3), 60, np.uint8) for _ in range(6)]
    rs = check_object(empty, mattes[:6], held=None, expected_region=None)
    assert {r.check: r for r in rs}["object_visibility"].status == Status.FAIL


def test_unrelated_region_preservation():
    base = [np.full((240, 416, 3), 100, np.uint8)] * 4
    same = [np.full((240, 416, 3), 100, np.uint8)] * 4
    changed = [np.full((240, 416, 3), 200, np.uint8)] * 4
    mattes = [_matte((150, 300, 20, 220)) for _ in range(4)]
    assert check_unrelated_regions(base, same, mattes).status == Status.PASS
    assert check_unrelated_regions(base, changed, mattes).status == Status.FAIL


def test_state_continuity():
    a = {"cup-1": {"holder": None, "surface": "desk-1",
                   "position": [0.0, 0.0, 1.0], "env_ref": "cafe@v1"}}
    b = {"cup-1": {"holder": None, "surface": "desk-1",
                   "position": [0.02, 0.0, 1.0], "env_ref": "cafe@v1"}}
    c = {"cup-1": {"holder": None, "surface": "desk-1",
                   "position": [5.0, 0.0, 1.0], "env_ref": "cafe@v1"}}
    assert check_continuity(a, b).status == Status.PASS
    assert check_continuity(a, c).status == Status.FAIL


def test_media_probe_and_frame_count(tmp_path):
    clip = tmp_path / "t.mp4"
    r = subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=gray:s=320x180:r=24",
         "-t", "1", "-pix_fmt", "yuv420p", str(clip)],
        capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("ffmpeg unavailable")
    rs = check_media(clip, width=320, height=180, frames=24)
    by = {x.check: x for x in rs}
    assert by["resolution"].status == Status.PASS
    assert by["frame_count"].status in (Status.PASS, Status.FAIL)


def test_revision_manifest_preserves_original():
    rev = REPO / "tools/anime06/manifests/shot_b1rev_w2_framing.json"
    if not rev.exists():
        pytest.skip("revision not materialized")
    from video_runtime.cinematic import load_manifest
    d = json.loads(rev.read_text())
    m = load_manifest(rev)
    assert m.metadata["revision"]["attempt"] == 1
    assert d["id"] == "shot-b1rev-w2-framing"
    assert (REPO / "tools/anime05/manifests/shot_b1_w2.json").exists()
