"""VH-03 WP-B: experimental persistent Jeveration worker (stdio JSON-lines).

One resident process, sequential requests. The harness spawns this with the
model venv; nothing here imports harness code. Protocol:

  -> {"id": ..., "op": "t2i", "authorize": true, "prompt": ..., "seed": N, "out": <path>}
  <- {"id": ..., "status": "ok", "outputs": [...], "timings": {...}, "mem": {...}, "authorized_by": ...}
  -> {"id": ..., "op": "i2i", "authorize": true, "task": "hed|depth|colorize|anime|ghibli|watercolor",
      "image": <path>, "caption": ..., "seed": N, "out": <path>}
  -> {"id": ..., "op": "dense", "authorize": true, "image": <path>, "tasks": [...], "out_dir": <path>}
  -> {"id": ..., "op": "ping"}  <- {"id": ..., "status": "ok", "resident": true, "mem": {...}}
  -> {"id": ..., "op": "shutdown"}  <- {"id": ..., "status": "ok", "bye": true}

Every inference op requires "authorize": true AND VIDEO_ALLOW_GENERATIVE=1
in the worker environment at request time. Authority is per-request, never
retained across requests. No network. stdout carries only protocol lines;
all diagnostics go to stderr.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback


def _send(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload) + "\n")
    sys.stdout.flush()


def _err(text: str) -> None:
    sys.stderr.write(text + "\n")
    sys.stderr.flush()


def _framework_mem(torch) -> dict:
    if not torch.cuda.is_available():
        return {"cuda": False}
    return {
        "cuda": True,
        "allocated_mb": round(torch.cuda.memory_allocated() / 1048576, 1),
        "reserved_mb": round(torch.cuda.memory_reserved() / 1048576, 1),
        "max_allocated_mb": round(torch.cuda.max_memory_allocated() / 1048576, 1),
    }


def _check_auth(message: dict) -> str | None:
    if not message.get("authorize"):
        return "per-request authorize flag missing or false"
    if os.environ.get("VIDEO_ALLOW_GENERATIVE") != "1":
        return "VIDEO_ALLOW_GENERATIVE != 1 in worker environment"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--decoder", default=None)
    ap.add_argument("--source-decoder", default=None)
    ap.add_argument("--device", default="cuda")
    ap.add_argument("--adapter-version", default="0.1-worker")
    ap.add_argument("--install-root", default="C:/tools/Jeveration",
                    help="Jeveration install dir (provides the jeveration package).")
    args = ap.parse_args()

    sys.path.insert(0, args.install_root)

    # Library chatter (e.g. "attention mode is flash") must never reach
    # stdout: it shares the pipe with the JSON-lines protocol.
    real_stdout = sys.stdout
    sys.stdout = sys.stderr
    import torch
    from jeveration import JeverationPipeline
    sys.stdout = real_stdout

    t_load_start = time.time()
    pipe = JeverationPipeline(args.weights, decoder=args.decoder,
                              source_decoder=args.source_decoder,
                              device=args.device)
    if torch.cuda.is_available():
        torch.cuda.synchronize()
    load_s = round(time.time() - t_load_start, 3)

    _send({"ready": True, "pid": os.getpid(),
           "adapter_version": args.adapter_version,
           "torch": torch.__version__,
           "cuda": bool(torch.cuda.is_available()),
           "load_s": load_s,
           "mem": _framework_mem(torch)})

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except ValueError:
            _send({"id": None, "status": "error", "error": "invalid JSON request"})
            continue
        request_id = message.get("id")
        op = message.get("op")
        try:
            if op == "ping":
                _send({"id": request_id, "status": "ok", "resident": True,
                        "mem": _framework_mem(torch)})
            elif op == "shutdown":
                _send({"id": request_id, "status": "ok", "bye": True})
                return 0
            elif op in ("t2i", "i2i", "dense"):
                problem = _check_auth(message)
                if problem is not None:
                    _send({"id": request_id, "status": "refused", "error": problem})
                    continue
                t_start = time.time()
                if op == "t2i":
                    gen = pipe.generator(int(message.get("seed", 0)))
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_infer = time.time()
                    images = pipe.text_to_image([message["prompt"]], gen)
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_done = time.time()
                    from PIL import Image as _Image
                    _Image.fromarray(images[0]).save(message["out"])
                    outputs = [message["out"]]
                elif op == "i2i":
                    from jeveration.images import load_square, to_gray
                    source = load_square(message["image"], 512)
                    if message["task"] == "colorize":
                        source = to_gray(source)
                    elif message.get("from_photo"):
                        assert message["task"] in ("hed", "depth"), \
                            "--from-photo applies to hed / depth"
                        from jeveration.annotators import structure_map
                        source = structure_map(source, message["task"], args.device)
                    gen = pipe.generator(int(message.get("seed", 0)))
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_infer = time.time()
                    images = pipe.image_to_image(
                        source[None], message["task"],
                        captions=[message.get("caption", "")],
                        wording=int(message.get("wording", 0)),
                        generator=gen)
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_done = time.time()
                    from PIL import Image as _Image2
                    _Image2.fromarray(images[0]).save(message["out"])
                    outputs = [message["out"]]
                else:
                    import numpy as np
                    from PIL import Image
                    image = np.asarray(Image.open(message["image"]).convert("RGB"),
                                            dtype=np.uint8)
                    tasks = tuple(message["tasks"])
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_infer = time.time()
                    pred = {k: v[0].cpu().numpy()
                            for k, v in pipe.dense_predict(image[None], tasks).items()}
                    if torch.cuda.is_available():
                        torch.cuda.synchronize()
                    t_done = time.time()
                    outputs = []
                    if "seg" in pred:
                        seg = pred["seg"].astype(np.uint8)
                        Image.fromarray(seg).save(os.path.join(message["out_dir"], "seg.png"))
                        outputs.append(os.path.join(message["out_dir"], "seg.png"))
                    if "depth" in pred:
                        np.save(os.path.join(message["out_dir"], "depth.npy"),
                                pred["depth"].astype(np.float32))
                        outputs.append(os.path.join(message["out_dir"], "depth.npy"))
                    if "normal" in pred:
                        np.save(os.path.join(message["out_dir"], "normal.npy"),
                                pred["normal"].astype(np.float32))
                        outputs.append(os.path.join(message["out_dir"], "normal.npy"))
                _send({"id": request_id, "status": "ok", "outputs": outputs,
                        "timings": {"queue_to_done_s": round(t_done - t_start, 3),
                                    "inference_synced_s": round(t_done - t_infer, 3)},
                        "mem": _framework_mem(torch),
                        "authorized_by": "VIDEO_ALLOW_GENERATIVE=1 + per-request authorize"})
            else:
                _send({"id": request_id, "status": "error",
                        "error": f"unknown op {op!r}"})
        except Exception as exc:  # noqa: BLE001 - structured error responses
            _send({"id": request_id, "status": "error",
                    "error": f"{type(exc).__name__}: {exc}",
                    "traceback": traceback.format_exc(limit=5)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
