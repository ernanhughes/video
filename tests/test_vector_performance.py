"""VS-05: performance helper fixtures."""

from __future__ import annotations

import math
import struct
import wave

from video_harness.vector_ik import IKResult
from video_harness.vector_performance import (contact_satisfied,
                                              mouth_open_from_level,
                                              read_wav_envelope)


def _result(*, reachable: bool, residual: float | None) -> IKResult:
    return IKResult(reachable=reachable, origin=(0, 0), target=(1, 0),
                    elbow=(0, 1), hand=(1, 0), residual=residual,
                    upper_angle_deg=0.0, lower_angle_deg=0.0)


def test_contact_requires_reachable_residual_and_full_blend() -> None:
    solved = _result(reachable=True, residual=0.0)
    assert contact_satisfied(solved, tolerance_px=2.0)
    assert not contact_satisfied(solved, tolerance_px=2.0, blend=0.5)


def test_contact_rejects_residual_outside_tolerance() -> None:
    solved = _result(reachable=True, residual=3.0)
    assert not contact_satisfied(solved, tolerance_px=2.0)


def test_contact_rejects_unreachable_target() -> None:
    unsolved = _result(reachable=False, residual=10.0)
    assert not contact_satisfied(unsolved, tolerance_px=2.0)


def test_mouth_level_mapping_is_gated_and_monotonic() -> None:
    assert mouth_open_from_level(0.0) == 0.05
    assert mouth_open_from_level(0.11) == 0.05
    quiet = mouth_open_from_level(0.3)
    loud = mouth_open_from_level(0.9)
    assert 0.05 < quiet < loud <= 1.0


def test_wav_envelope_measures_silence_and_tone(tmp_path) -> None:
    path = tmp_path / "tone.wav"
    rate = 8000
    frames = 4000
    samples = []
    for index in range(frames):
        if index < frames // 2:
            samples.append(0)
        else:
            samples.append(int(12000 * math.sin(2 * math.pi * 440 * index / rate)))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(struct.pack("<" + "h" * len(samples), *samples))
    duration, levels = read_wav_envelope(path, 100)
    assert abs(duration - 0.5) < 1e-6
    assert len(levels) >= 40
    assert max(levels) == 1.0
    assert min(levels[:15]) == 0.0
