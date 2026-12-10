"""VH-08 tests: programmatic assembly determinism + V2 contract checks."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from video_cli.main import app

REPO = Path(__file__).resolve().parents[1]
V2 = REPO / "productions" / "awakening-v1" / "v2"
SPEC = REPO / "productions" / "awakening-v1" / "spec-v0.2.json"

runner = CliRunner()


def test_v2_spec_totals_30s() -> None:
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    assert sum(s["duration"] for s in spec["shots"]) == 30.0
    assert [s["id"] for s in spec["shots"]] == ["s1", "s2", "s3", "s4", "s5", "s6", "s7"]


def test_v2_theo_has_ground_position() -> None:
    project = json.loads((V2 / "project.json").read_text(encoding="utf-8"))
    s2 = next(s for s in project["scenes"] if s["id"] == "s2")
    theo = next(ld for ld in s2["layers"] if ld["id"] == "s2-theo")
    assert theo["properties"].get("y", 0) > 300, "Theo must stand on the floor, not float at top"


def test_v2_cursor_is_opaque_image_not_text() -> None:
    project = json.loads((V2 / "project.json").read_text(encoding="utf-8"))
    s1 = next(s for s in project["scenes"] if s["id"] == "s1")
    cursor = next(ld for ld in s1["layers"] if ld["id"] == "s1-cursor")
    assert cursor["kind"] == "image", "opacity animates only on image/video layers"


def test_v2_dialogue_covered_by_audio() -> None:
    project = json.loads((V2 / "project.json").read_text(encoding="utf-8"))
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in spec["shots"]}
    for scene in project["scenes"]:
        n_lines = len(by_id[scene["id"]].get("dialogue", []))
        audio = [ld for ld in scene["layers"] if ld["kind"] == "audio"]
        if n_lines:
            assert len(audio) >= 1, f"{scene['id']}: dialogue without audio"
            total = sum(a["duration"] for a in audio)
            assert total <= scene["duration"] + 0.01


def test_v2_validates() -> None:
    result = runner.invoke(app, ["validate", str(V2 / "project.json")])
    assert result.exit_code == 0, result.output


def test_v2_manifest_matches_project() -> None:
    import hashlib

    project = json.loads((V2 / "project.json").read_text(encoding="utf-8"))
    manifest = json.loads((V2 / "build-manifest.json").read_text(encoding="utf-8"))
    assert manifest["spec"] == "spec-v0.2.json"
    assert [s["shot"] for s in manifest["shots"]] == [s["id"] for s in project["scenes"]]
    for fname, digest in manifest["assets"].items():
        if fname == "walk-s3.mp4":
            continue  # git-ignored L1 derivative; verified locally, rebuilt by run_shot
        data = (V2 / "assets" / fname).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, fname


def test_v2_s6_has_no_overlapping_captions() -> None:
    project = json.loads((V2 / "project.json").read_text(encoding="utf-8"))
    s6 = next(s for s in project["scenes"] if s["id"] == "s6")
    texts = [ld for ld in s6["layers"] if ld["kind"] == "text"]
    assert len(texts) == 1, "dialogue line is the only s6 caption"
    assert texts[0]["text"].startswith("Theo:")
