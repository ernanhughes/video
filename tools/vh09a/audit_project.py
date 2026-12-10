"""Audit a compiled production: what layers actually exist and move."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def audit(project_path: Path) -> dict:
    project = json.loads(project_path.read_text(encoding="utf-8"))
    scenes = []
    for scene in project["scenes"]:
        layers = scene["layers"]
        scenes.append({
            "id": scene["id"],
            "duration_s": scene["duration"],
            "layers": len(layers),
            "image_layers": sum(1 for l in layers if l["kind"] == "image"),
            "text_layers": sum(1 for l in layers if l["kind"] == "text"),
            "audio_layers": sum(1 for l in layers if l["kind"] == "audio"),
            "character_layers": sum(1 for l in layers
                                   if l["kind"] == "image" and "-char-" in l["id"]),
            "prop_layers": sum(1 for l in layers
                               if l["kind"] == "image" and "-prop-" in l["id"]),
            "animated_layers": sum(1 for l in layers if l["animations"]),
            "x_animations": sum(1 for l in layers for a in l["animations"]
                                if a["property"] == "x"),
            "captions": [l["text"] for l in layers if l["kind"] == "text"],
        })
    return {"project": str(project_path), "scenes": scenes,
            "total_scenes": len(scenes)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    report = audit(Path(args.project))
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n",
                              encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
