"""Run the Unlimited-SVG smoke test under the Video GPU lease.

The WSL2 model process is external to the Video provider stack, but it must
still obey exclusive residency and capacity checks. This wrapper owns the
lease for the duration of the subprocess, captures the output, and releases.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

from video_harness.leases import LeaseError, acquire, check_capacity, release

REPO = Path(__file__).resolve().parents[2]
DISTRO = "Ubuntu-24.04"
WSL_ROOT = "/home/ernan/vs02r"


def wsl_path(path: Path) -> str:
    resolved = path.resolve()
    drive = resolved.drive.rstrip(":").lower()
    rest = str(resolved)[len(resolved.drive):].replace("\\", "/")
    return f"/mnt/{drive}{rest}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--dtype", default="bfloat16",
                        choices=["bfloat16", "float16", "float32"])
    parser.add_argument("--base-size", type=int, default=1024)
    parser.add_argument("--image-size", type=int, default=1024)
    parser.add_argument("--min-free-mb", type=float, default=7000)
    parser.add_argument("--timeout-s", type=int, default=3600)
    args = parser.parse_args()
    image = Path(args.image)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    lease_root = REPO / "build" / "vs02r" / "leases"
    started = time.time()
    receipt: dict = {
        "model": "baidu/Unlimited-SVG",
        "revision": "b639846504cd82058351bd2db65da17c4a848b6c",
        "dtype": args.dtype, "base_size": args.base_size,
        "image_size": args.image_size, "image": str(image),
        "out": str(out),
    }
    lease = None
    try:
        check_capacity(args.min_free_mb)
        lease = acquire(lease_root, owner="vs02r-smoke",
                        model_id="unlimited-svg")
        receipt["lease_token"] = lease.token[:8]
        command = [
            "wsl", "-d", DISTRO, "--", "bash", "-lc",
            (f"cd {WSL_ROOT} && .venv-svg-hf/bin/python smoke.py "
             f"--model {WSL_ROOT}/model "
             f"--image {wsl_path(image)} --out {wsl_path(out)} "
             f"--dtype {args.dtype} --base-size {args.base_size} "
             f"--image-size {args.image_size}")]
        completed = subprocess.run(command, capture_output=True, text=True,
                                   timeout=args.timeout_s, check=False)
        receipt["exit_code"] = completed.returncode
        receipt["stdout_tail"] = completed.stdout[-4000:]
        receipt["stderr_tail"] = completed.stderr[-4000:]
        (out / "smoke.stdout.log").write_text(completed.stdout,
                                              encoding="utf-8")
        (out / "smoke.stderr.log").write_text(completed.stderr,
                                              encoding="utf-8")
        receipt["status"] = "succeeded" if completed.returncode == 0 else "failed"
    except LeaseError as exc:
        receipt["status"] = "blocked"
        receipt["error"] = str(exc)
    except subprocess.TimeoutExpired as exc:
        receipt["status"] = "timeout"
        receipt["error"] = f"smoke timed out after {args.timeout_s}s"
    finally:
        if lease is not None:
            try:
                release(lease_root, "vs02r-smoke", lease.token)
                receipt["lease_released"] = True
            except LeaseError as exc:
                receipt["lease_released"] = False
                receipt["release_error"] = str(exc)
        receipt["wall_s"] = round(time.time() - started, 2)
        (out / "run-receipt.json").write_text(
            json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if receipt.get("status") == "succeeded" else 2


if __name__ == "__main__":
    raise SystemExit(main())
