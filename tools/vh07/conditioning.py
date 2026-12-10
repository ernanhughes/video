"""VH-07 WP-F: deterministic conditioning passes from Level-0 panels.

Panels are known geometry (flat colors, programmed positions), so edges,
masks and layout passes are EXACT ground truth — no estimation. Each
artifact carries shot id, frame/panel index, resolution, coordinate system,
digest, producing capability and provenance. Anything not computable this
way is listed as unsupported, never fabricated.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
LEVEL0 = REPO / "productions" / "awakening-v1" / "level0"


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_for_panel(panel: Path, outdir: Path, shot_id: str) -> dict:
    image = cv2.imread(str(panel), cv2.IMREAD_COLOR)
    if image is None:
        raise SystemExit(f"cannot read {panel}")
    height, width = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    artifacts = {}
    edge = cv2.Canny(gray, 80, 200)
    edge_path = outdir / f"{shot_id}-edge.png"
    cv2.imwrite(str(edge_path), edge)
    artifacts["edge_map"] = {"path": str(edge_path.relative_to(REPO)),
                             "digest": _digest(edge_path)}

    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    dark_bg = cv2.inRange(hsv, (0, 0, 0), (180, 255, 40))
    bg_path = outdir / f"{shot_id}-mask-background.png"
    cv2.imwrite(str(bg_path), dark_bg)
    artifacts["mask_background"] = {"path": str(bg_path.relative_to(REPO)),
                                    "digest": _digest(bg_path)}

    b, g, r = image[:, :, 0].astype(int), image[:, :, 1].astype(int), image[:, :, 2].astype(int)
    figure = (((abs(g - 106) < 40) & (abs(b - 26) < 40) & (r < 90)) |
              ((abs(g - 47) < 40) & (abs(b - 26) < 40) & (r < 90))).astype(np.uint8) * 255
    fig_path = outdir / f"{shot_id}-mask-figures.png"
    cv2.imwrite(str(fig_path), figure)
    artifacts["mask_figures"] = {"path": str(fig_path.relative_to(REPO)),
                                 "digest": _digest(fig_path)}

    term = (((b > 100) & (g > 150) & (r > 150)) |
            ((b > 150) & (g > 200) & (r > 200))).astype(np.uint8) * 255
    term_path = outdir / f"{shot_id}-mask-terminal-bright.png"
    cv2.imwrite(str(term_path), term)
    artifacts["mask_terminal_bright"] = {"path": str(term_path.relative_to(REPO)),
                                         "digest": _digest(term_path)}

    manifest = {
        "shot_id": shot_id, "panel_index": 0,
        "resolution": [width, height], "coordinate_system": "pixels-top-left",
        "producing_capability": "deterministic-pil-panels",
        "provenance": "tools/vh07/conditioning.py from level-0 panels",
        "unsupported": ["depth_map (no 3D geometry in storyboard panels)",
                        "surface_normals", "motion_vectors",
                        "protected_component_mask (no components in L0)"],
        "artifacts": artifacts,
    }
    manifest_path = outdir / f"{shot_id}-conditioning.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    manifest["manifest_digest"] = _digest(manifest_path)
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default=str(LEVEL0 / "assets"))
    ap.add_argument("--out", default=str(LEVEL0 / "conditioning"))
    args = ap.parse_args()

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    assets = sorted(Path(args.assets).glob("s?.png"))
    if not assets:
        raise SystemExit(f"no panels in {args.assets}")
    package = {"version": "v0.1", "coordinate_system": "pixels-top-left",
               "shots": {}}
    for panel in assets:
        shot_id = panel.stem
        manifest = build_for_panel(panel, outdir, shot_id)
        package["shots"][shot_id] = manifest
        print(f"{shot_id}: edge+3 masks, manifest {manifest['manifest_digest'][:12]}")
    (outdir / "package.json").write_text(json.dumps(package, indent=2), encoding="utf-8")
    print(f"wrote {len(assets)} conditioning manifests to {outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
