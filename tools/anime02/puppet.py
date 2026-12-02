"""ANIME-02 headless puppet builder. Runs inside Blender's Python.

Usage (from Windows PowerShell):
  blender.exe --background --python tools/anime02/puppet.py --python-exit-code 1 -- \
      --manifest tools/anime02/manifests/shot_baseline.json \
      --frames-out .tools/anime02/frames_baseline

Only stdlib + bpy. Reads the shot manifest, builds a procedural anime-style
puppet (fully owned, no third-party assets), applies a procedural walk,
configures camera/lighting/environment, renders PNG frames.

A nonzero exit always accompanies a traceback thanks to --python-exit-code 1.
"""

import argparse
import json
import math
import os
import sys

import bpy

# rig_math is pure-stdlib and shared with the venv side (retarget.py).
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "anime03"))
import rig_math


# ----------------------------------------------------------------------------
# Manifest helpers (stdlib only; Blender's Python has no project deps)
# ----------------------------------------------------------------------------

def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


# ----------------------------------------------------------------------------
# Scene construction (data API first; ops only for mesh primitives)
# ----------------------------------------------------------------------------

def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    # Remove orphan data blocks to keep rebuilds deterministic.
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials,
                 bpy.data.cameras, bpy.data.lights):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def make_material(name, base_color, metallic=0.0, roughness=0.65):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    if "Metallic" in bsdf.inputs:
        bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def paint(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def add_primitive(op, name, **kwargs):
    """Run a mesh primitive op and return the created object."""
    op(**kwargs)
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    return obj


def build_armature(bone_names):
    arm_data = bpy.data.armatures.new("PuppetRig")
    arm_obj = bpy.data.objects.new("PuppetRig", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    # (name, head, tail, parent)
    defs = [
        ("root", (0, 0, 0.95), (0, 0, 1.00), None),
        ("hips", (0, 0, 0.95), (0, 0, 1.10), "root"),
        ("spine", (0, 0, 1.10), (0, 0, 1.35), "hips"),
        ("head", (0, 0, 1.35), (0, 0, 1.72), "spine"),
        ("upper_arm.L", (-0.24, 0, 1.30), (-0.46, 0, 1.10), "spine"),
        ("forearm.L", (-0.46, 0, 1.10), (-0.50, 0, 0.88), "upper_arm.L"),
        ("upper_arm.R", (0.24, 0, 1.30), (0.46, 0, 1.10), "spine"),
        ("forearm.R", (0.46, 0, 1.10), (0.50, 0, 0.88), "upper_arm.R"),
        ("thigh.L", (-0.11, 0, 0.95), (-0.13, 0, 0.55), "hips"),
        ("shin.L", (-0.13, 0, 0.55), (-0.13, 0, 0.10), "thigh.L"),
        ("thigh.R", (0.11, 0, 0.95), (0.13, 0, 0.55), "hips"),
        ("shin.R", (0.13, 0, 0.55), (0.13, 0, 0.10), "thigh.R"),
    ]
    bones = {}
    for name, head, tail, _parent in defs:
        b = arm_data.edit_bones.new(name)
        b.head = head
        b.tail = tail
        bones[name] = b
    for name, _h, _t, parent in defs:
        if parent:
            bones[name].parent = bones[parent]
            bones[name].use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for name in bone_names:
        arm_obj.pose.bones[name].rotation_mode = "XYZ"
    return arm_obj


def parent_to_bone(obj, arm_obj, bone_name):
    # Bind via Blender's own parent_set operator with keep_transform.
    # Manual matrix_parent_inverse computation was proven wrong twice on
    # Blender 4.5 (RNA-level BONE parenting leaves inverse at identity and
    # re-derives local, scattering parts). The operator path preserves the
    # authored world transform exactly (verified: 0.75 -> 0.7499999) and
    # parts genuinely follow pose bones afterwards.
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    arm_obj.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.data.bones.active = arm_obj.data.bones[bone_name]
    bpy.ops.object.parent_set(type="BONE", keep_transform=True)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()


def build_puppet(manifest, mats):
    arm = build_armature(manifest["character"]["skeleton"])
    parts = []

    def part(op, name, bone, mat, **kw):
        obj = add_primitive(op, name, **kw)
        paint(obj, mat)
        parent_to_bone(obj, arm, bone)
        parts.append(obj)
        return obj

    skin = mats["skin"]
    hair_m = mats["hair"]
    casual = mats["casual"]
    winter = mats["winter"]
    pants = mats["pants"]
    shoe_m = mats["shoe"]
    white = mats["white"]
    pupil = mats["pupil"]

    costume = manifest["appearance"]["costume"]

    # Pelvis + torso (two costume variants, toggle visibility).
    pelvis = part(bpy.ops.mesh.primitive_cube_add, "Pelvis", "hips", pants,
                  size=1.0, location=(0, 0, 1.02))
    pelvis.scale = (0.30, 0.20, 0.16)
    bpy.context.view_layer.update()

    torso_casual = part(bpy.ops.mesh.primitive_cylinder_add, "TorsoCasual",
                        "spine", casual, radius=0.21, depth=0.42,
                        location=(0, 0, 1.24))
    torso_winter = part(bpy.ops.mesh.primitive_cylinder_add, "TorsoWinter",
                        "spine", winter, radius=0.24, depth=0.46,
                        location=(0, 0, 1.24))
    is_winter = (costume == "winter")
    torso_casual.hide_viewport = is_winter
    torso_casual.hide_render = is_winter
    torso_winter.hide_viewport = not is_winter
    torso_winter.hide_render = not is_winter

    # Head + anime face (front = -Y, camera sits at -Y looking +Y).
    head = part(bpy.ops.mesh.primitive_uv_sphere_add, "Head", "head", skin,
                radius=0.21, location=(0, 0, 1.58))
    head.scale = (1.0, 0.92, 1.05)
    bpy.context.view_layer.update()

    hair_top = part(bpy.ops.mesh.primitive_uv_sphere_add, "HairTop", "head",
                    hair_m, radius=0.22, location=(0, 0.03, 1.68))
    hair_top.scale = (1.02, 0.95, 0.72)
    hair_back = part(bpy.ops.mesh.primitive_cube_add, "HairBack", "head",
                     hair_m, size=1.0, location=(0, 0.13, 1.42))
    hair_back.scale = (0.30, 0.12, 0.34)
    for side, x in (("L", -0.20), ("R", 0.20)):
        lock = part(bpy.ops.mesh.primitive_uv_sphere_add, f"HairLock{side}",
                    "head", hair_m, radius=0.07, location=(x, -0.02, 1.40))
        lock.scale = (0.8, 0.8, 2.2)
    bpy.context.view_layer.update()

    for side, x in (("L", -0.075), ("R", 0.075)):
        eye_w = part(bpy.ops.mesh.primitive_uv_sphere_add, f"EyeWhite{side}",
                     "head", white, radius=0.045, location=(x, -0.20, 1.58))
        eye_w.scale = (1.0, 0.45, 1.25)
        pup = part(bpy.ops.mesh.primitive_uv_sphere_add, f"Pupil{side}",
                   "head", pupil, radius=0.02, location=(x, -0.228, 1.575))
        pup.scale = (1.0, 0.5, 1.4)
    bpy.context.view_layer.update()

    # Winter scarf accessory (genuine extra mesh, not a recolor).
    scarf = part(bpy.ops.mesh.primitive_torus_add, "Scarf", "spine", winter,
                 major_radius=0.16, minor_radius=0.055,
                 location=(0, 0, 1.40))
    scarf.hide_viewport = not is_winter
    scarf.hide_render = not is_winter
    scarf_tail = part(bpy.ops.mesh.primitive_cube_add, "ScarfTail", "spine",
                      winter, size=1.0, location=(0.12, -0.14, 1.24))
    scarf_tail.scale = (0.09, 0.04, 0.18)
    scarf_tail.hide_viewport = not is_winter
    scarf_tail.hide_render = not is_winter

    # Arms: sleeves match costume, forearms skin.
    sleeve_m = winter if is_winter else casual
    for side, sx in (("L", -1.0), ("R", 1.0)):
        ua = part(bpy.ops.mesh.primitive_cylinder_add, f"UpperArm{side}",
                  f"upper_arm.{side}", sleeve_m, radius=0.06, depth=0.32,
                  location=(sx * 0.35, 0, 1.20))
        fa = part(bpy.ops.mesh.primitive_cylinder_add, f"Forearm{side}",
                  f"forearm.{side}", skin, radius=0.05, depth=0.30,
                  location=(sx * 0.48, 0, 0.99))
        hand = part(bpy.ops.mesh.primitive_uv_sphere_add, f"Hand{side}",
                    f"forearm.{side}", skin, radius=0.06,
                    location=(sx * 0.51, 0, 0.84))
        hand.scale = (0.9, 0.9, 1.2)
    bpy.context.view_layer.update()

    # Legs: casual = skin shins, winter = long pants; shoes always.
    shin_m = pants if is_winter else skin
    for side, sx in (("L", -1.0), ("R", 1.0)):
        th = part(bpy.ops.mesh.primitive_cylinder_add, f"Thigh{side}",
                  f"thigh.{side}", pants, radius=0.085, depth=0.48,
                  location=(sx * 0.12, 0, 0.75))
        sh = part(bpy.ops.mesh.primitive_cylinder_add, f"Shin{side}",
                  f"shin.{side}", shin_m, radius=0.065, depth=0.50,
                  location=(sx * 0.13, 0, 0.33))
        shoe = part(bpy.ops.mesh.primitive_cube_add, f"Shoe{side}",
                    f"shin.{side}", shoe_m, size=1.0,
                    location=(sx * 0.13, -0.05, 0.06))
        shoe.scale = (0.11, 0.24, 0.09)
    bpy.context.view_layer.update()
    return arm


def build_environment(manifest):
    env = manifest.get("environment_id", "ground-plane-neutral@v1")
    tint = {
        "ground-plane-neutral@v1": (0.72, 0.70, 0.66),
        "street-dusk@v1": (0.45, 0.42, 0.50),
    }.get(env, (0.72, 0.70, 0.66))
    bpy.ops.mesh.primitive_plane_add(size=30.0, location=(0, 0, 0))
    ground = bpy.context.view_layer.objects.active
    ground.name = "Ground"
    gmat = make_material("GroundMat", tint, roughness=0.9)
    paint(ground, gmat)


def build_lighting(manifest):
    world = manifest.get("world")
    if world and world.get("environment", {}).get("lighting"):
        lighting = world["environment"]["lighting"]
    else:
        lighting = manifest.get("lighting", {})
    preset = lighting.get("preset", "day-soft")
    sun_energy = float(lighting.get("sun_energy", 3.0))
    world_color = lighting.get("world_color", [0.62, 0.68, 0.78])

    world = bpy.context.scene.world
    if world is None:
        world = bpy.data.worlds.new("World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (*world_color, 1.0)
    bg.inputs["Strength"].default_value = 0.9

    bpy.ops.object.light_add(type="SUN", location=(4, -3, 6))
    sun = bpy.context.view_layer.objects.active
    sun.data.energy = sun_energy
    if preset == "street-dusk":
        sun.data.energy = 1.2
        sun.rotation_euler = (math.radians(65), 0, math.radians(30))

    bpy.ops.object.light_add(type="AREA", location=(0, -4, 3))
    fill = bpy.context.view_layer.objects.active
    fill.data.energy = float(lighting.get("fill_energy", 120.0))
    fill.data.size = 3.0


def build_camera(manifest):
    cam_cfg = manifest["camera"]
    cam_data = bpy.data.cameras.new(manifest["id"] + "_cam")
    cam_data.lens = float(cam_cfg.get("lens_mm", 50.0))
    if cam_cfg.get("projection", "perspective") == "orthographic":
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = float(cam_cfg.get("ortho_scale", 3.0))
    cam_obj = bpy.data.objects.new(manifest["id"] + "_cam", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    pos = cam_cfg["position"]
    cam_obj.location = pos

    tgt = bpy.data.objects.new(manifest["id"] + "_target", None)
    bpy.context.scene.collection.objects.link(tgt)
    tgt.location = cam_cfg["look_at"]

    con = cam_obj.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"

    bpy.context.scene.camera = cam_obj

    if cam_cfg.get("movement") == "push_in":
        params = cam_cfg.get("movement_params", {})
        factor = float(params.get("factor", 0.85))
        frames = int(manifest["output"]["frames"])
        cam_obj.keyframe_insert(data_path="location", frame=1)
        end = [pos[i] + (tgt.location[i] - pos[i]) * (1.0 - factor)
               for i in range(3)]
        cam_obj.location = end
        cam_obj.keyframe_insert(data_path="location", frame=frames)
        for fc in cam_obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return cam_obj


def apply_animation_asset(arm, anim):
    """Drive the rig from a retargeted animation asset (E03).

    anim: {frames: [{root: [x,y,z], bones: {name: [w,x,y,z]}}]}.
    """
    pose = arm.pose
    pose.bones["root"].rotation_mode = "XYZ"
    for b in pose.bones:
        if b.name != "root":
            b.rotation_mode = "QUATERNION"
    for f, frame in enumerate(anim["frames"], start=1):
        pose.bones["root"].location = frame["root"]
        pose.bones["root"].keyframe_insert(data_path="location", frame=f)
        for name, q in frame["bones"].items():
            if name in pose.bones:
                pose.bones[name].rotation_quaternion = (q[0], q[1], q[2], q[3])
                pose.bones[name].keyframe_insert(
                    data_path="rotation_quaternion", frame=f)
    if arm.animation_data and arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def apply_walk(arm, manifest):
    motion = manifest.get("motion") or {}
    frames = int(manifest["output"]["frames"])
    fps = float(manifest["output"].get("fps", 24.0))
    cycles = 2  # two gait cycles across the shot

    pose = arm.pose
    root = pose.bones["root"]

    for f in range(1, frames + 1):
        t = (f - 1) / max(frames - 1, 1)
        ph = 2.0 * math.pi * cycles * t
        # Traveling root: cross the frame left -> right with a gentle bob.
        # Travel range keeps the puppet framed throughout (checked on contact sheet).
        root.location = (-1.1 + 2.2 * t, 0.0, 0.03 * math.sin(2.0 * ph))
        root.keyframe_insert(data_path="location", frame=f)

        swing = 0.55
        pose.bones["thigh.L"].rotation_euler[0] = swing * math.sin(ph)
        pose.bones["thigh.R"].rotation_euler[0] = swing * math.sin(ph + math.pi)
        # Knees bend only backward (negative local X here); clamp >= small.
        pose.bones["shin.L"].rotation_euler[0] = -(
            0.12 + 0.50 * max(0.0, math.sin(ph - 0.7)))
        pose.bones["shin.R"].rotation_euler[0] = -(
            0.12 + 0.50 * max(0.0, math.sin(ph + math.pi - 0.7)))
        pose.bones["upper_arm.L"].rotation_euler[0] = 0.30 * math.sin(ph + math.pi)
        pose.bones["upper_arm.R"].rotation_euler[0] = 0.30 * math.sin(ph)
        pose.bones["forearm.L"].rotation_euler[0] = -0.25
        pose.bones["forearm.R"].rotation_euler[0] = -0.25
        pose.bones["head"].rotation_euler[0] = 0.04 * math.sin(2.0 * ph)
        for b in ("thigh.L", "thigh.R", "shin.L", "shin.R",
                  "upper_arm.L", "upper_arm.R",
                  "forearm.L", "forearm.R", "head"):
            pose.bones[b].keyframe_insert(data_path="rotation_euler", frame=f)

    if arm.animation_data and arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ----------------------------------------------------------------------------
# ANIME-04: persistent worlds, props, spatial semantics, interaction.
# ----------------------------------------------------------------------------

def build_fixture_floor(mats):
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 0, 0))
    ground = bpy.context.view_layer.objects.active
    ground.name = "FixtureFloor"
    ground.scale = (8.0, 6.0, 1.0)
    bpy.context.view_layer.update()
    gmat = make_material("FixtureFloorMat", (0.55, 0.53, 0.50), roughness=0.9)
    paint(ground, gmat)
    return ground


def build_fixture_cup(mats):
    cup_mat = make_material("CupCeramic", (0.92, 0.95, 1.0), roughness=0.25)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.09,
                                       location=(0, 0, 0.045))
    body = bpy.context.view_layer.objects.active
    body.name = "CupBody"
    paint(body, cup_mat)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.008,
                                    location=(0.038, 0, 0.05))
    handle = bpy.context.view_layer.objects.active
    handle.name = "CupHandle"
    paint(handle, cup_mat)
    bpy.context.view_layer.update()
    return [body, handle]


