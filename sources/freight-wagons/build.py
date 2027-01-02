"""Makes the model of a freight wagon.

blender --background --factory-startup --python-exit-code 1 --python build.py -- <wagon> <model> <folder for the results> [quick]

<wagon> is a folder here with a wagon.py, <model> one of its MODELS. The folder for the results gets <model>.blend, model.glb and the textures.
`quick` leaves out the textures, which take minutes.

wagon.py has LENGTH, PIVOTS, LAYOUT, relief() and MODELS: a function for each model that adds its faces to a Mesh, without the bogies.
"""
import importlib.util
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
import bogie
import scene
import textures
from shapes import *

UNDER = "underframe"
ATLAS = 3072
PLAIN = np.array([0.36, 0.366, 0.372])  # the grey without a livery


def load(name):
    """The wagon.py of a wagon. All of them are called the same, so it is opened by its path."""
    folder = os.path.join(HERE, name)
    sys.path.insert(1, folder)
    spec = importlib.util.spec_from_file_location("wagon", os.path.join(folder, "wagon.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["wagon"] = module
    spec.loader.exec_module(module)
    return module


def only(shape, *materials):
    m = Mesh()
    m.faces = [f for f in shape.faces if f[2] in materials]
    return m


def objects(wagon, model):
    whole, frame, axle = Mesh(), Mesh(), Mesh()
    wagon.MODELS[model](whole)
    bogie.frame(frame)
    bogie.wheelset(axle)
    n = [whole.triangles(), frame.triangles(), axle.triangles()]
    print("TRIANGLES body", n[0], "bogie", n[1], "wheelset", n[2], "in the file", sum(n), "drawn", n[0] + 2 * n[1] + 4 * n[2])
    o = {}
    for name, material in (("body", "paint"), ("equipment", UNDER), ("load", "load")):
        shape = only(whole, material)
        if shape.faces:
            o[name] = scene.make(name, shape, wagon.LAYOUT.place)
    other = {f[2] for f in whole.faces} - {"paint", UNDER, "load"}
    if other:
        raise ValueError(f"Materials without a picture: {other}")
    for name, y, turned in (("front", -wagon.PIVOTS / 2, 0.0), ("rear", wagon.PIVOTS / 2, math.pi)):
        b = scene.empty(f"bogie_{name}", (0, y, 0), turned)
        for kind, called, shape, place in (("frame", f"frame_{name}", frame, (0, 0, 0)), ("axle", f"axle_{name}_1", axle, (0, -bogie.WHEELBASE / 2, bogie.WHEEL)),
                                           ("axle", f"axle_{name}_2", axle, (0, bogie.WHEELBASE / 2, bogie.WHEEL))):
            # Bogies and wheelsets share their meshes.
            if kind in o:
                copy = bpy.data.objects.new(called, o[kind].data)
                bpy.context.collection.objects.link(copy)
                copy.location, copy.parent = place, b
            else:
                o[kind] = scene.make(called, shape, parent=b, location=place)
    bpy.context.view_layer.update()
    return o


def unwrap(parts, size):
    """One layout without overlaps for all of these parts."""
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0008, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0007, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    area = world = 0
    for o in parts:
        uv, p = o.data.uv_layers.active.uv, o.data
        p.calc_loop_triangles()
        for t in p.loop_triangles:
            a, b, c = (np.array(uv[i].vector) for i in t.loops)
            area += abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]) / 2
            world += t.area
    print(f"UNWRAPPED {area:.0%} of the texture used, {math.sqrt(area / world) * size:.0f} pixels for a metre")


def overlap(o, n=2048):
    """How much of `paint` belongs to more than one face. Faces that lie one behind the other on purpose count as well."""
    count, me = np.zeros((n, n), np.uint8), o.data
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].uv.foreach_get("vector", uv)
    uv = uv.reshape(-1, 2) * n
    for t in me.loop_triangles:
        a, b, c = uv[list(t.loops)]
        area = (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]
        if abs(area) < 0.02:
            continue
        lo, hi = np.floor(np.minimum(np.minimum(a, b), c)).astype(int), np.ceil(np.maximum(np.maximum(a, b), c)).astype(int)
        hi = np.minimum(hi, n)
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + 0.5
        e = [((q - p)[0] * (y - p[1]) - (q - p)[1] * (x - p[0])) * np.sign(area) for p, q in ((a, b), (b, c), (c, a))]
        count[lo[1]:hi[1], lo[0]:hi[0]] += (np.minimum(np.minimum(*e[:2]), e[2]) > 0.02 * abs(area) ** 0.5)
    print(f"PAINT {(count > 0).mean():.0%} of the texture used, {(count > 1).mean():.3%} more than once")


