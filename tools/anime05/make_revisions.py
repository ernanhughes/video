"""ANIME-05: build B-arm held-out revision manifests R1-R7 (validated)."""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import ShotManifest, load_manifest, save_manifest  # noqa: E402

OUT = REPO / "tools" / "anime05" / "manifests"
B1 = {s: json.loads((REPO / "tools/anime05/manifests" / f"shot_b1_{s}.json").read_text())
      for s in ("w1", "w2", "w3")}


def put(name, d):
    m = ShotManifest.model_validate(d)
    save_manifest(m, OUT / f"{name}.json")
    print(name, "OK", m.output.frames, "f")
    return m


def main() -> int:
    # R1: winter coat (same shots, winter costume + scarf).
    for s in ("w1", "w2", "w3"):
        d = copy.deepcopy(B1[s])
        d["id"] = f"shot-b1r1-{s}"
        d["appearance"] = {"character_ref": "aria@v1", "costume": "winter",
                           "visible_accessories": ["scarf"]}
        d["metadata"] = {"programme": "ANIME-05", "experiment": "R1-winter"}
        put(f"shot_b1r1_{s}", d)
    # R2: push-in camera (all three shots).
    for s in ("w1", "w2", "w3"):
        d = copy.deepcopy(B1[s])
        d["id"] = f"shot-b1r2-{s}"
        d["camera"] = {"id": "camR2-pushin", "position": [0, -7.0, 1.8],
                       "look_at": [0, -0.2, 0.9], "lens_mm": 50.0,
                       "movement": "push_in",
                       "movement_params": {"factor": 0.8}}
        d["metadata"] = {"programme": "ANIME-05", "experiment": "R2-pushin"}
        put(f"shot_b1r2_{s}", d)
    # R3: movement -20% speed. Walk shots: resampled anim asset. Staged
    # interaction shots: all timing fields (reach/attach/release) x1.25.
    anim = "anim_aria_90f.json"
    d = copy.deepcopy(B1["w1"])
    d["id"] = "shot-b1r3-w1"
    d["duration"] = 3.75
    d["output"]["frames"] = 90
    d["metadata"] = {"programme": "ANIME-05", "experiment": "R3-slow",
                     "anim_asset": anim}
    put("shot_b1r3_w1", d)
    for s, nfr, dur in (("w2", 120, 5.0), ("w3", 90, 3.75)):
        d = copy.deepcopy(B1[s])
        d["id"] = f"shot-b1r3-{s}"
        d["duration"] = dur
        d["output"]["frames"] = nfr
        r = d["world"]["reach"]
        for k in ("start_frame", "hold_frame", "return_frame"):
            r[k] = round(r[k] * 1.25)
        for a in d["world"]["attachments"]:
            a["attach_frame"] = round(a["attach_frame"] * 1.25)
            if a.get("release_frame") is not None:
                a["release_frame"] = round(a["release_frame"] * 1.25)
        d["metadata"] = {"programme": "ANIME-05", "experiment": "R3-slow"}
        put(f"shot_b1r3_{s}", d)
    # R4: cup -> book on the warm base (W4 structure, B1 lighting).
    w4 = json.loads((REPO / "tools/anime04/manifests/shot_w4_book.json").read_text())
    d = copy.deepcopy(w4)
    d["id"] = "shot-b1r4-book"
    d["world"]["environment"]["lighting"] = {
        "preset": "warm-day", "sun_energy": 3.5, "fill_energy": 150.0,
        "world_color": [0.70, 0.68, 0.72]}
    d["metadata"] = {"programme": "ANIME-05", "experiment": "R4-book"}
    put("shot_b1r4_book", d)
    # R5: dusk = existing W5 (reference, no new manifest).
    # R6: same walk in the neutral ground-plane environment.
    base = json.loads((REPO / "tools/anime02/manifests/shot_baseline.json").read_text())
    base["id"] = "shot-b1r6-neutral"
    base["scene_id"] = "neutral-walk"
    base["duration"] = 3.0
    base["output"]["frames"] = 72
    base["environment_id"] = "ground-plane-neutral@v1"
    base["metadata"] = {"programme": "ANIME-05", "experiment": "R6-new-env"}
    put("shot_b1r6_neutral", base)
    # R7 (unseen): rug color -> deep blue via instance material override.
    d = copy.deepcopy(B1["w1"])
    d["id"] = "shot-b1r7-bluerug"
    for inst in d["world"]["environment"]["instances"]:
        if inst["instance_id"] == "rug-1":
            inst["flat_color"] = [0.2, 0.3, 0.9]
    d["metadata"] = {"programme": "ANIME-05", "experiment": "R7-unseen-bluerug"}
    put("shot_b1r7_bluerug", d)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
