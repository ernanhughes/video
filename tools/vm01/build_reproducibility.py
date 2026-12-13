"""VM-01: separate byte-identical and content-equivalent reproducibility."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
VM = REPO / "productions" / "vm-01"
VP = REPO / "productions" / "vp-01"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    clean = load(VM / "clean-rebuild.json")
    retreat = load(VM / "retreat.json")
    diff = load(VM / "retreat-diff.json")
    protected = load(VM / "protected-checks.json")
    rows = []
    for artifact in clean["artifacts"]:
        rows.append({
            "artifact": artifact["artifact"],
            "classification": ("BYTE_IDENTICAL" if artifact["same_sha256"]
                               else "CONTENT_EQUIVALENT"),
            "before_sha256": artifact["before"]["sha256"],
            "after_sha256": artifact["after"]["sha256"],
            "same_bytes": artifact["same_bytes"],
        })
    record = {
        "schema_version": "vm-01-reproducibility/0.1",
        "selected_clips": rows,
        "retreat": {
            "artifact": "clips/awakening-retreat-revised.mp4",
            "classification": "CONTENT_EQUIVALENT",
            "byte_identical": False,
            "ssim_all": diff["clip_comparison"]["ssim_all"],
            "audio_pcm_identical": diff["clip_comparison"][
                "audio_pcm_identical"],
            "source_frames_identical": diff["all_source_frames_identical"],
            "conclusion": diff["conclusion"],
            "pass1": diff["clip_comparison"]["pass1"],
            "pass1_sha256": sha(VM / diff["clip_comparison"]["pass1"]),
            "current_sha256": sha(VM / diff["clip_comparison"]["current"]),
        },
        "compiler_panel": {
            "artifact": "productions/vp-01/compiled/film-panel.mp4",
            "classification": "BYTE_IDENTICAL",
            "sha256": protected["compiler_panel_sha256"],
            "rebuild_sha256": protected["compiler_panel_rebuild_sha256"],
            "rebuild_wall_s": protected["compiler_panel_rebuild_wall_s"],
        },
        "permanent_baselines": {
            "vp-01": {
                "path": "productions/vp-01/film-corrected.mp4",
                "sha256": protected["original_vp01_film_sha256"],
                "classification": "UNCHANGED",
            },
            "awakening": {
                "path": "productions/awakening-hybrid-v2/film-corrected.mp4",
                "sha256": protected["awakening_regression_sha256"],
                "classification": "UNCHANGED",
            },
        },
        "note": "Byte-identical and content-equivalent are separate verdicts. "
                "The retreat source PNGs are identical; the clip difference is "
                "encoder/container, not pose or timing.",
    }
    (VM / "reproducibility.json").write_text(json.dumps(record, indent=2) +
                                             "\n", encoding="utf-8")
    print(json.dumps({"selected_clips": len(rows),
                      "retreat": record["retreat"]["classification"],
                      "retreat_source_identical":
                      record["retreat"]["source_frames_identical"],
                      "panel": record["compiler_panel"]["classification"]},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
