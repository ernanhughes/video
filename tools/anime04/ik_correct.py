"""ANIME-04 E03: bounded foot-contact correction using Blender's IK solver.

No custom IK math. FK animation is posed, IK constraints pin stance feet to
plant points, the result is baked to visual keyframes, constraints are cleared
by the bake, and corrected quaternions are exported as a DERIVED asset (source
motion is never modified).

Usage (inside Blender):
  blender --background --python-exit-code 1 --python tools/anime04/ik_correct.py -- \
      --anim <aria_anim> --rest <aria_rest> --stance <stance_prefix> \
      --out <corrected_anim> [--pole-angle 0.0]
"""

import argparse
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "anime02"))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "anime03"))
import puppet  # noqa: E402


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--anim", required=True)
    ap.add_argument("--rest", required=True)
    ap.add_argument("--stance", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pole-angle", type=float, default=0.0)
    args = ap.parse_args(argv)

    anim = load_json(args.anim)
    stance = {}
    for side in ("L", "R"):
        stance[side] = load_json(args.stance + f".{side}.json")
    n = len(anim["frames"])

    puppet.clear_scene()
    arm = puppet.build_armature(
        ["root", "hips", "spine", "head", "upper_arm.L", "forearm.L",
         "upper_arm.R", "forearm.R", "thigh.L", "shin.L", "thigh.R",
         "shin.R"])
    puppet.apply_animation_asset(arm, anim)

    # Foot target empties: plant during stance, FK track during swing.
    targets = {}
    for side in ("L", "R"):
        st = stance[side]
        in_stance = [False] * n
        plant_of = {}
        for (a, b), plant in zip(st["intervals"], st["plants"]):
            for f in range(a, b + 1):
                in_stance[f] = True
                plant_of[f] = plant
        emp = bpy.data.objects.new(f"IKFoot.{side}", None)
        bpy.context.scene.collection.objects.link(emp)
        emp.empty_display_type = "SPHERE"
        for f in range(n):
            bpy.context.scene.frame_set(f)
            if in_stance[f]:
                emp.location = plant_of[f]
            else:
                emp.location = st["ankle_path"][f]
            emp.keyframe_insert(data_path="location", frame=f + 1)
        targets[side] = emp

    # Knee poles in front of the knees (Aria faces -Y).
    for side in ("L", "R"):
        knee = arm.data.bones[f"thigh.{side}"].tail_local
        pole = bpy.data.objects.new(f"IKPole.{side}", None)
        bpy.context.scene.collection.objects.link(pole)
        pole.location = (knee[0], knee[1] - 0.6, knee[2])
        con = arm.pose.bones[f"shin.{side}"].constraints.new("IK")
        con.target = targets[side]
        con.chain_count = 2
        con.pole_target = pole
        con.pole_angle = args.pole_angle

    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.nla.bake(frame_start=1, frame_end=n, only_selected=False,
                   visual_keying=True, clear_constraints=True,
                   bake_types={"POSE"})

    bones = [b for b in arm.pose.bones]
    corrected = {"id": anim["id"] + "-ik",
               "schema": "aria_anim/0.1",
               "track": dict(anim.get("track", {}), ik="blender-IK-bake"),
               "fps": anim["fps"], "frames": [],
               "provenance": {"source": f"derived from {anim['id']} via Blender IK",
                             "license": "derived measurement"}}
    for f in range(1, n + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        fr = {"bones": {}}
        rl = list(arm.pose.bones["root"].location)
        fr["root"] = rl
        for b in bones:
            if b.name == "root":
                continue
            fr["bones"][b.name] = list(b.rotation_quaternion)
        corrected["frames"].append(fr)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(corrected, fh)
    print("IK_BAKE_DONE frames=%d pole_angle=%s" % (n, args.pole_angle))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
