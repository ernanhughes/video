"""ANIME-08: local audio track (narration + ambience + footsteps/thuds).

All synthesized locally; no downloads, no external services.
- narration: Windows SAPI (offline system voices), one WAV per line
- ambience: ffmpeg brown-noise room tone in ffmpeg? generated here with numpy
- sfx: decaying noise footsteps + low thud, placed on the film timeline
"""
from __future__ import annotations

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / ".tools/anime08/audio"
OUT.mkdir(parents=True, exist_ok=True)
SR = 22050
DUR = 32.0

NARRATION = [
    (3.6, "The cafe had grown quiet. On the table, someone had left a book."),
    (13.6, "Aria set it where the evening light would find it."),
    (21.4, "Some stories wait to be found."),
]


def sapi(text: str, path: Path, voice: str = "Microsoft Zira Desktop") -> None:
    ps = REPO / ".tools/anime08/audio/_tts.ps1"
    ps.write_text(
        "Add-Type -AssemblyName System.Speech\n"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
        f"$s.SelectVoice('{voice}')\n"
        "$s.Rate = -1\n"
        f"$s.SetOutputToWaveFile('{path}')\n"
        f"$s.Speak('{text}')\n"
        "$s.Dispose()\n", encoding="utf-8")
    subprocess.run(["powershell", "-ExecutionPolicy", "Bypass", "-File",
                    str(ps)], check=True)
    ps.unlink(missing_ok=True)


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as w:
        n = w.getnframes()
        data = np.frombuffer(w.readframes(n), dtype=np.int16)
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
        return data.astype(np.float32) / 32768.0, w.getframerate()


def resample(x: np.ndarray, src: int, dst: int) -> np.ndarray:
    if src == dst:
        return x
    n = int(len(x) * dst / src)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def write_wav(path: Path, x: np.ndarray) -> None:
    y = np.clip(x, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype(np.int16).tobytes())


def footstep(dur=0.16):
    t = np.arange(int(SR * dur)) / SR
    noise = np.random.default_rng(3).normal(0, 1, len(t))
    env = np.exp(-t * 38)
    band = np.convolve(noise, [0.02, 0.06, 0.12, 0.06, 0.02], mode="same")
    thump = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 30) * 0.5
    return (band * env * 0.7 + thump).astype(np.float32)


def thud(dur=0.35):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18) * 0.9).astype(np.float32)


def place(track, sample, at, gain=1.0):
    i = int(at * SR)
    n = min(len(sample), len(track) - i)
    if n > 0:
        track[i:i + n] += sample[:n] * gain


def main() -> int:
    n = int(DUR * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)
    # Room tone: brown-ish noise + slow swell.
    amb = np.cumsum(rng.normal(0, 0.02, n))
    amb -= amb.mean()
    amb = np.convolve(amb, np.ones(220) / 220, mode="same")
    amb = amb / (np.abs(amb).max() + 1e-9) * 0.06
    amb *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.05 * t))

    sfx = np.zeros(n, np.float32)
    fs = footstep()
    for start, end in ((3.1, 7.0), (10.1, 13.0), (25.1, 29.0)):
        k = start
        while k < end:
            place(sfx, fs, k, 0.5)
            k += 0.48
    place(sfx, thud(), 15.0, 0.6)   # book lifted
    place(sfx, thud(), 17.6, 0.7)   # book placed

    narr = np.zeros(n, np.float32)
    for at, text in NARRATION:
        p = OUT / f"line_{int(at*10)}.wav"
        sapi(text, p)
        x, sr = read_wav(p)
        x = resample(x, sr, SR)
        peak = np.abs(x).max() + 1e-9
        x = x / peak * 0.32
        place(narr, x, at, 1.0)
        print("narration", at, round(len(x) / SR, 2), "s")

    mix = np.clip(amb * 0.9 + sfx * 0.8 + narr, -1, 1)
    wav = OUT / "film_audio.wav"
    write_wav(wav, mix)
    (OUT / "audio_manifest.json").write_text(json.dumps({
        "narration_voice": "Microsoft Zira Desktop (Windows SAPI, offline)",
        "lines": [{"t": a, "text": s} for a, s in NARRATION],
        "ambience": "synthesized brown noise room tone (owned)",
        "sfx": "synthesized footsteps + book thuds (owned)",
        "duration_s": DUR, "sample_rate": SR,
        "wav": str(wav)}, indent=2))
    print("AUDIO_DONE", wav)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
