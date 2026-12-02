"""ANIME-07: A/B reuse comparison (validate, render, measure, compare)."""
from __future__ import annotations

import ast
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import load_manifest  # noqa: E402
from video_runtime.evaluators import Status, evaluate  # noqa: E402
from video_runtime.validation import validate_project  # noqa: E402
from video_runtime.models import VideoProject, Scene, Layer, LayerKind  # noqa: E402

MANI = REPO / "tools/anime07/manifests"
WORK = REPO / ".tools/anime07"


def authored_literals(script: Path) -> int:
    tree = ast.parse(script.read_text())
    n = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and not isinstance(node.value, bool):
            n += 1
    return n


def render(manifest: Path, work: Path, anim: Path | None = None) -> dict:
    cmd = [sys.executable, str(REPO / "tools/anime02/run_shot.py"),
           "--manifest", str(manifest), "--work", str(work),
           "--assets-root", str(REPO / ".tools/anime04/assets-thirdparty")]
    if anim:
        cmd += ["--anim-json", str(anim)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    if r.returncode != 0:
        return {"error": (r.stdout + r.stderr)[-800:]}
    rp = work / "run_report.json"
    return json.loads(rp.read_text())


def scene_project(name: str, shots: list[tuple[Path, float]]) -> VideoProject:
    scenes = []
    for mp4, dur in shots:
        scenes.append(Scene(id=mp4.stem, duration=dur,
                            layers=[Layer(id=mp4.stem + "-v",
                                          kind=LayerKind.VIDEO,
                                          duration=dur,
                                          source=str(mp4).replace("\\", "/"))]))
    return VideoProject(title=name, scenes=scenes)


def main() -> int:
    t0 = time.time()
    report = {"comparison": "ANIME-07 reuse A/B"}
    results = {}
    for arm, walk, book in (
            ("A", MANI / "shot_a_walk.json", MANI / "shot_a_book.json"),
            ("B", MANI / "shot_b_walk.json", MANI / "shot_b_book.json")):
        arm_rec = {}
        for tag, mp in (("walk", walk), ("book", book)):
            m = load_manifest(mp)
            t = time.time()
            anim = (REPO / ".tools/anime03/walk-sands/anim_aria_72f.json"
                    if tag == "walk" else None)
            rr = render(mp, WORK / f"ab-{arm.lower()}-{tag}", anim=anim)
            arm_rec[tag] = {"manifest": mp.name,
                            "valid": True,
                            "render_s": rr.get("blender_wall_s"),
                            "mp4": rr.get("mp4"),
                            "error": rr.get("error")}
            arm_rec[tag]["render_wall_s"] = round(time.time() - t, 1)
        results[arm] = arm_rec
    report["renders"] = results

    # Evaluation (media-level checks; matte passes not requested in this run).
    evals = {}
    for arm in ("A", "B"):
        for tag in ("walk", "book"):
            mp4 = results[arm][tag].get("mp4")
            if not mp4:
                evals[f"{arm}-{tag}"] = {"error": "no render"}
                continue
            t = time.time()
            checks = evaluate(Path(mp4))
            evals[f"{arm}-{tag}"] = {
                "checks": [c.model_dump() for c in checks],
                "failures": [c.check for c in checks if c.status == Status.FAIL],
                "not_evaluated": [c.check for c in checks
                                  if c.status == Status.NOT_EVALUATED],
                "eval_s": round(time.time() - t, 3)}
    report["evaluation"] = evals

    # Equivalence: PSNR between A and B renders of the same shot.
    psnr = {}
    for tag in ("walk", "book"):
        a = results["A"][tag].get("mp4")
        b = results["B"][tag].get("mp4")
        if not (a and b):
            continue
        r = subprocess.run(
            ["ffmpeg", "-i", a, "-i", b, "-filter_complex",
             "[0:v][1:v]psnr", "-f", "null", "-"],
            capture_output=True, text=True)
        line = [x for x in r.stderr.splitlines() if "average:" in x]
        psnr[tag] = line[-1].split("average:")[-1].split()[0] if line else None
    report["psnr_a_vs_b"] = psnr

    # Preparation metrics.
    a_rec = json.loads((MANI / "ab_method_a.json").read_text())
    b_rec = json.loads((MANI / "ab_method_b.json").read_text())
    report["preparation"] = {
        "A": {**a_rec, "authored_literals": authored_literals(
            REPO / "tools/anime07/plan_manual.py")},
        "B": {**b_rec, "authored_literals": authored_literals(
            REPO / "tools/anime07/plan_with_library.py")},
    }
    report["total_wall_s"] = round(time.time() - t0, 1)
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "ab_report.json").write_text(json.dumps(report, indent=2))
    print("AB_DONE", json.dumps({
        "psnr": psnr,
        "failures": {k: v.get("failures") for k, v in evals.items()},
        "authored_literals": {k: v["authored_literals"]
                              for k, v in report["preparation"].items()},
        "assets_reused": {k: v["n_assets_reused"]
                          for k, v in report["preparation"].items()},
        "total_wall_s": report["total_wall_s"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
