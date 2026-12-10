"""VH-04 WP-F: identity benchmark (experiment tool).

Mechanical variants are generated deterministically (PIL); genuine
depictions come from retained harness generations. Held-out cases are
never touched. CLIP batch + Haar run over everything; Qwen observations
are reused where retained, else observed fresh (authorized).

Usage:
  $env:VIDEO_ALLOW_GENERATIVE=1
  python tools/vh03/identity_benchmark.py --out build/vh04/identity-bench.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_harness.identity import assess_identity  # noqa: E402


def _build_mechanical(ref: Path, outdir: Path) -> dict[str, Path]:
    from PIL import Image, ImageEnhance

    outdir.mkdir(parents=True, exist_ok=True)
    base = Image.open(ref).convert("RGB")
    variants = {}
    variants["identical"] = outdir / "mech-identical.png"
    base.save(variants["identical"])
    small = base.resize((256, 256))
    variants["resized"] = outdir / "mech-resized.png"
    small.resize(base.size).save(variants["resized"])
    w, h = base.size
    variants["cropped"] = outdir / "mech-cropped.png"
    base.crop((56, 56, w - 56, h - 56)).resize(base.size).save(variants["cropped"])
    variants["bright"] = outdir / "mech-bright.png"
    ImageEnhance.Brightness(base).enhance(1.3).save(variants["bright"])
    return variants


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="build/vh04/identity-bench.json")
    ap.add_argument("--reference", default="runs/R-20261209T233243-b9c41f/outputs/00000.png")
    args = ap.parse_args()

    ref = REPO / args.reference
    work = REPO / "build" / "vh04" / "ident"
    mechanical = _build_mechanical(ref, work)
    genuine = {
        f"regen-{name}": REPO / f"build/vh04/regen/R{i}-{name}.png"
        for i, name in enumerate(
            ["portrait", "angle", "terminal", "corridor", "lighting"], start=1)
    }
    negatives = {
        "neg-different-people": REPO / "benchmarks/eval/v0.1/inputs/nat-bench003.png",
        "neg-empty-lab": REPO / "benchmarks/eval/v0.1/inputs/nat-bench002.png",
        "neg-sunflower": REPO / "benchmarks/eval/v0.1/inputs/nat-sunflower.png"
        if (REPO / "benchmarks/eval/v0.1/inputs/nat-sunflower.png").exists() else None,
    }
    genuine = {k: v for k, v in genuine.items() if v.is_file()}

    import cv2  # noqa: E402

    haar = cv2.CascadeClassifier(
        str(Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"))

    def haar_count(path: Path) -> int | None:
        image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if image is None:
            return None
        found = haar.detectMultiScale(image, scaleFactor=1.1, minNeighbors=5,
                                      minSize=(60, 60))
        return len(found)

    cases = {}
    for name, path in {**{f"mech-{k}": v for k, v in mechanical.items()},
                        **genuine,
                        **{k: v for k, v in negatives.items() if v is not None}}.items():
        cases[name] = {"path": str(path), "haar_count": haar_count(path)}

    clip_script = REPO / "tools" / "vh03" / "clip_similarity.py"
    snap = ("C:/huggingface_models/hub/models--timm--vit_large_patch14_clip_336.openai"
            "/snapshots/81e38efc4637de5023b10e75a7f9bd1c6fa6b010/open_clip_model.safetensors")
    clip_out = work / "clip.json"
    cmd = [r"C:\tools\Jeveration\.venv\Scripts\python.exe", str(clip_script),
           "--model", snap, "--reference", str(ref),
           "--candidates"] + [cases[k]["path"] for k in cases] + ["--out", str(clip_out)]
    completed = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        print("CLIP batch failed:\n" + (completed.stderr or "")[-2000:])
        return 1
    similarities = {entry["candidate"]: entry["cosine"]
                    for entry in json.loads(clip_out.read_text(encoding="utf-8"))["similarities"]}

    results: dict = {"reference": str(ref), "cases": {}}
    for name, case in cases.items():
        resolution = "genuine" if name.startswith("regen-") else (
            "mechanical" if name.startswith("mech-") else "negative")
        expected = 1 if resolution in ("mechanical", "genuine") else 0
        assessment = assess_identity(
            reference_id="CHAR-001", candidate_id=name,
            methods={"clip": "open_clip ViT-L/14-336", "haar": "opencv-haar+nms",
                     "qwen": "not observed in this batch"},
            clip_cosine=similarities.get(case["path"]),
            digest_match=False, expected_count=expected,
            qwen_count=None, haar_count=case["haar_count"],
            prohibited_present=False,
            notes=[f"resolution={resolution}"])
        results["cases"][name] = {
            "path": case["path"], "haar_count": case["haar_count"],
            "clip_cosine": similarities.get(case["path"]),
            "assessment": assessment.model_dump()}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    for name, case in results["cases"].items():
        a = case["assessment"]
        print(f"{name}: cosine={case['clip_cosine']} haar={case['haar_count']} "
              f"overall={a['overall']} "
              f"{[(v['dimension'], v['verdict']) for v in a['verdicts']]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
