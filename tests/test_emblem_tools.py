"""VH-05 tests: deterministic emblem tools (no models, no GPU).

Compositing and measurement are pure OpenCV: byte-deterministic,
fixture-testable. Model-dependent claims live in retained receipts.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

REPO = Path(__file__).resolve().parents[1]
TOOLS = REPO / "tools" / "vh05"


def _flat_emblem(path: Path, size: int = 40) -> None:
    image = np.zeros((size, size, 4), dtype=np.uint8)
    cv2.rectangle(image, (8, 8), (size - 8, size - 8), (200, 200, 200, 255), -1)
    cv2.imwrite(str(path), image)


def _flat_base(path: Path, size: int = 200) -> None:
    image = np.full((size, size, 3), (10, 20, 40), dtype=np.uint8)
    cv2.imwrite(str(path), image)


def test_composite_deterministic_and_recorded(tmp_path: Path) -> None:
    base = tmp_path / "base.png"
    emblem = tmp_path / "emblem.png"
    _flat_base(base)
    _flat_emblem(emblem)
    out1, out2 = tmp_path / "o1.png", tmp_path / "o2.png"
    rec1, rec2 = tmp_path / "r1.json", tmp_path / "r2.json"
    for out, rec in ((out1, rec1), (out2, rec2)):
        completed = subprocess.run(
            [sys.executable, str(TOOLS / "emblem_composite.py"),
             "--base", str(base), "--emblem", str(emblem),
             "--at", "0.5,0.5", "--scale", "1.0",
             "--out", str(out), "--record", str(rec)],
            capture_output=True, text=True, check=False)
        assert completed.returncode == 0, completed.stderr
    assert out1.read_bytes() == out2.read_bytes()  # byte-deterministic
    record = json.loads(rec1.read_text(encoding="utf-8"))
    assert record["placement_fractional_center"] == [0.5, 0.5]
    assert record["scale"] == 1.0
    assert Path(record["output"]) == out1


def test_composite_overflow_refused(tmp_path: Path) -> None:
    base = tmp_path / "base.png"
    emblem = tmp_path / "emblem.png"
    _flat_base(base, size=50)
    _flat_emblem(emblem, size=40)
    completed = subprocess.run(
        [sys.executable, str(TOOLS / "emblem_composite.py"),
         "--base", str(base), "--emblem", str(emblem),
         "--at", "0.9,0.9", "--scale", "1.0",
         "--out", str(tmp_path / "o.png"), "--record", str(tmp_path / "r.json")],
        capture_output=True, text=True, check=False)
    assert completed.returncode != 0
    assert "overflows" in (completed.stderr + completed.stdout)


def test_original_preserved_by_composite(tmp_path: Path) -> None:
    base = tmp_path / "base.png"
    _flat_base(base)
    before = base.read_bytes()
    emblem = tmp_path / "emblem.png"
    _flat_emblem(emblem)
    subprocess.run(
        [sys.executable, str(TOOLS / "emblem_composite.py"),
         "--base", str(base), "--emblem", str(emblem),
         "--at", "0.5,0.5", "--scale", "1.0",
         "--out", str(tmp_path / "o.png"), "--record", str(tmp_path / "r.json")],
        capture_output=True, check=False)
    assert base.read_bytes() == before  # input never modified


def test_measure_not_found_below_threshold(tmp_path: Path) -> None:
    base = tmp_path / "blank.png"
    _flat_base(base)
    emblem = tmp_path / "emblem.png"
    _flat_emblem(emblem)
    out = tmp_path / "report.json"
    completed = subprocess.run(
        [sys.executable, str(TOOLS / "emblem_measure.py"),
         "--canonical", str(emblem), "--ref-pos", "0.5,0.5",
         "--images", str(base), "--out", str(out)],
        capture_output=True, text=True, check=False)
    assert completed.returncode == 0, completed.stderr
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["images"][str(base)]["visibility"] == "NOT-FOUND"
