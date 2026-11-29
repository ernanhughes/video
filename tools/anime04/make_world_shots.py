"""ANIME-04: build cafe@v1 environment + W1..W5 shot manifests (validated)."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))

from video_runtime.cinematic import (  # noqa: E402
    ShotManifest,
    WorldState,
    load_manifest,
    save_manifest,
)

PROV = {"source": "Kenney Furniture Kit (CC0) via GitHub mirror + procedural fixtures",
        "license": "CC0-1.0 for Kenney assets; fixtures owned outright",
        "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "authors": "video ANIME-04",
        "notes": ("Kenney direct download requires session cookies; fetched from "
                  "github.com/Arcane-WD/MajorProject (CC0, textures verified by "
                  "byte-size match with GitHub listing). No redistribution.")}
FIX = {"source": "procedural fixture (owned)", "license": "owned outright"}

CUP_START = [-0.12, -0.302, 0.691]
BOOK_START = [0.24, -0.41, 0.691]
PLACE_B = [0.15, -0.302, 0.691]
BOOK_TOP = [0.38, -0.41, 0.691]


def prop(pid, **kw):
    d = {"id": pid, "version": "v1", "provenance": dict(PROV), "anchors": []}
    d.update(kw)
    return d


def props():
    return [
        prop("desk", kind="table", source_file="kenney/desk.glb", anchors=[
            {"id": "surface", "kind": "surface", "position": [0.367, 0.196, 0.384],
             "extent": [0.7, 0.35]},
            {"id": "spot-cup", "kind": "placement", "position": [0.35, 0.333, 0.384]},
            {"id": "spot-book", "kind": "placement", "position": [0.6, 0.25, 0.384]},
            {"id": "spot-b", "kind": "placement", "position": [0.5, 0.1, 0.384]}]),
        prop("chair", kind="chair", source_file="kenney/chairModernCushion.glb",
             anchors=[{"id": "sit", "kind": "sit", "position": [0.1, 0.1, 0.47],
                        "yaw": 1.57}]),
        prop("cup", kind="cup", fixture="fixture:cup", anchors=[
            {"id": "grasp", "kind": "grasp", "position": [0, 0, 0.095]}],
            provenance=dict(FIX, notes="procedural fallback fixture (labeled); no CC0 cup located")),
        prop("book", kind="book", source_file="kenney/books.glb", anchors=[
            {"id": "grasp", "kind": "grasp", "position": [0.075, 0.047, 0.104]}]),
        prop("wall", kind="wall", source_file="kenney/wall.glb"),
        prop("wall-window", kind="wall", source_file="kenney/wallWindow.glb"),
        prop("wall-door", kind="wall", source_file="kenney/wallDoorway.glb",
             anchors=[{"id": "hinge", "kind": "hinge", "position": [0.05, 0.0, 0.0],
                        "yaw": 0.0}]),
        prop("floor", kind="floor", fixture="fixture:floor"),
        prop("rug", kind="rug", source_file="kenney/rugSquare.glb"),
    ]


def env(lighting_preset="day-soft", sun=3.0, fill=120.0, world_color=(0.62, 0.68, 0.78)):
    inst = [
        {"instance_id": "floor-1", "prop_ref": "floor@v1", "position": [0, 0, 0]},
        {"instance_id": "rug-1", "prop_ref": "rug@v1", "position": [-0.45, -1.15, 0.002]},
        {"instance_id": "desk-1", "prop_ref": "desk@v1",
         "position": [-0.66, -0.95, 0], "scale": 1.8},
        {"instance_id": "chair-1", "prop_ref": "chair@v1",
         "position": [0.85, -0.9, 0], "yaw": 1.2},
        {"instance_id": "cup-1", "prop_ref": "cup@v1", "position": CUP_START},
        {"instance_id": "book-1", "prop_ref": "book@v1", "position": BOOK_START},
    ]
    for i, x in enumerate(range(-2, 3)):
        inst.append({"instance_id": f"winwall-{i}", "prop_ref": "wall-window@v1",
                     "position": [x - 0.5, 1.2, 0], "scale": 1.6})
    for i, y in enumerate([-1.5, -0.5, 0.5, 1.5]):
        inst.append({"instance_id": f"wall-l-{i}", "prop_ref": "wall@v1",
                     "position": [-2.5, y - 0.5, 0], "yaw": 1.5708, "scale": 1.6})
    inst.append({"instance_id": "door-1", "prop_ref": "wall-door@v1",
                 "position": [2.5, -0.5, 0], "yaw": -1.5708, "scale": 1.6})
    for i, y in enumerate([0.5, 1.5]):
        inst.append({"instance_id": f"wall-r-{i}", "prop_ref": "wall@v1",
                     "position": [2.5, y - 0.5, 0], "yaw": -1.5708, "scale": 1.6})
    inst.append({"instance_id": "wall-r-2", "prop_ref": "wall@v1",
                 "position": [2.5, -1.5, 0], "yaw": -1.5708, "scale": 1.6})
    return {"id": "cafe", "version": "v1", "units": "meters", "floor_z": 0.0,
            "bounds": [-3, -3, 3, 3], "instances": inst,
            "lighting": {"preset": lighting_preset, "sun_energy": sun,
                         "fill_energy": fill,
                         "world_color": list(world_color)},
            "provenance": dict(PROV)}


def state_resting():
    return {"objects": {
        "cup-1": {"holder": None, "surface": "desk-1", "position": list(CUP_START),
                  "env_ref": "cafe@v1"},
        "book-1": {"holder": None, "surface": "desk-1", "position": list(BOOK_START),
                   "env_ref": "cafe@v1"}}}


def base_manifest(name, scene_id, duration, frames, camera, character, motion,
                  appearance):
    tpl = load_manifest(REPO / "tools" / "anime03" / "manifests" / "shot_xsands-a.json")
    d = {"id": name, "scene_id": scene_id, "duration": duration,
         "character": character, "motion": motion, "appearance": appearance,
         "camera": camera,
         "lighting": {"preset": "day-soft", "sun_energy": 3.0,
                      "world_color": [0.62, 0.68, 0.78]},
         "output": {"engine": "EEVEE", "fps": 24.0, "frames": frames,
                    "height": 720, "samples": 16, "width": 1280},
         "environment_id": "cafe@v1",
         "metadata": {"programme": "ANIME-04"}}
    assert tpl.id  # template loads; fields rebuilt below
    return d


def main() -> int:
    outdir = REPO / "tools" / "anime04" / "manifests"
    outdir.mkdir(parents=True, exist_ok=True)
    char = load_manifest(REPO / "tools/anime02/manifests/shot_baseline.json").character
    char = char.model_dump()
    motion = {"id": "walk-sands", "version": "v1", "kind": "extracted-mediapipe",
              "duration": 3.0, "fps": 24.0, "source": "mediapipe:walk-sands-v1[0:72]",
              "target_skeleton": char["skeleton"], "loop": False,
              "root_motion": "traveling",
              "provenance": {"source": "ANIME-03", "license": "derived, CC BY 3.0 subject"}}
    appear = {"character_ref": "aria@v1", "costume": "casual",
              "visible_accessories": []}
    cam_wide = {"id": "camW-wide", "position": [0, -5.5, 2.2],
                "look_at": [0, 0, 0.8], "lens_mm": 35.0, "movement": "static",
                "movement_params": {}}
    cam_mid = {"id": "camM-mid", "position": [0.1, -3.8, 1.6],
               "look_at": [0, -0.35, 0.9], "lens_mm": 50.0, "movement": "static",
               "movement_params": {}}
    cam_close = {"id": "camC-close", "position": [1.0, -2.2, 1.7],
                 "look_at": [0.1, -0.45, 0.75], "lens_mm": 50.0,
                 "movement": "static", "movement_params": {}}
    cam_side = {"id": "camB-side", "position": [2.2, -0.6, 1.4],
                "look_at": [0, -0.4, 0.8], "lens_mm": 50.0, "movement": "static",
                "movement_params": {}}

    shots = []
    # W1: establishing — env + walk-through (existing motion asset).
    d = base_manifest("shot-w1-establish", "cafe-morning", 3.0, 72, cam_wide,
                      char, motion, appear)
    d["world"] = {"environment": env(), "props": props(),
                  "state": state_resting(), "attachments": [], "reach": None}
    d["metadata"].update({"experiment": "E01+E02", "animation": "walk-sands 72f",
                          "state_initial": state_resting()["objects"],
                          "state_final": state_resting()["objects"]})
    shots.append(("shot_w1_establish", d, ".tools/anime03/walk-sands/anim_aria_72f.json"))

    # W2: interaction — staged reach, attach cup f40, release f75 at spot-b.
    d = base_manifest("shot-w2-pickup", "cafe-morning", 4.0, 96, cam_mid,
                      char, None, appear)
    d["output"]["frames"] = 96
    grasp = [CUP_START[0], CUP_START[1], CUP_START[2] + 0.095]
    d["world"] = {
        "environment": env(), "props": props(), "state": state_resting(),
        "attachments": [{"prop_instance": "cup-1", "bone": "forearm.R",
                         "attach_frame": 40, "release_frame": 75,
                         "release_position": list(PLACE_B)}],
        "reach": {"arm": "R", "target": grasp, "start_frame": 16,
                  "hold_frame": 40, "return_frame": 90,
                  "root_override": [0.0, -0.02, 0.0],
                  "label": "STAGED-PROCEDURAL-REACH"}}
    s1, s2 = WorldState(**d["world"]["state"]), None
    s2 = s1.pickup("cup-1", by="aria").release("cup-1", "desk-1", PLACE_B)
    d["metadata"].update({"experiment": "E04+E05",
                          "state_initial": s1.model_dump()["objects"],
                          "state_final": s2.model_dump()["objects"]})
    shots.append(("shot_w2_pickup", d, None))

    # W3: close-up continuation — starts with S2 final state, release onto books.
    st_w3 = {"objects": {
        "cup-1": {"holder": None, "surface": "desk-1", "position": list(PLACE_B),
                  "env_ref": "cafe@v1"},
        "book-1": {"holder": None, "surface": "desk-1",
                   "position": list(BOOK_START), "env_ref": "cafe@v1"}}}
    d = base_manifest("shot-w3-release", "cafe-morning", 3.0, 72, cam_close,
                      char, None, appear)
    grasp3 = [PLACE_B[0], PLACE_B[1], PLACE_B[2] + 0.095]
    d["world"] = {
        "environment": env(), "props": props(), "state": copy.deepcopy(st_w3),
        "attachments": [{"prop_instance": "cup-1", "bone": "forearm.R",
                         "attach_frame": 10, "release_frame": 45,
                         "release_position": list(BOOK_TOP)}],
        "reach": {"arm": "R", "target": grasp3, "start_frame": 8,
                  "hold_frame": 25, "return_frame": 65,
                  "root_override": [0.15, 0.0, 0.0],
                  "label": "STAGED-PROCEDURAL-REACH"}}
    a, b = WorldState(**st_w3), None
    b = a.pickup("cup-1", by="aria").release("cup-1", "book-1", BOOK_TOP)
    d["metadata"].update({"experiment": "E07-closeup",
                          "state_initial": a.model_dump()["objects"],
                          "state_final": b.model_dump()["objects"]})
    shots.append(("shot_w3_release", d, None))

    # W4: book variant — same structure, book attaches, camB.
    d = base_manifest("shot-w4-book", "cafe-morning", 4.0, 96, cam_side,
                      char, None, appear)
    d["output"]["frames"] = 96
    grasp4 = [BOOK_START[0], BOOK_START[1], BOOK_START[2] + 0.104]
    d["world"] = {
        "environment": env(), "props": props(), "state": state_resting(),
        "attachments": [{"prop_instance": "book-1", "bone": "forearm.R",
                         "attach_frame": 40, "release_frame": 75,
                         "release_position": [0.1, -0.3, 0.691]}],
        "reach": {"arm": "R", "target": grasp4, "start_frame": 16,
                  "hold_frame": 40, "return_frame": 90,
                  "root_override": [0.3, 0.0, 0.0],
                  "label": "STAGED-PROCEDURAL-REACH"}}
    shots.append(("shot_w4_book", d, None))

    # W5: dusk lighting variant of W2 (environment/lighting independence).
    d = copy.deepcopy(dict(shots[1][1]))
    d["id"] = "shot-w5-dusk"
    d["world"]["environment"] = env(lighting_preset="street-dusk", sun=1.2,
                                    fill=40.0,
                                    world_color=(0.30, 0.28, 0.42))
    d["metadata"] = {"programme": "ANIME-04", "experiment": "E06-dusk",
                     "state_initial": state_resting()["objects"],
                     "state_final": d["metadata"]["state_final"] if isinstance(
                         d["metadata"].get("state_final"), dict)
                     else state_resting()["objects"]}
    shots.append(("shot_w5_dusk", d, None))

    for name, d, anim in shots:
        m = ShotManifest.model_validate(d)
        save_manifest(m, outdir / f"{name}.json")
        print(name, "OK", m.output.frames, "world=",
              m.world.environment.ref if m.world else None,
              "anim=" if anim is None else anim)

    # E07 deterministic continuity: W1.end -> W2.start -> W2.end -> W3.start.
    finals = {}
    for name, d, _ in shots:
        finals[name] = (d["metadata"].get("state_initial"),
                        d["metadata"].get("state_final"))
    chains = [("shot_w1_establish", "shot_w2_pickup"),
              ("shot_w2_pickup", "shot_w3_release")]
    by_name = {n: (i, f) for n, i, f in
               [(n, d["metadata"].get("state_initial"),
                 d["metadata"].get("state_final")) for n, d, _ in shots]}
    for a, b in chains:
        prev_final = WorldState(objects=by_name[a][1])
        next_init = WorldState(objects=by_name[b][0])
        prev_final.check_teleport(next_init)
        ha = {o: s.get("holder") for o, s in prev_final.objects.items()}
        hb = {o: s.get("holder") for o, s in next_init.objects.items()}
        assert ha == hb, f"holder mismatch {a}->{b}: {ha} vs {hb}"
        print(f"CONTINUITY {a} -> {b} OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
