"""VH-07 tests: storyboard determinism + benchmark spec integrity (no GPU, no SAPI)."""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools" / "vh07"))

import storyboard as storyboard_mod  # noqa: E402


def test_draw_panel_deterministic() -> None:
    shot = {"id": "s3", "action": "x"}
    first = storyboard_mod.draw_panel(shot, 800, 220, "idle", 1.0, 640, 360)
    second = storyboard_mod.draw_panel(shot, 800, 220, "idle", 1.0, 640, 360)
    first_bytes, second_bytes = io.BytesIO(), io.BytesIO()
    first.save(first_bytes, format="PNG")
    second.save(second_bytes, format="PNG")
    assert first_bytes.getvalue() == second_bytes.getvalue()


def test_ghost_differs_from_solid() -> None:
    shot = {"id": "s3", "action": "x"}
    import io as _io

    def _bytes(theo, ghost):
        buf = _io.BytesIO()
        storyboard_mod.draw_panel(shot, theo, ghost, "idle", 1.0, 640.0, 360.0).save(buf, format="PNG")
        return buf.getvalue()

    assert _bytes(800, 220) != _bytes(800, None)


def test_benchmark_spec_consistent() -> None:
    spec = json.loads((REPO / "productions" / "awakening-v1" / "spec.json").read_text(encoding="utf-8"))
    total = sum(s["duration"] for s in spec["shots"])
    assert total == 30.0
    assert [s["id"] for s in spec["shots"]] == ["s1", "s2", "s3", "s4", "s5", "s6", "s7"]
    for shot in spec["shots"]:
        assert shot["action"] and shot["duration"] > 0
    dialogue = [line for s in spec["shots"] for line in s.get("dialogue", [])]
    assert len(dialogue) == 4
    assert all(set(line) >= {"speaker", "line"} for line in dialogue)
