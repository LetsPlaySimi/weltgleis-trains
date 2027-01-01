"""Pictures with EEVEE, a few seconds each.

blender --background <model>.blend --python look.py -- <folder> [paint=<paint.png>] <view>...

Views: side, other, quarter, rear, end, bogie, buffers, top, below, or name=x,y,z:x,y,z:lens for a camera of your own.
"""
import sys
from math import radians
import bpy
from mathutils import Vector

points = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]
L = max(p.y for p in points) * 2
B = -bpy.data.objects["bogie_front"].location.y
# name: camera, target, focal length in mm (or ("o", metres across) for a view without perspective), size of the picture
VIEWS = {
    "side": ((80, 0, 2.2), (0, 0, 2.2), ("o", L + 0.6), (2000, round(2000 * 4.9 / (L + 0.6)))),
    "other": ((-80, 0, 2.2), (0, 0, 2.2), ("o", L + 0.6), (2000, round(2000 * 4.9 / (L + 0.6)))),
    "quarter": ((L * 0.62, -L * 0.95, 3.0), (0, -L * 0.06, 1.9), 50, (1800, 1050)),
    "rear": ((-L * 0.55, L * 0.95, 5.2), (0, L * 0.06, 1.9), 50, (1800, 1050)),
    "end": ((0.0, -L / 2 - 14, 1.9), (0, -L / 2, 2.1), 90, (1200, 1300)),
    "bogie": ((7.5, -B, 1.0), (0, -B, 0.70), 60, (1900, 900)),
    "buffers": ((2.2, -L / 2 - 2.8, 1.9), (0.3, -L / 2 + 0.5, 0.95), 35, (1600, 1100)),
    "top": ((6, -L * 0.45, 10.0), (0, 0, 2.5), 32, (1800, 1100)),
    "below": ((5.5, -1.5, 0.7), (0, 0.5, 0.85), 30, (1800, 800)),
}
folder, *names = sys.argv[sys.argv.index("--") + 1:]
s = bpy.context.scene
s.render.engine, s.eevee.taa_render_samples = "BLENDER_EEVEE", 32
w = s.world = bpy.data.worlds.new("sky")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.82, 0.92, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.75
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.rotation_euler = 3.2, (radians(48), 0, radians(35))
camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
for o in (sun, camera):
    s.collection.objects.link(o)
s.camera, camera.data.clip_start, camera.data.clip_end = camera, 0.02, 500
bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -0.18))
bpy.context.object.data.materials.append(bpy.data.materials.new("ground"))
bpy.data.materials["ground"].node_tree.nodes["Principled BSDF"].inputs[0].default_value = (0.22, 0.2, 0.18, 1)
for name in names:
    if name.startswith("paint="):
        t = bpy.data.materials["paint"].node_tree
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(name[6:])
        t.links.new(i.outputs["Color"], t.nodes["Principled BSDF"].inputs["Base Color"])
        continue
    if "=" in name:
        name, place = name.split("=")
        a, b, lens = place.split(":")
        VIEWS[name] = [float(x) for x in a.split(",")], [float(x) for x in b.split(",")], float(lens), (1800, 1100)
    at, to, lens, (s.render.resolution_x, s.render.resolution_y) = VIEWS[name]
    sun.rotation_euler[2] = radians(-35 if at[0] < 0 else 35)
    camera.location = at
    camera.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO" if isinstance(lens, tuple) else "PERSP"
    if isinstance(lens, tuple):
        camera.data.ortho_scale = lens[1]
    else:
        camera.data.lens = lens
    s.render.filepath = f"{folder}/{name}.png"
    bpy.ops.render.render(write_still=True)
