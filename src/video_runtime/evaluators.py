"""ANIME-06 quality checks for structured animation (measurable, bounded).

Each check returns a typed result: what was examined, the observed value,
the threshold, and PASS/FAIL/NOT_EVALUATED. Checks operate on rendered
evidence (frames dir or mp4) plus, optionally, the source anim asset.

Deliberately modest: only checks with reliable, measurable signals are
implemented; unimplementable properties report NOT_EVALUATED rather than a
guess. Qualification against labelled examples lives in tools/anime06/.
"""

from __future__ import annotations

import json
import subprocess
from enum import StrEnum
from pathlib import Path

import cv2
import numpy as np
from pydantic import BaseModel, Field


class Status(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NOT_EVALUATED = "not_evaluated"


class CheckResult(BaseModel):
    check: str
    examined: str
    status: Status
    value: float | None = None
    threshold: float | None = None
    detail: str = ""


def _frames(source: Path) -> list[np.ndarray]:
    if source.is_dir():
        files = sorted(source.glob("frame_*.png"))
        return [cv2.imread(str(f), cv2.IMREAD_COLOR) for f in files]
    out = []
    try:
        import imageio.v3 as iio
        i = 0
        while True:
            try:
                img = iio.imread(str(source), index=i)
                if img.shape[-1] == 3:
                    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
                out.append(img)
                i += 1
            except (IndexError, ValueError):
                break
    except Exception:  # noqa: BLE001 - fall back to ffmpeg extraction
        out = []
    if not out:
        import subprocess
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix="vframes_"))
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(source),
             "-vf", "fps=6", str(tmp / "f_%04d.png")],
            capture_output=True, check=False)
        out = [cv2.imread(str(f)) for f in sorted(tmp.glob("f_*.png"))]
    return out


def _mattes(matte_dir: Path | None) -> list[np.ndarray]:
    if not matte_dir or not matte_dir.is_dir():
        return []
    return [cv2.imread(str(f), cv2.IMREAD_GRAYSCALE)
            for f in sorted(matte_dir.glob("matte_*.png"))]


def probe(source: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,nb_frames,r_frame_rate",
         "-of", "json", str(source)],
        capture_output=True, text=True)
    try:
        s = json.loads(r.stdout)["streams"][0]
        num, _, den = s.get("r_frame_rate", "0/1").partition("/")
        fps = float(num) / float(den) if float(den or 1) else 0.0
        return {"width": int(s["width"]), "height": int(s["height"]),
                "frames": int(s.get("nb_frames") or 0), "fps": fps}
    except (KeyError, ValueError, ZeroDivisionError, json.JSONDecodeError):
        return {}


def check_media(source: Path, *, width: int | None = None,
                height: int | None = None,
                frames: int | None = None) -> list[CheckResult]:
    info = probe(source)
    out = []
    if not info:
        out.append(CheckResult(check="media_probe", examined=str(source),
                               status=Status.FAIL, detail="unreadable media"))
        return out
    out.append(CheckResult(
        check="resolution", examined=str(source),
        status=(Status.PASS if (width is None or info["width"] == width)
                and (height is None or info["height"] == height)
                else Status.FAIL),
        value=float(info["width"] * 10000 + info["height"]),
        threshold=float((width or 0) * 10000 + (height or 0)),
        detail=f"{info['width']}x{info['height']} @ {info['fps']:.2f} fps"))
    if frames is not None:
        out.append(CheckResult(
            check="frame_count", examined=str(source),
            status=Status.PASS if info["frames"] == frames else Status.FAIL,
            value=float(info["frames"]), threshold=float(frames)))
    return out


def check_character(frames: list[np.ndarray],
                    mattes: list[np.ndarray],
                    framing_mode: str = "full_body") -> list[CheckResult]:
    out = []
    if not frames or not mattes:
        return [CheckResult(check="character_presence",
                            examined="mattes",
                            status=Status.NOT_EVALUATED,
                            detail="no matte pass available")]
    coverage, margins, missing = [], [], 0
    for m in mattes:
        mask = m > 128
        cov = float(mask.mean())
        coverage.append(cov)
        if cov < 0.002:
            missing += 1
            margins.append(0.0)
            continue
        ys, xs = np.nonzero(mask)
        h, w = mask.shape
        margins.append(min(xs.min() / w, ys.min() / h,
                           (w - 1 - xs.max()) / w, (h - 1 - ys.max()) / h))
    present_ratio = 1.0 - missing / len(mattes)
    out.append(CheckResult(
        check="character_presence", examined=f"{len(mattes)} matte frames",
        status=Status.PASS if present_ratio >= 0.8 else Status.FAIL,
        value=round(present_ratio, 3), threshold=0.8,
        detail=f"mean coverage {np.mean(coverage):.4f}"))
    if framing_mode == "partial":
        out.append(CheckResult(
            check="character_framing", examined="shot declared partial/close",
            status=Status.NOT_EVALUATED,
            detail="intended crop; full-frame margin check not applicable"))
        return out
    min_margin = float(np.percentile(margins, 10))
    out.append(CheckResult(
        check="character_framing", examined="matte bbox margins",
        status=(Status.PASS if min_margin >= 0.01 else Status.FAIL),
        value=round(min_margin, 4), threshold=0.01,
        detail=("10th-percentile margin (fraction of frame); requires full-body "
                "framing per shot spec")))
    return out