def paint(wagon, o, folder):
    """The pictures of `paint`: one plain colour, joints and ribs as a normal map, and baked shadows."""
    m, n = bpy.data.materials["paint"], 2048
    img = textures.blank("ao", n)
    textures.bake([o["body"]], img, "AO", 48)
    a = textures.numbers(img)
    ao = np.where(a[..., 3] > 0, a[..., 0], 1.0)
    textures.glow(m, "place")
    img = textures.blank("place", n)
    textures.bake([o["body"]], img, "EMIT", 1)
    p = textures.numbers(img)[..., :3] - 20
    rough = 0.36 + 0.14 * textures.clouds(p, 2.5, 5) + 0.05 * np.clip((1.6 - p[..., 2]) / 0.8, 0, 1)
    if hasattr(wagon, "rough"):  # a wagon with cloth or other surfaces that shine less
        rough = wagon.rough(rough)
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    textures.connect(m, textures.picture("paint", np.ones((256, 256, 3), np.float32) * textures.srgb(PLAIN), folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"),
                     textures.picture("paint_normal", wagon.relief().picture(), folder, kind="JPEG"))


def underframe(o, folder):
    """Colours and shadows of everything that is not `paint`."""
    m = bpy.data.materials[UNDER]
    parts = [o[k] for k in ("equipment", "frame") if k in o]
    layers = {}
    img = textures.blank("ao", ATLAS)
    textures.bake(parts, img, "AO", 24)
    # The wheels turn, so only their own shadows are baked.
    textures.bake([o["axle"]], img, "AO", 24, others_visible=False)
    layers["ao"] = textures.numbers(img)
    for what in ("tint", "metal", "place", "normal"):
        textures.glow(m, what)
        img = textures.blank(what, ATLAS)
        textures.bake(parts + [o["axle"]], img, "EMIT", 1)
        layers[what] = textures.numbers(img)
        bpy.data.images.remove(img)
    ao = np.where(layers["ao"][..., 3] > 0, layers["ao"][..., 0], 1.0)
    p, up = layers["place"][..., :3] - 20, layers["normal"][..., 2] - 1
    tint, metal = layers["tint"][..., :3], layers["metal"][..., 0]
    big, fine = textures.clouds(p, 3.0, 1), textures.clouds(p, 22.0, 2)
    # Only a little: the game adds the dirt.
    low = np.clip((1.25 - p[..., 2]) / 1.1, 0, 1)
    dust = np.clip((big * 1.5 - 0.35) * 0.28 * low + np.clip(up, 0, 1) * 0.12 * (0.4 + fine), 0, 0.4)
    dust *= np.clip(1.15 - tint.max(-1) * 1.2, 0.25, 1)
    brown = np.array([0.105, 0.076, 0.054])
    colour = tint * (0.84 + 0.32 * fine[..., None]) * (0.55 + 0.45 * ao[..., None])
    colour = colour * (1 - dust[..., None]) + brown * dust[..., None] * (0.7 + 0.6 * fine[..., None])
    colour *= (0.72 + 0.28 * np.clip(ao * 1.6, 0, 1))[..., None]
    metal = np.clip(metal * (1 - dust * 0.8), 0, 1)
    rough = np.clip(0.52 + 0.18 * fine + 0.35 * dust - 0.22 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm, folder, kind="JPEG"))


def main(name, model, folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    wagon = load(name)
    o = objects(wagon, model)
    os.makedirs(folder, exist_ok=True)
    if "body" in o:
        overlap(o["body"])
    if "load" in o:
        # wagon.py has load(): colour (linear), roughness and normal map of a picture that repeats, rows from the bottom
        colour, rough, normal = wagon.load()
        orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough)], 2)
        textures.connect(bpy.data.materials["load"], textures.picture("load", textures.srgb(colour), folder, True, "JPEG"), textures.picture("load_orm", orm, folder, kind="JPEG"), textures.picture("load_normal", normal, folder, kind="JPEG"))
    if not quick:
        unwrap([o[k] for k in ("equipment", "frame", "axle") if k in o], ATLAS)
        print("SECONDS", round(time.time() - start))
        if "body" in o:
            paint(wagon, o, folder)
        print("SECONDS", round(time.time() - start))
        underframe(o, folder)
        print("SECONDS", round(time.time() - start))
    else:
        m = bpy.data.materials[UNDER]
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        if "body" in o:
            textures.connect(bpy.data.materials["paint"], None, None, textures.picture("paint_normal", wagon.relief().picture(), folder, kind="JPEG"))
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{model}.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], args[1], args[2], "quick" in args)