def build_fixture_cup_blue(mats):
    cup_mat = make_material("CupCeramicBlue", (0.25, 0.45, 0.95),
                            roughness=0.25)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.09,
                                       location=(0, 0, 0.045))
    body = bpy.context.view_layer.objects.active
    body.name = "CupBodyBlue"
    paint(body, cup_mat)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.028, minor_radius=0.008,
                                    location=(0.038, 0, 0.05))
    handle = bpy.context.view_layer.objects.active
    handle.name = "CupHandleBlue"
    paint(handle, cup_mat)
    bpy.context.view_layer.update()
    return [body, handle]


FIXTURES = {
    "fixture:floor": build_fixture_floor,
    "fixture:cup": build_fixture_cup,
    "fixture:cup_blue": build_fixture_cup_blue,
}


def build_world(manifest, mats, assets_root):
    """Assemble the persistent environment. Returns instance registry.

    registry[instance_id] = {"empty": obj_or_None, "meshes": [...],
                             "prop": prop_dict_or_None}
    """
    from mathutils import Euler, Matrix
    world = manifest.get("world")
    registry = {}
    if not world:
        return registry
    env = world["environment"]
    props = {p["id"]: p for p in world.get("props", [])}

    for inst in env["instances"]:
        iid = inst["instance_id"]
        pref = inst["prop_ref"]
        pos = inst["position"]
        yaw = float(inst.get("yaw", 0.0))
        scale = float(inst.get("scale", 1.0))
        anchor = [pos[0], pos[1], pos[2]]
        pid = pref.partition("@")[0]
        prop = props.get(pid)
        if prop is None:
            raise RuntimeError(f"unknown prop asset {pref}")
        if prop.get("fixture"):
            builder = FIXTURES.get(prop["fixture"])
            if builder is None:
                raise RuntimeError(f"unknown fixture {prop['fixture']}")
            if prop["fixture"] == "fixture:floor":
                obj = builder(mats)
                meshes = [obj]
                empty = None
            else:
                parts = builder(mats)
                empty = bpy.data.objects.new(f"inst_{iid}", None)
                bpy.context.scene.collection.objects.link(empty)
                empty.location = anchor
                empty.rotation_euler = (0, 0, yaw)
                empty.scale = (scale, scale, scale)
                empty.rotation_mode = "QUATERNION"
                for part in parts:
                    part.parent = empty
                meshes = parts
            registry[iid] = {"empty": empty, "meshes": meshes, "prop": prop}
        else:
            if not prop.get("source_file"):
                raise RuntimeError(f"prop {pid} has no source_file or fixture")
            src = os.path.join(assets_root, prop["source_file"])
            if not os.path.exists(src):
                raise RuntimeError(f"missing asset file {src}")
            bpy.ops.import_scene.gltf(filepath=src)
            imported = list(bpy.context.selected_objects)
            if not imported:
                raise RuntimeError(f"import produced no objects: {src}")
            empty = bpy.data.objects.new(f"inst_{iid}", None)
            bpy.context.scene.collection.objects.link(empty)
            empty.location = anchor
            empty.rotation_euler = (0, 0, yaw)
            empty.scale = (scale, scale, scale)
            empty.rotation_mode = "QUATERNION"
            for obj in imported:
                obj.parent = empty
            bpy.ops.object.select_all(action="DESELECT")
            registry[iid] = {"empty": empty, "meshes": imported, "prop": prop}
        if inst.get("flat_color"):
            fc = inst["flat_color"]
            fmat = make_material(f"Flat_{iid}", (fc[0], fc[1], fc[2]),
                                 roughness=0.9)
            for mesh_obj in registry[iid]["meshes"]:
                for slot in mesh_obj.material_slots:
                    slot.material = fmat
        bpy.context.view_layer.update()
        # Anchor markers (inspectable in the .blend).
        prop = registry[iid]["prop"]
        for adef in (prop.get("anchors", []) if prop else []):
            mk = bpy.data.objects.new(f"anchor_{iid}_{adef['id']}", None)
            bpy.context.scene.collection.objects.link(mk)
            mk.empty_display_type = "SPHERE"
            mk.empty_display_size = 0.03
            off = adef["position"]
            cy, sy = math.cos(yaw), math.sin(yaw)
            mk.location = [anchor[0] + (off[0] * cy - off[1] * sy) * scale,
                           anchor[1] + (off[0] * sy + off[1] * cy) * scale,
                           anchor[2] + off[2] * scale]
    print("WORLD_BUILT " + json.dumps(
        {"environment": env["id"], "instances": sorted(registry)}))
    return registry


