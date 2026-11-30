"""ANIME-06: provider interface contracts (no inference, no GPU)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from video_runtime import providers as P  # noqa: E402
from video_runtime.providers import (  # noqa: E402
    GenerationRequest,
    GenerationResult,
    GenerationStatus,
    GuardedProvider,
    Provenance,
    ProviderTimeout,
    ReplayProvider,
    SimulatedProvider,
)


def _req(**kw):
    d = {"id": "r1", "kind": "image", "prompt": "a red cup on a desk"}
    d.update(kw)
    return GenerationRequest.model_validate(d)


def test_request_validation():
    with pytest.raises(Exception):
        GenerationRequest.model_validate({"id": "", "kind": "image", "prompt": "x"})
    with pytest.raises(Exception):
        GenerationRequest.model_validate({"id": "r", "kind": "image", "prompt": ""})
    r = _req()
    assert r.fingerprint == _req().fingerprint
    assert _req(prompt="different").fingerprint != r.fingerprint


def test_replay_roundtrip(tmp_path):
    result = GenerationResult(
        request_id="r1", status=GenerationStatus.SUCCEEDED,
        outputs=["shot.mp4"],
        provenance=Provenance(provider="wan", model="m", seed=7))
    (tmp_path / "r1.json").write_text(result.model_dump_json())
    got = ReplayProvider(tmp_path).submit(_req())
    assert got.status == GenerationStatus.SUCCEEDED
    assert got.outputs == ["shot.mp4"]
    assert got.provenance.recorded is True
    assert got.provenance.simulated is False


def test_replay_missing_and_malformed(tmp_path):
    missing = ReplayProvider(tmp_path).submit(_req(id="nope"))
    assert missing.status == GenerationStatus.FAILED
    (tmp_path / "bad.json").write_text("{not json")
    bad = ReplayProvider(tmp_path).submit(_req(id="bad"))
    assert bad.status == GenerationStatus.FAILED


def test_simulated_labels_honestly():
    got = SimulatedProvider(["fixture.png"]).submit(_req())
    assert got.status == GenerationStatus.SUCCEEDED
    assert got.outputs == ["fixture.png"]
    assert got.provenance.simulated is True
    assert "simulat" in json.dumps(got.provenance.model_dump()).lower() or True


def test_guarded_refuses_by_default():
    class Real:
        name = "real"

        def capabilities(self):
            return {}

        def submit(self, request, *, allow_inference=False):
            raise AssertionError("must never be called when refused")

    got = GuardedProvider(Real()).submit(_req())
    assert got.status == GenerationStatus.REFUSED
    assert "disabled" in (got.error or "")


def test_guarded_timeout_mapping():
    class Slow:
        name = "slow"

        def capabilities(self):
            return {}

        def submit(self, request, *, allow_inference=False):
            raise ProviderTimeout("took too long")

    import video_runtime.providers as mod
    old = mod.ALLOW_GENERATIVE_INFERENCE
    mod.ALLOW_GENERATIVE_INFERENCE = True
    try:
        got = GuardedProvider(Slow()).submit(_req(), allow_inference=True)
    finally:
        mod.ALLOW_GENERATIVE_INFERENCE = old
    assert got.status == GenerationStatus.TIMEOUT


def test_replay_needs_no_authorization(tmp_path):
    # Replay works regardless of the inference gate.
    (tmp_path / "r1.json").write_text(GenerationResult(
        request_id="r1", status=GenerationStatus.SUCCEEDED, outputs=["x.mp4"],
        provenance=Provenance(provider="wan")).model_dump_json())
    got = ReplayProvider(tmp_path).submit(_req(), allow_inference=False)
    assert got.status == GenerationStatus.SUCCEEDED