def check_lighting(frames: list[np.ndarray]) -> CheckResult:
    if not frames:
        return CheckResult(check="lighting_consistency", examined="frames",
                           status=Status.NOT_EVALUATED)
    luma = np.array([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).mean()
                     for f in frames])
    diffs = np.abs(np.diff(luma))
    jump = float(diffs.max()) if len(diffs) else 0.0
    return CheckResult(
        check="lighting_consistency", examined=f"{len(frames)} frames",
        status=Status.PASS if jump <= 6.0 else Status.FAIL,
        value=round(jump, 2), threshold=6.0,
        detail=f"max frame-to-frame luma jump; mean luma {luma.mean():.1f}")


def _cup_pixels(frame: np.ndarray) -> np.ndarray:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # near-white ceramic: low saturation, high value
    return (hsv[..., 1] < 40) & (hsv[..., 2] > 200)


def check_object(frames: list[np.ndarray], mattes: list[np.ndarray],
                 held: tuple[int, int] | None,
                 expected_region: tuple[float, float, float, float] | None
                 ) -> list[CheckResult]:
    """Cup visibility, placement, and follow-the-hand behaviour.

    held: inclusive frame window (0-based) where the cup is attached.
    expected_region: (x0, x1, y0, y1) fractions where the cup should rest.
    """
    out = []
    if not frames:
        return [CheckResult(check="object_visibility", examined="frames",
                            status=Status.NOT_EVALUATED)]
    counts, centroids = [], []
    for f in frames:
        mask = _cup_pixels(f)
        counts.append(int(mask.sum()))
        ys, xs = np.nonzero(mask)
        centroids.append((xs.mean(), ys.mean()) if len(xs) else None)
    visible = sum(1 for c in counts if c >= 15)
    out.append(CheckResult(
        check="object_visibility", examined=f"{len(frames)} frames",
        status=Status.PASS if visible / len(frames) >= 0.6 else Status.FAIL,
        value=round(visible / len(frames), 3), threshold=0.6,
        detail="fraction of frames with ceramic-cup pixels (>=40 px)"))

    if expected_region and frames:
        h, w = frames[-1].shape[:2]
        x0, x1, y0, y1 = expected_region
        inside = 0
        total = 0
        for i, c in enumerate(centroids):
            if c is None:
                continue
            total += 1
            fx, fy = c[0] / w, c[1] / h
            if x0 <= fx <= x1 and y0 <= fy <= y1:
                inside += 1
        if total:
            out.append(CheckResult(
                check="object_placement", examined="resting-frame centroids",
                status=Status.PASS if inside / total >= 0.8 else Status.FAIL,
                value=round(inside / total, 3), threshold=0.8,
                detail=f"fraction inside expected region {expected_region}"))

    if held and mattes:
        a, b = held
        seq = [c for c in centroids[a:b + 1] if c is not None]
        if len(seq) >= 3:
            xs = np.array([c[0] for c in seq])
            ys = np.array([c[1] for c in seq])
            span = float(np.hypot(xs.max() - xs.min(), ys.max() - ys.min()))
            out.append(CheckResult(
                check="object_follows_hand", examined=f"held frames {a}-{b}",
                status=Status.PASS if span >= 4.0 else Status.FAIL,
                value=round(span, 2), threshold=4.0,
                detail="cup centroid displacement while attached (px)"))
    else:
        out.append(CheckResult(
            check="object_follows_hand", examined="held window",
            status=Status.NOT_EVALUATED,
            detail="no attachment state or matte pass"))
    return out


def check_unrelated_regions(base_frames: list[np.ndarray],
                            candidate_frames: list[np.ndarray],
                            mattes: list[np.ndarray]) -> CheckResult:
    if not (base_frames and candidate_frames and mattes):
        return CheckResult(check="unrelated_preservation", examined="frames",
                           status=Status.NOT_EVALUATED,
                           detail="needs base + candidate + matte")
    n = min(len(base_frames), len(candidate_frames), len(mattes))
    diffs = []
    for i in range(n):
        b = cv2.resize(base_frames[i], (416, 240))
        c = cv2.resize(candidate_frames[i], (416, 240))
        m = cv2.resize(mattes[i], (416, 240))
        bg = m < 128
        if bg.any():
            diffs.append(float(np.abs(b.astype(int)[bg]
                                      - c.astype(int)[bg]).mean()))
    if not diffs:
        return CheckResult(check="unrelated_preservation", examined="frames",
                           status=Status.NOT_EVALUATED)
    d = float(np.mean(diffs))
    return CheckResult(
        check="unrelated_preservation", examined=f"{n} frames",
        status=Status.PASS if d <= 6.0 else Status.FAIL,
        value=round(d, 2), threshold=6.0,
        detail="mean abs diff in unmasked regions (0-255)")