def _hand_world(arm, bone_name):
    from mathutils import Matrix
    pb = arm.pose.bones[bone_name]
    loc = pb.tail.copy()
    rot = (arm.matrix_world @ pb.matrix).to_3x3()
    return Matrix.Translation(loc) @ rot.to_4x4()


def apply_interaction(arm, manifest, registry, anim=None):
    """Staged interaction: neutral base (or anim base), scripted reach,
    rigid prop attach/release baked per frame. Reach is STAGED motion,
    never presented as extracted data (manifest label enforced)."""
    from mathutils import Matrix, Quaternion
    world = manifest["world"]
    reach = world.get("reach")
    if reach and "STAGED" not in reach.get("label", ""):
        raise RuntimeError("reach events must carry a STAGED label")
    out = manifest["output"]
    frames = int(out["frames"])
    pose = arm.pose
    for b in pose.bones:
        b.rotation_mode = "QUATERNION"

    attachments = world.get("attachments", [])
    by_prop = {}
    for att in attachments:
        by_prop.setdefault(att["prop_instance"], []).append(att)

    def base_quat(bone, f):
        if anim:
            fr = anim["frames"][min(f - 1, len(anim["frames"]) - 1)]
            return fr["bones"].get(bone, [1, 0, 0, 0])
        return [1, 0, 0, 0]

    root_static = (reach.get("root_override")
                   if reach and reach.get("root_override") else None)

    grasp_offsets = {}  # instance -> Matrix (hand-local)
    for f in range(1, frames + 1):
        # --- base pose + root ---
        if root_static is not None:
            pose.bones["root"].location = root_static
        elif anim:
            fr = anim["frames"][min(f - 1, len(anim["frames"]) - 1)]
            pose.bones["root"].location = fr["root"]
        for b in pose.bones:
            if b.name == "root":
                continue
            b.rotation_quaternion = base_quat(b.name, f)
        # --- reach overlay (spine + one arm) ---
        w = 0.0
        if reach and reach["start_frame"] <= f <= reach["return_frame"]:
            s, h, r = (reach["start_frame"], reach["hold_frame"],
                       reach["return_frame"])
            hold_end = reach.get("hold_end_frame", h)
            if f < h:
                w = rig_math.smoothstep((f - s) / max(h - s, 1))
            elif f <= hold_end:
                w = 1.0
            else:
                w = 1.0 - rig_math.smoothstep(
                    (f - hold_end) / max(r - hold_end, 1))
            tgt = reach["target"]
            arm_side = reach.get("arm", "R")
            # Spine leans toward the target.
            pitch = 0.42 * w  # ~24 deg staged lean
            q_spine = [math.cos(pitch / 2), math.sin(pitch / 2), 0, 0]
            pose.bones["spine"].rotation_quaternion = rig_math.slerp(
                base_quat("spine", f), q_spine, w)
            bpy.context.view_layer.update()
            for bone in (f"upper_arm.{arm_side}", f"forearm.{arm_side}"):
                pb = pose.bones[bone]
                shoulder_world = (arm.matrix_world @ pb.matrix).translation
                direction = [tgt[i] - shoulder_world[i] for i in range(3)]
                rest = {"head": list(arm.data.bones[bone].head_local),
                        "tail": list(arm.data.bones[bone].tail_local)}
                q_aim = rig_math.bone_quat(rest["head"], rest["tail"],
                                           direction)
                pb.rotation_quaternion = rig_math.slerp(
                    base_quat(bone, f), q_aim, w)
        pose.bones["root"].keyframe_insert(data_path="location", frame=f)
        for b in pose.bones:
            if b.name != "root":
                b.rotation_quaternion = b.rotation_quaternion
                b.keyframe_insert(data_path="rotation_quaternion", frame=f)
        bpy.context.view_layer.update()
        # --- prop attach / carry / release ---
        for iid, atts in by_prop.items():
            entry = registry.get(iid)
            if not entry or not entry["empty"]:
                raise RuntimeError(f"no built instance for {iid}")
            empty = entry["empty"]
            for att in atts:
                bone = att["bone"]
                if f == att["attach_frame"]:
                    hw = _hand_world(arm, bone)
                    if att.get("grasp_offset") is not None:
                        off = Matrix.Translation(att["grasp_offset"])
                    else:
                        pw = empty.matrix_world.copy()
                        off = hw.inverted() @ pw
                    grasp_offsets[iid] = off
                    hw2 = _hand_world(arm, bone)
                    empty.matrix_world = hw2 @ off
                elif (att["attach_frame"] < f
                      and (att.get("release_frame") is None
                           or f < att["release_frame"])):
                    hw = _hand_world(arm, bone)
                    empty.matrix_world = hw @ grasp_offsets[iid]
                elif (att.get("release_frame") == f
                      and att.get("release_position")):
                    rp = att["release_position"]
                    empty.location = rp
                    empty.rotation_quaternion = (1, 0, 0, 0)
                    grasp_offsets.pop(iid, None)
                empty.keyframe_insert(data_path="location", frame=f)
                empty.keyframe_insert(data_path="rotation_quaternion",
                                      frame=f)
        bpy.context.view_layer.update()

    if arm.animation_data and arm.animation_data.action:
        for fc in arm.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def apply_flat_shading():
    """Replace all materials with shadeless emission of their base color."""
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        base = (0.8, 0.8, 0.8, 1.0)
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf and "Base Color" in bsdf.inputs:
            c = bsdf.inputs["Base Color"].default_value
            base = (c[0], c[1], c[2], 1.0)
        mat.node_tree.nodes.clear()
        out = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        em = mat.node_tree.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = base
        mat.node_tree.links.new(em.outputs[0], out.inputs[0])


