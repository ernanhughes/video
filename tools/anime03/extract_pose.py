"""ANIME-03 E01: extract human pose from a source video with MediaPipe Pose.

Produces a model-independent pose_track JSON (see docs) plus an annotated
preview clip as raw extraction evidence. All third-party inputs (video,
model bundle) are hashed and recorded; nothing is redistributed.

Usage:
  python tools/anime03/extract_pose.py --video .tools/anime03/sources/walking_sands.webm \
      --t-start 2.0 --t-end 7.0 --fps 24 --out .tools/anime03/walk-sands
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

import cv2  # noqa: E402
import mediapipe as mp  # noqa: E402
from mediapipe.tasks import python as mp_python  # noqa: E402
from mediapipe.tasks.python import vision as mp_vision  # noqa: E402

JOINTS = [
    "nose", "left_eye_inner", "left_eye", "left_eye_outer",
    "right_eye_inner", "right_eye", "right_eye_outer", "left_ear",
    "right_ear", "mouth_left", "mouth_right", "left_shoulder",
    "right_shoulder", "left_elbow", "right_elbow", "left_wrist",
    "right_wrist", "left_pinky", "right_pinky", "left_index",
    "right_index", "left_thumb", "right_thumb", "left_hip",
    "right_hip", "left_knee", "right_knee", "left_ankle",
    "right_ankle", "left_heel", "right_heel", "left_foot_index",
    "right_foot_index",
]

BONES_DRAW = [
    ("left_shoulder", "right_shoulder"), ("left_shoulder", "left_elbow"),
    ("left_elbow", "left_wrist"), ("right_shoulder", "right_elbow"),
    ("right_elbow", "right_wrist"), ("left_shoulder", "left_hip"),
    ("right_shoulder", "right_hip"), ("left_hip", "right_hip"),
    ("left_hip", "left_knee"), ("left_knee", "left_ankle"),
    ("right_hip", "right_knee"), ("right_knee", "right_ankle"),
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--t-start", type=float, required=True)
    ap.add_argument("--t-end", type=float, required=True)
    ap.add_argument("--fps", type=float, default=24.0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=str(
        REPO / ".tools" / "anime03" / "models" / "pose_landmarker_full.task"))
    args = ap.parse_args()

    video = Path(args.video)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "annotated_frames"
    frames_dir.mkdir(exist_ok=True)

    base = mp_python.BaseOptions(model_asset_path=args.model)
    options = mp_vision.PoseLandmarkerOptions(
        base_options=base, running_mode=mp_vision.RunningMode.VIDEO,
        num_poses=1, min_pose_detection_confidence=0.5,
        min_tracking_confidence=0.5)
    landmarker = mp_vision.PoseLandmarker.create_from_options(options)

    cap = cv2.VideoCapture(str(video))
    if not cap.isOpened():
        print(f"SOURCE_UNREADABLE: {video}")
        return 2
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0

    t0 = time.time()
    track_frames = []
    annotated_paths = []
    n = 0
    present = 0
    while True:
        t = args.t_start + n / args.fps
        if t > args.t_end + 1e-9:
            break
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
        ok, frame = cap.read()
        if not ok:
            track_frames.append({"t": round(t, 4), "present": False, "joints": {}})
            n += 1
            continue
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB,
                            data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        result = landmarker.detect_for_video(mp_image, int(t * 1000))
        h, w = frame.shape[:2]
        if result.pose_world_landmarks:
            wl = result.pose_world_landmarks[0]
            nl = result.pose_landmarks[0]
            joints = {}
            image = {}
            for i, name in enumerate(JOINTS):
                vis = nl[i].visibility
                vis = float(vis) if vis is not None else 0.0
                joints[name] = [float(wl[i].x), float(wl[i].y),
                                 float(wl[i].z), round(vis, 4)]
                image[name] = [round(float(nl[i].x), 5), round(float(nl[i].y), 5),
                               round(vis, 4)]
            track_frames.append({"t": round(t, 4), "present": True,
                                 "joints": joints, "image": image})
            present += 1
            for a, b in BONES_DRAW:
                pa = (int(nl[JOINTS.index(a)].x * w), int(nl[JOINTS.index(a)].y * h))
                pb = (int(nl[JOINTS.index(b)].x * w), int(nl[JOINTS.index(b)].y * h))
                cv2.line(frame, pa, pb, (0, 255, 0), 2)
            for i, name in enumerate(JOINTS):
                cv2.circle(frame,
                           (int(nl[i].x * w), int(nl[i].y * h)), 3, (0, 0, 255), -1)
        else:
            track_frames.append({"t": round(t, 4), "present": False, "joints": {}})
        ap_ = frames_dir / f"ann_{n:04d}.png"
        cv2.imwrite(str(ap_), frame)
        annotated_paths.append(str(ap_))
        n += 1
    cap.release()
    wall = time.time() - t0

    track = {
        "id": "walk-sands-v1",
        "schema": "pose_track/0.1",
        "source": {
            "video": video.name,
            "video_sha256": sha256_file(video),
            "video_url": "https://commons.wikimedia.org/wiki/File:Walking_in_the_sands.webm",
            "license": "CC BY 3.0",
            "license_url": "https://creativecommons.org/licenses/by/3.0/",
            "artist": "sgu18ify (YouTube, via Wikimedia Commons)",
            "t_start": args.t_start,
            "t_end": args.t_end,
            "fps": args.fps,
            "src_fps": src_fps,
            "n_frames": n,
            "n_present": present,
        },
        "model": {
            "name": "mediapipe-pose-landmarker-full",
            "bundle": "pose_landmarker_full.task",
            "bundle_sha256": sha256_file(Path(args.model)),
            "bundle_url": "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task",
            "framework": f"mediapipe-{mp.__version__}",
            "mode": "VIDEO",
        },
        "joints": JOINTS,
        "frames": track_frames,
        "provenance": {
            "source": "external video (Wikimedia Commons, CC BY 3.0, attributed)",
            "license": "extraction of CC BY 3.0 video; attribution recorded; track is a new measurement artifact",
            "authors": "video ANIME-03 (extraction pipeline)",
            "extraction_wall_s": round(wall, 1),
        },
    }
    (out_dir / "pose_track.json").write_text(json.dumps(track), encoding="utf-8")
    print(f"TRACK_DONE frames={n} present={present} wall={wall:.1f}s")
    print(f"  track: {out_dir / 'pose_track.json'}")
    print(f"  annotated: {len(annotated_paths)} frames in {frames_dir}")
    return 0 if present > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
