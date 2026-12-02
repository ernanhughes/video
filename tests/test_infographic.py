"""VIDEO-INFOGRAPHIC-01 tests: configs, schedule, outputs, integration."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime.project_io import load_project  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
EX = REPO / "examples/infographics/irish-war-losses"
FINAL_SVG = EX / "assets/svg/final"
REMOTION = REPO / "renderers/remotion"


def test_configs_declare_exact_totals():
    a = json.loads((EX / "config-a.json").read_text())
    b = json.loads((EX / "config-b.json").read_text())
    assert (a["dead"], a["injured"]) == (40000, 20000)
    assert (b["dead"], b["injured"]) == (60000, 20000)
    for c in (a, b):
        assert c["representation_scale"] == 1
        assert 30 <= c["duration_s"] <= 60
        assert (c["width"], c["height"], c["fps"]) == (1280, 720, 24)
    for name in ("config-a-published.json", "config-b-published.json"):
        c = json.loads((EX / name).read_text())
        assert c["representation_scale"] == 10
        assert "10 people" in c["subtitle"]


@pytest.mark.parametrize("cfg", ["config-a.json", "config-b.json",
                                 "config-a-published.json",
                                 "config-b-published.json"])
def test_schedule_exact_and_monotonic(cfg):
    if not (REMOTION / "node_modules").exists():
        pytest.skip("Remotion deps not installed")
    npx = shutil.which("npx")
    if not npx:
        pytest.skip("npx not available")
    script = REMOTION / "src/infographic/verify-schedule.ts"
    if not script.exists():
        pytest.skip("verifier missing")
    r = subprocess.run(
        [npx, "tsx", str(script), str(EX / cfg)],
        cwd=REMOTION, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]
    data = json.loads(r.stdout)
    c = json.loads((EX / cfg).read_text())
    assert data["monotonic"] is True
    assert data["exact"] is True
    assert data["final_dead"] == c["dead"]
    assert data["final_injured"] == c["injured"]
    assert data["total_symbols"] == (
        c["dead"] + c["injured"]) // c["representation_scale"]


def test_video_project_validates():
    for tag in ("a", "b"):
        p = EX / f"video_project_{tag}.json"
        if not p.exists():
            pytest.skip("project not built")
        report = validate_project(load_project(p), project_path=p.resolve(),
                                  probe_assets=True)
        assert report.ok, [i.code for i in report.issues]


def test_v3_configs_full_population():
    for tag in ("a", "b"):
        c = json.loads((EX / f"config-{tag}-v3.json").read_text())
        assert c["representation_scale"] == 1
        assert c["pacing"] == "exp11"
        assert c["sprite_set"] == "final"
        assert (c["width"], c["height"], c["fps"]) == (3840, 2160, 24)
        assert (c["duration_s"], c["hold_s"]) == (38, 8)
        assert "one person" in c["subtitle"]
    a = json.loads((EX / "config-a-v3.json").read_text())
    b = json.loads((EX / "config-b-v3.json").read_text())
    assert (a["dead"], a["injured"]) == (40000, 20000)
    assert (b["dead"], b["injured"]) == (60000, 20000)


def _run_verifier(cfg: str) -> dict:
    if not (REMOTION / "node_modules").exists():
        pytest.skip("Remotion deps not installed")
    npx = shutil.which("npx")
    if not npx:
        pytest.skip("npx not available")
    script = REMOTION / "src/infographic/verify-schedule.ts"
    r = subprocess.run([npx, "tsx", str(script), str(EX / cfg)],
                       cwd=REMOTION, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]
    return json.loads(r.stdout)


@pytest.mark.parametrize("cfg,dead,injured,total", [
    ("config-a-v3.json", 40000, 20000, 60000),
    ("config-b-v3.json", 60000, 20000, 80000),
])
def test_v3_schedule_exact_monotonic_pacing(cfg, dead, injured, total):
    data = _run_verifier(cfg)
    assert data["monotonic"] is True
    assert data["exact"] is True
    assert data["final_dead"] == dead
    assert data["final_injured"] == injured
    assert data["total_symbols"] == total
    assert data["unique_ids"] == total
    by_t = {s["t"]: (s["dead"], s["injured"]) for s in data["samples"]}
    # Exponential pacing spot checks (individuals -> tens -> hundreds).
    assert sum(by_t[5.0]) < 60
    assert sum(by_t[10.0]) < 400
    assert sum(by_t[15.0]) < 2500
    assert sum(by_t[30.0]) == total
    assert sum(by_t[1.0]) <= 2
    # Opening beat + appearance-matches-count invariant (ghost regression).
    assert data["enter_le_time"] is True
    if cfg == "config-a-v3.json":
        assert data["first_enter"] <= 0.5
        assert data["first_time"] >= 2.0


def test_v3_sprite_set_present():
    sp = REMOTION / "src/infographic/sprites.ts"
    assert sp.exists()
    raw = sp.read_text()
    for k in ("hero_alive", "hero_dead", "hero_injured",
              "mid_alive", "mid_dead", "mid_injured",
              "field_alive", "field_dead", "field_injured"):
        assert f'"{k}' in raw, k
    assert "ANCHORS" in raw
    for s in ("alive", "dead", "injured"):
        assert (FINAL_SVG / f"soldier_{s}.svg").exists()
        raw_svg = (FINAL_SVG / f"soldier_{s}.svg").read_text()
        assert "<image" not in raw_svg and "<script" not in raw_svg


def test_v3_outputs_present_and_consistent():
    checks = [
        ("irish-war-losses-a-v3-4k.mp4", 3840, 2160, "24/1", 38.0),
        ("irish-war-losses-a-v3-1080p.mp4", 1920, 1080, "24/1", 38.0),
        ("irish-war-losses-a-v3-720p.mp4", 1280, 720, "24/1", 38.0),
    ]
    for name, w, h, fps, dur in checks:
        p = EX / name
        if not p.exists():
            pytest.skip(f"{name} not rendered")
        info = _probe(p, "format=duration:stream=codec_type,width,height,"
                         "r_frame_rate")
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        assert (v["width"], v["height"], v["r_frame_rate"]) == (w, h, fps)
        assert abs(float(info["format"]["duration"]) - dur) < 0.5
    gif = EX / "irish-war-losses-a-v3.gif"
    if gif.exists():
        info = _probe(gif, "stream=width,height")
        assert (info["streams"][0]["width"],
                info["streams"][0]["height"]) == (640, 360)
    webm = EX / "irish-war-losses-a-v3.webm"
    if webm.exists():
        info = _probe(webm, "stream=codec_type,width,height")
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        assert (v["width"], v["height"]) == (1920, 1080)
    png = EX / "irish-war-losses-a-v3-final.png"
    if png.exists():
        assert png.stat().st_size > 100_000


def test_v3_video_projects_validate():
    for tag in ("a", "b"):
        p = EX / f"video_project_{tag}_v3.json"
        if not p.exists():
            pytest.skip("v3 project not built")
        report = validate_project(load_project(p), project_path=p.resolve(),
                                  probe_assets=True)
        assert report.ok, [i.code for i in report.issues]



def _probe(path: Path, entries: str) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json",
         str(path)], capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def test_outputs_present_and_consistent():
    checks = [
        ("irish-war-losses-a.mp4", "video", 1280, 720, "24/1"),
        ("irish-war-losses-b.mp4", "video", 1280, 720, "24/1"),
    ]
    for name, kind, w, h, fps in checks:
        p = EX / name
        if not p.exists():
            pytest.skip(f"{name} not rendered")
        info = _probe(p, "stream=codec_type,width,height,r_frame_rate")
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        assert (v["width"], v["height"], v["r_frame_rate"]) == (w, h, fps)
    gif = EX / "irish-war-losses-a.gif"
    if gif.exists():
        info = _probe(gif, "stream=width,height")
        v = info["streams"][0]
        assert (v["width"], v["height"]) == (720, 405)
    webm = EX / "irish-war-losses-a.webm"
    if webm.exists():
        info = _probe(webm, "stream=codec_type,width,height")
        v = [s for s in info["streams"] if s["codec_type"] == "video"][0]
        assert (v["width"], v["height"]) == (1280, 720)
    for png in ("irish-war-losses-a-final.png", "irish-war-losses-b-final.png"):
        if (EX / png).exists():
            assert (EX / png).stat().st_size > 10_000
