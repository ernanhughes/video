"""Build and render the VS-07 Blender laboratory plate.

RGB, depth and foreground-occlusion mask are actually generated. No normals or
shadow pass is claimed. Orthographic camera maps 100 px/m at 1280x720.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(r"C:\Projects\video")
OUT = ROOT / "productions" / "awakening-hybrid-v1" / "assets" / "blender"
OUT.mkdir(parents=True, exist_ok=True)


def material(name, color, roughness=0.55, emission=None, strength=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def cube(name, location, scale, mat, collection=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    if collection:
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        collection.objects.link(obj)
    return obj


def plane(name, location, size, mat):
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = (size[0], size[1], 1)
    obj.data.materials.append(mat)
    return obj


def area_light(name, location, energy, size, color):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = size[0]
    data.size_y = size[1]
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (0, 0, 0)
    return obj


def make_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.resolution_x = 2560
    scene.render.resolution_y = 1440
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    world = bpy.data.worlds.new("VS07World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (
        0.015, 0.025, 0.04, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    scene.world = world
    scene.render.fps = 30

    # Camera: orthographic front view. World x 0..12.8, z 1.58..8.78 maps to
    # 0..1280, 562..0 at 1280x720.
    cam_data = bpy.data.cameras.new("Camera")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 12.8
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (6.4, -10.0, 3.6)
    cam.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = cam

    floor_mat = material("floor", (0.035, 0.055, 0.075), 0.7)
    wall_mat = material("wall", (0.045, 0.075, 0.105), 0.8)
    trim_mat = material("trim", (0.10, 0.16, 0.21), 0.5)
    dark_mat = material("dark", (0.012, 0.02, 0.03), 0.4)
    desk_mat = material("desk", (0.07, 0.11, 0.15), 0.55)
    rack_mat = material("rack", (0.025, 0.04, 0.055), 0.5)
    warm_mat = material("warm", (0.5, 0.26, 0.08), 0.3,
                        emission=(1.0, 0.55, 0.2), strength=2.0)
    teal_mat = material("teal", (0.02, 0.28, 0.26), 0.3,
                        emission=(0.05, 0.7, 0.6), strength=2.0)
    light_mat = material("light", (0.8, 0.9, 0.95), 0.2,
                         emission=(0.8, 0.9, 1.0), strength=3.0)

    plane("Floor", (6.4, 1.5, 1.58), (12.8, 7.0), floor_mat)
    # Back wall and side returns.
    cube("BackWall", (6.4, 3.5, 4.5), (12.8, 0.18, 5.84), wall_mat)
    cube("LeftReturn", (0.12, 1.8, 4.5), (0.24, 3.4, 5.84), wall_mat)
    cube("RightReturn", (12.68, 1.8, 4.5), (0.24, 3.4, 5.84), wall_mat)
    cube("CeilingBand", (6.4, 1.7, 7.15), (12.8, 3.6, 0.18), dark_mat)

    # Doorway opening: dark recess, frame and threshold; foreground collection.
    cube("DoorRecess", (1.64, 3.38, 3.35), (1.46, 0.08, 3.54), dark_mat)
    fg = bpy.data.collections.new("FOREGROUND")
    scene.collection.children.link(fg)
    cube("DoorFrameLeft", (0.82, 3.20, 3.35), (0.18, 0.24, 3.70), trim_mat, fg)
    cube("DoorFrameRight", (2.46, 3.20, 3.35), (0.18, 0.24, 3.70), trim_mat, fg)
    cube("DoorFrameTop", (1.64, 3.20, 5.10), (1.82, 0.24, 0.18), trim_mat, fg)
    cube("DoorThreshold", (1.64, 3.18, 1.62), (1.82, 0.20, 0.08), trim_mat, fg)
    cube("DoorGlow", (2.50, 3.18, 3.35), (0.04, 0.04, 3.40), warm_mat)

    # Desk / terminal bay at stage right.
    cube("DeskTop", (10.55, 2.55, 2.02), (3.0, 1.05, 0.16), desk_mat)
    cube("DeskFront", (10.55, 3.08, 1.82), (3.0, 0.12, 0.36), trim_mat)
    cube("DeskLegL", (9.35, 2.55, 1.80), (0.18, 0.18, 0.44), desk_mat)
    cube("DeskLegR", (11.75, 2.55, 1.80), (0.18, 0.18, 0.44), desk_mat)
    cube("TerminalBackdrop", (10.55, 3.25, 3.66), (1.6, 0.10, 1.1), dark_mat)

    # Racks and wall detail.
    cube("RackLeft", (3.7, 3.15, 3.0), (1.45, 0.35, 2.8), rack_mat)
    cube("RackRight", (8.2, 3.2, 3.2), (1.25, 0.30, 3.0), rack_mat)
    for index in range(6):
        z = 2.1 + index * 0.42
        cube(f"RackLeftVent{index}", (3.7, 2.94, z), (1.05, 0.02, 0.05),
             teal_mat if index % 3 == 0 else trim_mat)
    for index in range(5):
        z = 2.4 + index * 0.5
        cube(f"RackRightVent{index}", (8.2, 3.01, z), (0.85, 0.02, 0.05),
             warm_mat if index == 2 else trim_mat)

    # Ceiling light strips.
    for x in (2.2, 6.4, 10.6):
        cube(f"CeilingLight{x}", (x, 1.6, 7.0), (1.8, 0.18, 0.06), light_mat)

    # Lighting.
    area_light("Key", (5.0, 1.0, 6.9), 900, (5.0, 2.0), (0.75, 0.85, 1.0))
    area_light("Warm", (10.8, 2.0, 5.2), 260, (1.5, 1.0), (1.0, 0.62, 0.32))
    area_light("Fill", (1.5, 2.2, 4.8), 120, (2.0, 1.0), (0.45, 0.65, 0.8))
    # Terminal glow point.
    bpy.ops.object.light_add(type="POINT", location=(10.5, 2.9, 3.6))
    glow = bpy.context.object
    glow.data.energy = 120
    glow.data.color = (0.05, 0.8, 0.7)
    glow.data.shadow_soft_size = 1.2

    return scene, fg


def render_rgb(scene):
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], comp.inputs["Image"])
    scene.render.filepath = str(OUT / "lab-rgb-2560.png")
    bpy.ops.render.render(write_still=True)


def render_depth(scene):
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    rl.scene = scene
    # Enable Z pass on the view layer.
    scene.view_layers[0].use_pass_z = True
    map_node = tree.nodes.new("CompositorNodeMapRange")
    map_node.inputs["From Min"].default_value = 6.0
    map_node.inputs["From Max"].default_value = 14.0
    map_node.inputs["To Min"].default_value = 0.0
    map_node.inputs["To Max"].default_value = 1.0
    invert = tree.nodes.new("CompositorNodeInvert")
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Depth"], map_node.inputs["Value"])
    tree.links.new(map_node.outputs["Value"], invert.inputs["Color"])
    tree.links.new(invert.outputs["Color"], comp.inputs["Image"])
    scene.render.filepath = str(OUT / "lab-depth-2560.png")
    bpy.ops.render.render(write_still=True)


def render_mask(scene, fg):
    # Hide everything except the explicitly foreground collection and render a
    # white-on-black mask. This is an authored object mask, not a learned one.
    for obj in scene.objects:
        if obj.type in {"MESH"}:
            obj.hide_render = obj.name not in {o.name for o in fg.objects}
    mask_mat = material("mask", (1, 1, 1), 0.5,
                        emission=(1, 1, 1), strength=3.0)
    for obj in fg.objects:
        if obj.type == "MESH":
            obj.data.materials.clear()
            obj.data.materials.append(mask_mat)
    scene.use_nodes = False
    scene.render.film_transparent = False
    scene.world.color = (0, 0, 0)
    scene.render.filepath = str(OUT / "lab-foreground-mask-2560.png")
    bpy.ops.render.render(write_still=True)


def main():
    scene, fg = make_scene()
    render_rgb(scene)
    render_depth(scene)
    render_mask(scene, fg)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "awakening-lab.blend"))
    print("BLENDER_LAB_OK")


if __name__ == "__main__":
    main()
