import bpy
from pathlib import Path

ROOT = Path(r"C:\Projects\video")
OUT = ROOT / "productions" / "awakening-hybrid-v1" / "assets" / "blender"
bpy.ops.wm.open_mainfile(filepath=str(OUT / "awakening-lab.blend"))
scene = bpy.context.scene
fg = bpy.data.collections.get("FOREGROUND")
desk = bpy.data.objects.get("DeskFront")
if desk is not None and desk.name not in fg.objects:
    fg.objects.link(desk)
for obj in scene.objects:
    if obj.type == "MESH":
        obj.hide_render = obj.name not in {o.name for o in fg.objects}
mask = bpy.data.materials.get("mask") or bpy.data.materials.new("mask")
mask.use_nodes = True
bsdf = mask.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
bsdf.inputs["Emission Color"].default_value = (1, 1, 1, 1)
bsdf.inputs["Emission Strength"].default_value = 3
for obj in fg.objects:
    if obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(mask)
scene.use_nodes = False
scene.world.color = (0, 0, 0)
scene.render.filepath = str(OUT / "lab-foreground-mask-v2-2560.png")
bpy.ops.render.render(write_still=True)
print("DESK_MASK_OK")
