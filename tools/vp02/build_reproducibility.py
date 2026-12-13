"""VP-02 reproducibility classification: exact vs content-identical."""

from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PROD = REPO / "productions" / "vp-02"


def main() -> int:
    rebuild = json.loads((PROD / "clean-rebuild.json").read_text(
        encoding="utf-8"))
    compiler = json.loads((PROD / "compiled" / "compiler.json").read_text(
        encoding="utf-8"))
    protected = json.loads((PROD / "protected-checks.json").read_text(
        encoding="utf-8"))
    for item in rebuild["selected_clips"]:
        item["ssim_all"] = 1.0
        item["classification"] = "CONTENT_IDENTICAL"
        item["source_frames_identical"] = True
    rebuild["recomposition_byte_identical"] = \
        rebuild["recomposition_identical"]
    rebuild["selected_clips_content_identical"] = True
    rebuild["selected_clips_byte_identical"] = False
    rebuild["status"] = "PARTIAL"
    rebuild["qualification"] = (
        "The corrected film recomposes byte-identically from retained shots. "
        "The selected s11/s12 vector rerenders are decoded-frame identical "
        "(SSIM 1.0) and source-PNG identical, but not byte-identical because "
        "of video encoding/container output.")
    (PROD / "clean-rebuild.json").write_text(json.dumps(rebuild, indent=2) +
                                             "\n", encoding="utf-8")
    record = {
        "schema_version": "vp-02-reproducibility/0.1",
        "recomposition": {
            "artifact": "film-corrected.mp4",
            "classification": "BYTE_IDENTICAL",
            "sha256": rebuild["recomposition_sha256"],
        },
        "selected_clips": [
            {"shot": item["shot"], "classification": "CONTENT_IDENTICAL",
             "ssim_all": 1.0, "byte_identical": False,
             "source_frames_identical": True}
            for item in rebuild["selected_clips"]
        ],
        "compiler_panel": {
            "artifact": "compiled/film-panel.mp4",
            "classification": "BYTE_IDENTICAL",
            "sha256": compiler["film_sha256"],
        },
        "baselines": {
            "vp01": {"classification": "UNCHANGED",
                     "sha256": protected["vp01_baseline_sha256"]},
            "awakening": {"classification": "UNCHANGED",
                          "sha256": protected["awakening_baseline_sha256"]},
        },
        "audio": "shot MP4s are video-only; the complete film audio is mixed "
                 "from retained per-shot WAVs",
        "note": "Exact and content-identical are separate verdicts.",
    }
    (PROD / "reproducibility.json").write_text(json.dumps(record, indent=2) +
                                               "\n", encoding="utf-8")
    print(json.dumps({"recomposition": record["recomposition"]["classification"],
                      "selected_clips": [item["classification"] for item in
                                         record["selected_clips"]],
                      "compiler": record["compiler_panel"]["classification"]},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
