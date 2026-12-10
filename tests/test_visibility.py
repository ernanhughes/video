"""VH-06 WP-E tests: visibility decisions on synthetic masks."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from vh06.visibility import decide_visibility  # noqa: E402


def test_fully_visible() -> None:
    d = decide_visibility(None, (10, 10, 60, 60), (200, 200))
    assert d["visibility"] == "VISIBLE"
    assert "composite normally" in d["action"]


def test_fully_occluded_skips_without_defect() -> None:
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[0:100, 0:100] = 255
    d = decide_visibility(mask, (10, 10, 40, 40), (200, 200))
    assert d["visibility"] == "OCCLUDED"
    assert "do not report defect" in d["action"]


def test_out_of_view() -> None:
    d = decide_visibility(None, (300, 300, 400, 400), (200, 200))
    assert d["visibility"] == "OUT_OF_VIEW"


def test_partial_clips() -> None:
    mask = np.zeros((200, 200), dtype=np.uint8)
    mask[0:200, 100:200] = 255  # right half covered
    d = decide_visibility(mask, (50, 50, 150, 150), (200, 200))
    assert d["visibility"] == "PARTIAL"
    assert "clip" in d["action"]
