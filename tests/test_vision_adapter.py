"""VH-03 WP-F/G tests: vision alignment logic + adapter refusal paths.

Alignment is deterministic software — fully tested here with fixtures.
The adapter's refusal/validation paths use a stub observer script; real
model observations are retained receipts, not unit tests.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from video_models.qwen_vl import Observation, QwenVLAdapter
from video_models.receipts import ReceiptStore
from video_runtime.providers import GenerationStatus

PYTHON = __import__("sys").executable


def _obs(**overrides) -> Observation:
    payload = {"image": "x.png", "subjects": ["a man in a blue uniform"],
               "character_count": 1, "objects": ["computer terminal"],
               "positions": {"a man in a blue uniform": "center"},
               "setting": "laboratory", "properties": {},
               "uncertainties": [], "raw": ""}
    payload.update(overrides)
    return Observation(**payload)


def test_align_all_pass() -> None:
    result = QwenVLAdapter.align(
        _obs(), required=["blue uniform", "computer terminal"],
        prohibited=["outdoor scene"], expected_count=1)
    assert all(v.verdict == "PASS" for v in result.verdicts)
    assert result.pass_rate == 1.0


def test_align_missing_required_fails() -> None:
    result = QwenVLAdapter.align(
        _obs(), required=["red car"], prohibited=["outdoor scene"])
    fails = [v for v in result.verdicts if v.verdict == "FAIL"]
    assert len(fails) == 1 and fails[0].requirement == "red car"
    assert result.pass_rate == 0.5  # 1 pass (prohibited absent), 1 fail


def test_align_prohibited_present_fails() -> None:
    result = QwenVLAdapter.align(
        _obs(setting="outdoor scene"), required=[], prohibited=["outdoor scene"])
    assert result.verdicts[0].verdict == "FAIL"


def test_align_abstention_is_uncertain() -> None:
    result = QwenVLAdapter.align(
        _obs(subjects=[], objects=[], positions={}, properties={},
             character_count=None, uncertainties=["cannot tell"]),
        required=["blue uniform"], prohibited=[], expected_count=2)
    kinds = {v.requirement: v.verdict for v in result.verdicts}
    assert kinds["blue uniform"] == "UNCERTAIN"
    assert kinds["count==2"] == "UNCERTAIN"
    assert result.pass_rate is None  # nothing decided


def test_align_count_mismatch_fails() -> None:
    result = QwenVLAdapter.align(_obs(), required=[], prohibited=[], expected_count=3)
    assert result.verdicts[0].verdict == "FAIL"
    assert "observed 1" in result.verdicts[0].detail


def _stub_observer(tmp_path: Path, payload: dict) -> Path:
    script = tmp_path / "stub_observe.py"
    script.write_text(
        "import argparse, json\n"
        "ap = argparse.ArgumentParser()\n"
        "ap.add_argument('--model'); ap.add_argument('--image'); ap.add_argument('--out')\n"
        "a = ap.parse_args()\n"
        "open(a.out, 'w').write(json.dumps(" + json.dumps(payload) + "))\n",
        encoding="utf-8")
    return script


def _adapter(tmp_path: Path, payload: dict | None = None) -> QwenVLAdapter:
    install = tmp_path / "vl"
    install.mkdir(exist_ok=True)
    observation = payload if payload is not None else {
        "subjects": ["two engineers"], "character_count": 2,
        "objects": ["computer terminal"], "positions": {}, "setting": "laboratory",
        "properties": {}, "uncertainties": [], "raw": "two engineers in a laboratory"}
    return QwenVLAdapter(
        model_dir=install, python=Path(PYTHON),
        script=_stub_observer(tmp_path, observation),
        receipts=ReceiptStore(tmp_path / "runs"),
        model_id="fixture-vl", evidence_kind="fixture")


def test_observe_refuses_without_authorization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("VIDEO_ALLOW_GENERATIVE", raising=False)
    adapter = _adapter(tmp_path)
    result = adapter.observe("whatever.png", allow_inference=True)
    assert result.status == GenerationStatus.REFUSED
    assert "not authorized" in (result.error or "")


def test_observe_missing_image(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    adapter = _adapter(tmp_path)
    result = adapter.observe(str(tmp_path / "ghost.png"), allow_inference=True)
    assert result.status == GenerationStatus.FAILED
    assert "not found" in (result.error or "")


def test_observe_stub_success_and_receipt(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    image = tmp_path / "img.png"
    image.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 2000)
    adapter = _adapter(tmp_path)
    result = adapter.observe(str(image), allow_inference=True)
    assert result.status == GenerationStatus.SUCCEEDED, result.error
    assert result.observation is not None
    assert result.observation.character_count == 2
    run_id = adapter.receipts.list_ids()[0]
    receipt = adapter.receipts.get(run_id)
    assert receipt.exit_status == "succeeded"
    assert receipt.evidence_kind == "fixture"
    assert receipt.input_digests  # source image fingerprinted


def test_observe_malformed_output(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIDEO_ALLOW_GENERATIVE", "1")
    image = tmp_path / "img.png"
    image.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * 2000)
    install = tmp_path / "vl2"
    install.mkdir()
    script = tmp_path / "bad_observe.py"
    script.write_text(
        "import argparse\nap = argparse.ArgumentParser()\n"
        "ap.add_argument('--model'); ap.add_argument('--image'); ap.add_argument('--out')\n"
        "a = ap.parse_args()\nopen(a.out, 'w').write('not json{{')\n",
        encoding="utf-8")
    from video_models.qwen_vl import QwenVLAdapter as A
    adapter = A(model_dir=install, python=Path(PYTHON), script=script,
                receipts=ReceiptStore(tmp_path / "runs2"),
                model_id="fixture-vl", evidence_kind="fixture")
    result = adapter.observe(str(image), allow_inference=True)
    assert result.status == GenerationStatus.FAILED
    assert "unparseable" in (result.error or "")


def test_crop_region_validates_bounds(tmp_path: Path) -> None:
    from PIL import Image as _Image

    from video_models.qwen_vl import AdapterError, QwenVLAdapter

    image = tmp_path / "img.png"
    _Image.new("RGB", (256, 256), (10, 20, 30)).save(image)
    with pytest.raises(AdapterError, match="must be fractional"):
        QwenVLAdapter._crop_region(image, (0.5, 0.5, 0.4, 0.9), tmp_path)
    with pytest.raises(AdapterError, match="too small"):
        QwenVLAdapter._crop_region(image, (0.0, 0.0, 0.001, 0.001), tmp_path)
    cropped = QwenVLAdapter._crop_region(image, (0.25, 0.25, 0.75, 0.75), tmp_path)
    assert _Image.open(cropped).size == (128, 128)
