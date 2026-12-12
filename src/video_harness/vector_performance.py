"""VS-05: performance channel helpers.

These functions keep the separation between measured mechanics (IK contact,
walking contact, audio envelope) and authored appearance explicit.
"""

from __future__ import annotations

import wave
from array import array
from pathlib import Path

from video_harness.vector_ik import IKResult


def contact_satisfied(result: IKResult, *, tolerance_px: float,
                      blend: float = 1.0) -> bool:
    """A contact is only accepted when the target is reachable, the solver
    residual is inside tolerance, and the authored blend is complete."""
    return bool(
        result.reachable
        and result.residual is not None
        and result.residual <= tolerance_px
        and blend >= 1.0
    )


def mouth_open_from_level(level: float) -> float:
    """Map a normalised audio level to visible mouth opening.

    This is amplitude-driven mouth activity, not lip-sync.
    """
    level = max(0.0, min(1.0, float(level)))
    if level < 0.12:
        return 0.05
    return round(min(1.0, 0.2 + 0.8 * level), 3)


def read_wav_envelope(path: Path, fps: int) -> tuple[float, list[float]]:
    """Return duration and per-frame normalised RMS levels for 16-bit PCM."""
    with wave.open(str(path), "rb") as handle:
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        rate = handle.getframerate()
        frames = handle.getnframes()
        raw = handle.readframes(frames)
    if width != 2:
        raise ValueError(f"expected 16-bit PCM, got sample width {width}")
    samples = array("h")
    samples.frombytes(raw)
    if channels > 1:
        samples = samples[::channels]
    per_frame = max(1, int(round(rate / fps)))
    levels: list[float] = []
    for start in range(0, len(samples), per_frame):
        chunk = samples[start:start + per_frame]
        if not chunk:
            break
        rms = (sum(value * value for value in chunk) / len(chunk)) ** 0.5
        levels.append(rms)
    peak = max(levels) if levels else 0.0
    normalised = [round(min(1.0, value / peak), 4) if peak else 0.0
                  for value in levels]
    duration = frames / rate if rate else 0.0
    return round(duration, 4), normalised