def configure_output(manifest, frames_dir):
    scene = bpy.context.scene
    out = manifest["output"]    # Blender >= 4.2 renamed the EEVEE identifier to BLENDER_EEVEE_NEXT.
    for engine_id in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = engine_id
            break
        except TypeError:
            continue
    try:
        scene.eevee.taa_render_samples = int(out.get("samples", 16))
    except (AttributeError, TypeError):
        pass
    scene.render.resolution_x = int(out["width"])
    scene.render.resolution_y = int(out["height"])
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.frame_start = 1
    scene.frame_end = int(out["frames"])
    fps = float(out.get("fps", 24.0))
    scene.render.fps = int(round(fps))
    scene.render.filepath = os.path.join(frames_dir, "frame_")
    scene.render.image_settings.file_format = "PNG"


def dump_camera(manifest, frames_dir):
    """Write camera intrinsics/extrinsics for pose projection (E03)."""
    cam = bpy.context.scene.camera
    loc = list(cam.matrix_world.translation)
    rot = [list(row) for row in cam.matrix_world.to_3x3()]
    data = {"location": loc, "rotation": rot, "lens_mm": cam.data.lens,
            "sensor_width_mm": cam.data.sensor_width,
            "width": int(manifest["output"]["width"]),
            "height": int(manifest["output"]["height"])}
    with open(os.path.join(frames_dir, "camera.json"), "w",
              encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def render_matte(frames_dir, character_prefixes=("Torso", "Head", "Hair",
                "Eye", "Pupil", "UpperArm", "Forearm", "Hand", "Thigh",
                "Shin", "Shoe", "Pelvis", "Scarf", "Cup")):
    """Flat white-character/black-world matte pass for masked finishing.

    Fixture cup is character-white (held prop); Kenney books stay background.
    Uses Standard view transform so emission 1.0 maps to pure white.
    """
    scene = bpy.context.scene
    white = make_material("MatteWhite", (1, 1, 1))
    white.use_nodes = True
    white.node_tree.nodes.clear()
    out = white.node_tree.nodes.new("ShaderNodeOutputMaterial")
    em = white.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    white.node_tree.links.new(em.outputs[0], out.inputs[0])
    black = make_material("MatteBlack", (0, 0, 0))
    black.node_tree.nodes.clear()
    out2 = black.node_tree.nodes.new("ShaderNodeOutputMaterial")
    em2 = black.node_tree.nodes.new("ShaderNodeEmission")
    em2.inputs["Color"].default_value = (0, 0, 0, 1)
    black.node_tree.links.new(em2.outputs[0], out2.inputs[0])
    for obj in bpy.context.scene.objects:
        if obj.type not in {"MESH", "CURVE", "FONT"}:
            continue
        is_char = obj.name.startswith(character_prefixes)
        for slot in obj.material_slots:
            slot.material = white if is_char else black
    if scene.world:
        scene.world.use_nodes = True
        bg = scene.world.node_tree.nodes.get("Background")
        if bg:
            bg.inputs["Color"].default_value = (0, 0, 0, 1)
            bg.inputs["Strength"].default_value = 1.0
    for light in [o for o in scene.objects if o.type == "LIGHT"]:
        light.hide_render = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = os.path.join(frames_dir, "matte_")
    scene.eevee.taa_render_samples = 4
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    bpy.ops.render.render(animation=True)
    print("MATTE_RENDER_DONE " + frames_dir)


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--frames-out", required=True)
    parser.add_argument("--anim-json", default=None,
                        help="retargeted animation asset (aria_anim/0.1); "
                             "when given, replaces the procedural walk")
    parser.add_argument("--assets-root", default=".",
                        help="root dir for prop source_file paths (world builds)")
    args = parser.parse_args(argv)

    manifest = load_json(args.manifest)
    frames_dir = args.frames_out
    os.makedirs(frames_dir, exist_ok=True)

    clear_scene()

    mats = {
        "skin": make_material("Skin", (1.0, 0.85, 0.72)),
        "hair": make_material("Hair", (0.25, 0.16, 0.12), roughness=0.5),
        "casual": make_material("CasualTop", (0.25, 0.55, 0.95)),
        "winter": make_material("WinterCoat", (0.75, 0.20, 0.18)),
        "pants": make_material("Pants", (0.16, 0.20, 0.35)),
        "shoe": make_material("Shoe", (0.35, 0.22, 0.14), roughness=0.4),
        "white": make_material("EyeWhite", (1.0, 1.0, 1.0), roughness=0.3),
        "pupil": make_material("Pupil", (0.10, 0.25, 0.55), roughness=0.2),
    }

    arm = None
    if manifest.get("character") is not None:
        arm = build_puppet(manifest, mats)
        # Pinned rest pose: the single source of bone bind data for retargeting.
        # matrix_local rows carry the TRUE rest orientation (twist included);
        # head->tail vectors alone cannot recover twist.
        rest = {}
        for b in arm.data.bones:
            ml = b.matrix_local
            rest[b.name] = {"head": list(b.head_local), "tail": list(b.tail_local),
                            "rest_rot": [ml[0][0], ml[0][1], ml[0][2],
                                         ml[1][0], ml[1][1], ml[1][2],
                                         ml[2][0], ml[2][1], ml[2][2]]}
        with open(os.path.join(frames_dir, "rest_pose.json"), "w",
                  encoding="utf-8") as fh:
            json.dump(rest, fh, indent=2)
    registry = {}
    if manifest.get("world"):
        registry = build_world(manifest, mats, args.assets_root)
    else:
        build_environment(manifest)
    build_lighting(manifest)
    build_camera(manifest)
    anim = load_json(args.anim_json) if args.anim_json else None
    if manifest.get("output", {}).get("flat"):
        apply_flat_shading()
    has_interaction = bool(manifest.get("world")) and bool(
        manifest["world"].get("reach") or manifest["world"].get("attachments"))
    if arm is None:
        pass  # environment/detail shot: no character, no motion
    elif has_interaction:
        apply_interaction(arm, manifest, registry, anim)
    elif anim:
        apply_animation_asset(arm, anim)
    else:
        apply_walk(arm, manifest)
    configure_output(manifest, frames_dir)

    bpy.ops.render.render(animation=True)

    if "mask" in manifest.get("output", {}).get("passes", []):
        dump_camera(manifest, frames_dir)
        render_matte(frames_dir)

    report = {
        "shot_id": manifest["id"],
        "frames": int(manifest["output"]["frames"]),
        "width": int(manifest["output"]["width"]),
        "height": int(manifest["output"]["height"]),
        "fps": float(manifest["output"].get("fps", 24.0)),
        "engine": manifest["output"].get("engine", "EEVEE"),
        "costume": (manifest.get("appearance") or {}).get("costume", "none"),
        "camera": manifest["camera"]["id"],
    }
    with open(os.path.join(frames_dir, "render_report.json"), "w",
              encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print("PUPPET_RENDER_DONE " + json.dumps(report))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