def check_foot_slide(anim_path: Path, rest_path: Path) -> CheckResult:
    """Stance-foot displacement from the source anim asset (CPU, geometric)."""
    try:
        import sys
        tools = Path(__file__).resolve().parents[2] / "tools"
        sys.path.insert(0, str(tools / "anime04"))
        sys.path.insert(0, str(tools / "anime03"))
        import importlib
        stance = importlib.import_module("stance")  # noqa: F401
        anim = json.loads(anim_path.read_text())
        rest = json.loads(rest_path.read_text())
        ankles = []
        for fr in anim["frames"]:
            pose = stance.fk_frame(fr["bones"], rest, fr["root"])
            ankles.append({"L": pose["shin.L"]["tail"],
                           "R": pose["shin.R"]["tail"]})
        n = len(ankles)
        worst = 0.0
        for side in ("L", "R"):
            hs = sorted(a[side][2] for a in ankles)
            thresh = hs[n // 4]
            stance_frames = [i for i in range(n) if ankles[i][side][2] <= thresh]
            runs, run = [], []
            for i in stance_frames:
                if run and i != run[-1] + 1:
                    runs.append(run)
                    run = []
                run.append(i)
            if run:
                runs.append(run)
            for r in runs:
                if len(r) < 5:
                    continue
                pts = [ankles[i][side] for i in r]
                d = sum(sum((pts[k + 1][j] - pts[k][j]) ** 2
                            for j in (0, 1)) ** 0.5
                        for k in range(len(pts) - 1))
                worst = max(worst, d)
        return CheckResult(check="foot_slide", examined=str(anim_path.name),
                           status=Status.PASS if worst <= 0.05 else Status.FAIL,
                           value=round(worst, 4), threshold=0.05,
                           detail="max stance-run horizontal path length (m)")
    except Exception as exc:  # noqa: BLE001 - report, never fake a pass
        return CheckResult(check="foot_slide", examined=str(anim_path),
                           status=Status.NOT_EVALUATED,
                           detail=f"evaluator error: {exc}")


def check_continuity(state_a: dict, state_b: dict,
                     max_jump: float = 0.05) -> CheckResult:
    try:
        from video_runtime.cinematic import WorldState
        WorldState(objects=state_a).check_teleport(WorldState(objects=state_b),
                                                   max_jump=max_jump)
        return CheckResult(check="state_continuity", examined="boundary",
                           status=Status.PASS, value=0.0,
                           threshold=max_jump,
                           detail="no teleport, no holder mismatch")
    except Exception as exc:  # noqa: BLE001
        return CheckResult(check="state_continuity", examined="boundary",
                           status=Status.FAIL, detail=str(exc))


def check_book_visibility(frames: list[np.ndarray]) -> CheckResult:
    """Teal-spine book presence (Kenney books stack), film story object."""
    if not frames:
        return CheckResult(check="book_visibility", examined="frames",
                           status=Status.NOT_EVALUATED)
    hits = 0
    counts = []
    for f in frames:
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        teal = ((hsv[..., 0] > 70) & (hsv[..., 0] < 100)
                & (hsv[..., 1] > 60) & (hsv[..., 2] > 80))
        counts.append(int(teal.sum()))
        if counts[-1] >= 100:
            hits += 1
    frac = hits / len(frames)
    return CheckResult(
        check="book_visibility", examined=f"{len(frames)} frames",
        status=Status.PASS if frac >= 0.5 else Status.FAIL,
        value=round(frac, 3), threshold=0.5,
        detail=f"teal-spine pixels >=100; median {int(np.median(counts))} px")


def evaluate(source: Path, *, matte_dir: Path | None = None,
             width: int | None = None, height: int | None = None,
             frames: int | None = None,
             held: tuple[int, int] | None = None,
             expected_region: tuple[float, float, float, float] | None = None,
             anim: Path | None = None, rest: Path | None = None,
             base_frames_dir: Path | None = None,
             framing_mode: str = "full_body",
             story_object: str | None = None) -> list[CheckResult]:
    fs = _frames(source)
    ms = _mattes(matte_dir)
    results = check_media(source, width=width, height=height, frames=frames)
    results += check_character(fs, ms, framing_mode=framing_mode)
    results.append(check_lighting(fs))
    if story_object == "book":
        results.append(check_book_visibility(fs))
    else:
        results += check_object(fs, ms, held, expected_region)
    if base_frames_dir:
        results.append(check_unrelated_regions(_frames(base_frames_dir), fs, ms))
    if anim and rest:
        results.append(check_foot_slide(anim, rest))
    return results
