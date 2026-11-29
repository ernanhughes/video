"""ANIME-02 shot orchestrator (runs in project venv, not in Blender).

Validates the shot manifest, invokes Blender headless, samples GPU memory
during the render, encodes PNG frames to MP4 with FFmpeg, builds a contact
sheet, and writes a run report.

Usage:
  python tools/anime02/run_shot.py --manifest tools/anime02/manifests/shot_baseline.json --work .tools/anime02/baseline
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import CinematicError, load_manifest  # noqa: E402

BLENDER = REPO / ".tools" / "blender-4.5.16-windows-x64" / "blender.exe"
PUPPET = REPO / "tools" / "anime02" / "puppet.py"


def sh(cmd: list[str], log_path: Path) -> tuple[int, float]:
    start = time.time()
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        assert proc.stdout is not None
        for line in proc.stdout:
            log.write(line)
        proc.wait()
        return proc.returncode, time.time() - start


class GpuSampler(threading.Thread):
    """Poll nvidia-smi for used VRAM (MiB) until stopped."""

    def __init__(self, interval: float = 2.0):
        super().__init__(daemon=True)
        self.interval = interval
        self.peak_mib = 0
        self.samples = 0
        self._stop = threading.Event()

    def run(self) -> None:
        while not self._stop.is_set():
            try:
                out = subprocess.run(
                    ["nvidia-smi", "--query-gpu=memory.used",
                     "--format=csv,noheader,nounits"],
                    capture_output=True, text=True, timeout=15,
                )
                if out.returncode == 0:
                    for line in out.stdout.strip().splitlines():
                        try:
                            used = int(line.strip().split()[0])
                        except ValueError:
                            continue
                        self.samples += 1
                        self.peak_mib = max(self.peak_mib, used)
            except Exception:
                pass
            self._stop.wait(self.interval)

    def stop(self) -> int:
        self._stop.set()
        return self.peak_mib


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--anim-json", default=None,
                    help="retargeted animation asset forwarded to puppet.py")
    ap.add_argument("--assets-root", default=None,
                    help="asset root forwarded to puppet.py --assets-root")
    args = ap.parse_args()

    manifest_path = Path(args.manifest).resolve()
    work = Path(args.work).resolve()
    frames_dir = work / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    try:
        manifest = load_manifest(manifest_path)
    except CinematicError as exc:
        print(f"MANIFEST_INVALID: {exc}")
        return 2

    if not BLENDER.exists():
        print(f"BLENDER_MISSING: {BLENDER}")
        return 2

    sampler = GpuSampler()
    sampler.start()
    blender_args = (
        [str(BLENDER), "--background", "--python-exit-code", "1",
         "--python", str(PUPPET), "--",
         "--manifest", str(manifest_path), "--frames-out", str(frames_dir)]
    )
    if args.anim_json:
        anim_path = Path(args.anim_json).resolve()
        if not anim_path.exists():
            print(f"ANIM_MISSING: {anim_path}")
            return 2
        blender_args += ["--anim-json", str(anim_path)]
        anim_sha = sha256_file(anim_path)
    else:
        anim_sha = ""
    if args.assets_root:
        blender_args += ["--assets-root", str(Path(args.assets_root).resolve())]
    rc, wall_s = sh(blender_args, work / "blender.log")
    peak_mib = sampler.stop()
    sampler.join(timeout=10)

    report: dict = {
        "shot_id": manifest.id,
        "manifest": str(manifest_path),
        "manifest_sha256": sha256_file(manifest_path),
        "anim_json": str(Path(args.anim_json).resolve()) if args.anim_json else "",
        "anim_sha256": anim_sha,
        "blender_returncode": rc,
        "blender_wall_s": round(wall_s, 1),
        "gpu_peak_used_mib": peak_mib,
        "gpu_samples": sampler.samples,
    }

    if rc != 0:
        print(f"BLENDER_FAILED rc={rc} wall={wall_s:.1f}s")
        (work / "run_report.json").write_text(json.dumps(report, indent=2))
        return 1

    frames = sorted(frames_dir.glob("frame_*.png"))
    report["frames_rendered"] = len(frames)
    report["frame_bytes_total"] = sum(f.stat().st_size for f in frames)

    fps = manifest.output.fps
    mp4 = work / f"{manifest.id}.mp4"
    rc, enc_s = sh(
        ["ffmpeg", "-y", "-framerate", str(int(fps)), "-i",
         str(frames_dir / "frame_%04d.png"),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
         str(mp4)],
        work / "ffmpeg.log",
    )
    report["encode_wall_s"] = round(enc_s, 1)
    report["mp4"] = str(mp4) if mp4.exists() else ""
    report["mp4_bytes"] = mp4.stat().st_size if mp4.exists() else 0
    if mp4.exists():
        report["mp4_sha256"] = sha256_file(mp4)

    # Contact sheet: 8 sampled frames in a 4x2 tile.
    sheet = work / f"{manifest.id}_contact.png"
    rc2, _ = sh(
        ["ffmpeg", "-y", "-framerate", str(int(fps)), "-i",
         str(frames_dir / "frame_%04d.png"),
         "-vf", "select='eq(n\\,1)+eq(n\\,7)+eq(n\\,13)+eq(n\\,19)+eq(n\\,25)+eq(n\\,31)+eq(n\\,37)+eq(n\\,43)'"
                 ",scale=320:180,tile=4x2",
         "-frames:v", "1", str(sheet)],
        work / "contact.log",
    )
    report["contact_sheet"] = str(sheet) if sheet.exists() else ""

    (work / "run_report.json").write_text(json.dumps(report, indent=2))
    print("SHOT_DONE " + json.dumps(report))
    return 0 if (frames and mp4.exists()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
