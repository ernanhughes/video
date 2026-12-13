"""VS-08S synthesis evidence: S2 environment integration probe and S4 rejection."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "awakening-synthesis-v1"
CAND = PROD / "candidates"
ASSETS = PROD / "assets"
H4 = REPO / "productions" / "awakening-hybrid-v1"
FPS = 30
SIZES = [3.0, 4.0, 4.0, 8.0, 3.0, 4.0, 4.0]
sys.path.insert(0, str(REPO / "tools" / "vs06"))
sys.path.insert(0, str(REPO / "tools" / "vs07"))
import build_film as bf  # noqa: E402
import build_hybrid as bh  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    for directory in (CAND, ASSETS / "generated", PROD / "reports", PROD / "receipts"):
        directory.mkdir(parents=True, exist_ok=True)
    generated = ASSETS / "generated"
    s2 = Image.open(generated / "s2-depth-lab.png").convert("RGB")
    s4 = Image.open(generated / "s4-anime-keyframe.png").convert("RGB")
    # Retain actual receipts.
    for run in ("R-20261213T163433-534fce", "R-20261213T163922-ebf034"):
        src = REPO / "runs" / run / "receipt.json"
        if src.exists():
            shutil.copy2(src, PROD / "receipts" / f"{run}.json")
    # S2: vector actors over generated 512 environment, stretched to 2560.
    bg = s2.resize((2560, 1440), Image.LANCZOS)
    blank = Image.new("L", (2560, 1440), 0)
    maya = bf.load_actor("maya")
    theo = bf.load_actor("theo")
    _, _, terminals, _, dialogue, _h4bg, _h4mask = bh.load_all()
    frames = PROD / "build" / "s2-s1"
    frames.mkdir(parents=True, exist_ok=True)
    for index in range(int(3.0 * FPS)):
        bh.render_frame(index / FPS, "s1", maya, theo, terminals, bg, blank,
                        dialogue).save(frames / f"frame_{index + 1:04d}.png")
    out = CAND / "s2-generated-s1"
    out.mkdir(parents=True, exist_ok=True)
    bh.encode_frames(frames, out / "silent.mp4", int(3.0 * FPS))
    subprocess.run(["ffmpeg", "-y", "-i", str(out / "silent.mp4"), "-i",
                    str(H4 / "assets" / "audio" / "scene-1-mix.wav"), "-t", "3",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a",
                    "aac", str(out / "film.mp4")], check=True,
                   capture_output=True)
    (out / "silent.mp4").unlink()
    shutil.rmtree(frames)
    # S4: generated 512 keyframe compared with the deterministic keyframe.
    h4 = Image.open(ASSETS / "conditioning" / "h4-keyframe-512.png").convert("RGB")
    pair = Image.new("RGB", (2 * 540, 580), (15, 20, 27))
    pair.paste(h4.resize((512, 512), Image.LANCZOS), (14, 40))
    pair.paste(s4.resize((512, 512), Image.LANCZOS), (554, 40))
    draw = ImageDraw.Draw(pair)
    font = ImageFont.truetype("arial.ttf", 16)
    draw.text((14, 12), "Deterministic 512 keyframe", fill=(230, 236, 242),
              font=font)
    draw.text((554, 12), "Jeveration anime probe (rejected)",
              fill=(230, 236, 242), font=font)
    pair.save(PROD / "reports" / "s4-keyframe-comparison.png")
    # S2 composite still vs deterministic H4 s1.
    subprocess.run(["ffmpeg", "-y", "-ss", "0.5", "-i", str(out / "film.mp4"),
                    "-frames:v", "1", str(PROD / "reports" / "s2-integrated.png"),
                    "-loglevel", "error"], check=True)
    subprocess.run(["ffmpeg", "-y", "-ss", "0.5", "-i", str(H4 / "film.mp4"),
                    "-frames:v", "1", str(PROD / "reports" / "s2-deterministic.png"),
                    "-loglevel", "error"], check=True)
    a = Image.open(PROD / "reports" / "s2-deterministic.png").convert("RGB")
    b = Image.open(PROD / "reports" / "s2-integrated.png").convert("RGB")
    pair2 = Image.new("RGB", (2 * 640, 390), (15, 20, 27))
    pair2.paste(a.resize((620, 349)), (10, 30))
    pair2.paste(b.resize((620, 349)), (650, 30))
    d2 = ImageDraw.Draw(pair2)
    d2.text((10, 8), "Deterministic H4", fill=(230, 236, 242), font=font)
    d2.text((650, 8), "Generated S2 + vector actors (rejected)",
            fill=(230, 236, 242), font=font)
    pair2.save(PROD / "reports" / "s2-integration-comparison.png")
    report = {
        "schema_version": "vs-08s-synthesis/0.1",
        "s0": {"path": "../awakening-hybrid-v2/film-corrected.mp4",
               "sha256": sha(REPO / "productions" / "awakening-hybrid-v2" /
                             "film-corrected.mp4")},
        "s2": {
            "raw": "assets/generated/s2-depth-lab.png",
            "raw_sha256": sha(generated / "s2-depth-lab.png"),
            "resolution": [512, 512],
            "conditioning": "Blender depth 512 + caption",
            "integrated_shot": "candidates/s2-generated-s1/film.mp4",
            "integrated_sha256": sha(out / "film.mp4"),
            "status": "REJECTED",
            "reasons": ["doorway is closed; Theo entrance correspondence lost",
                        "terminal geometry is generic; no text/anchors",
                        "512 source is soft at 1280 and cannot support native close-ups",
                        "no geometry-backed depth for the altered image"],
        },
        "s4": {
            "raw": "assets/generated/s4-anime-keyframe.png",
            "raw_sha256": sha(generated / "s4-anime-keyframe.png"),
            "resolution": [512, 512],
            "status": "REJECTED",
            "reasons": ["Maya identity/hair/face changed",
                        "Theo is cropped/missing; actor count not preserved",
                        "terminal text destroyed",
                        "composition and native framing not preserved",
                        "not temporally reused; keyframe probe only"],
        },
        "receipts": [str(p.relative_to(PROD)) for p in
                     sorted((PROD / "receipts").glob("*.json"))],
        "selected_production": "S0 deterministic corrected film; no synthesized "
                               "asset qualified",
    }
    (PROD / "synthesis.json").write_text(json.dumps(report, indent=2) + "\n",
                                         encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
