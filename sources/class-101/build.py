"""Makes the class 101.

blender --background --factory-startup --python-exit-code 1 --python build.py -- <folder for the results> [quick]

The folder gets class-101.blend, model.glb and the textures. `quick` leaves out the textures, which take minutes.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import body
import bogie
import ends
import roof
import scene
import textures
from measures import *
from shapes import *

UNDER, GLASS = "underframe", ("glass", "lamp_glass")


def shapes():
    """All parts, each of them divided into what has the texture `underframe` and the rest."""
    end = Mesh()
    body.build(end)
    ends.build(end)
    roof.cab_top(end)
    end.extend(room())
    whole = Mesh()
    for m in (None, TURN):
        whole.extend(end, m)
    roof.build(whole)
    ends.under(whole)
    frame, axle = Mesh(), Mesh()
    bogie.frame(frame)
    bogie.wheelset(axle)
    return whole, frame, axle


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def room():
    """The empty cab: walls that one sees through the windows."""
    m = Mesh()
    x, z0, z1, y1 = 1.33, 1.62, 3.74, CAB_END - 0.03
    y0 = lambda z: body.front_y(z) + 0.16
    zs = [z0, 2.0, 2.56]
    for s in (-1, 1):
        p = [V(s * x, y1, z0), V(s * x, y0(z0) + 0.45, z0), V(s * x, y0(2.6) + 0.40, 2.60)]
        q = [V(s * x, y1, z0), V(s * x, -8.0, z0), V(s * x, -8.0, 2.62), V(s * x, y1, 2.62)]
        m.add(q if s < 0 else q[::-1], "interior")
        q = [V(s * x, y1, 2.62), V(s * x, -7.03, 2.62), V(s * x, -7.03, 3.30), V(s * x, y1, 3.30)]
        m.add(q if s < 0 else q[::-1], "interior")
        q = [V(s * 1.0, y1, z1), V(s * x, y1, 3.30), V(s * x, -7.55, 3.30), V(s * 1.0, -7.75, z1)]
        m.add(q if s < 0 else q[::-1], "interior")
    m.add([V(-x, y1, z0), V(x, y1, z0), V(x, -8.4, z0), V(-x, -8.4, z0)][::-1], "interior")
    m.add([V(-x, y1, z0), V(x, y1, z0), V(x, y1, 3.3), V(1.0, y1, z1), V(-1.0, y1, z1), V(-x, y1, 3.3)], "interior")
    m.add([V(-1.0, y1, z1), V(1.0, y1, z1), V(1.0, -7.75, z1), V(-1.0, -7.75, z1)], "interior")
    # A plain desk
    m.box((-1.25, -8.45, 1.65), (1.25, -7.85, 2.42), "interior")
    return m


def objects():
    whole, frame, axle = shapes()
    n = [whole.triangles(), frame.triangles(), axle.triangles()]
    print("TRIANGLES body", n[0], "bogie", n[1], "wheelset", n[2], "file", sum(n), "all", n[0] + 2 * n[1] + 4 * n[2])
    kinds = {}
    for f in whole.faces:
        kinds[f[2]] = kinds.get(f[2], 0) + len(f[0]) - 2
    print("TRIANGLES of the body by material", kinds)
    o = {
        "body": scene.make("body", only(whole, lambda m: m == "paint"), textures.place),
        "equipment": scene.make("equipment", only(whole, lambda m: m == UNDER)),
        "fittings": scene.make("fittings", only(whole, lambda m: m not in ("paint", UNDER, *GLASS))),
        # Of its own, because glass must not cast shadows
        "glass": scene.make("glass", only(whole, lambda m: m in GLASS)),
    }
    parts = {"frame": (only(frame, lambda m: m == UNDER), 0, 0), "cables": (only(frame, lambda m: m != UNDER), 0, 0),
             "axle_1": (axle, -WHEELBASE / 2, WHEEL), "axle_2": (axle, WHEELBASE / 2, WHEEL)}
    for name, y, turned in (("front", -PIVOTS / 2, 0.0), ("rear", PIVOTS / 2, math.pi)):
        b = scene.empty(f"bogie_{name}", (0, y, 0), turned)
        for part, (shape, py, pz) in parts.items():
            # Bogies and wheelsets share their meshes.
            kind = part.split("_")[0]
            called = f"axle_{name}_{part[-1]}" if kind == "axle" else f"{part}_{name}"
            if kind in o:
                other = bpy.data.objects.new(called, o[kind].data)
                bpy.context.collection.objects.link(other)
                other.location, other.parent = (0, py, pz), b
            else:
                o[kind] = scene.make(called, shape, parent=b, location=(0, py, pz))
    bpy.context.view_layer.update()
    return o


def unwrap(parts, what="UNWRAPPED", size=4096):
    """One layout without overlaps for all of these parts."""
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0005, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    area = world = 0
    for o in parts:
        uv, p = o.data.uv_layers.active.uv, o.data
        p.calc_loop_triangles()
        for t in p.loop_triangles:
            a, b, c = (np.array(uv[i].vector) for i in t.loops)
            area += abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]) / 2
            world += t.area
    print(f"{what} {area:.0%} of the texture used, {math.sqrt(area / world) * size:.0f} pixels for a metre")


ATLAS = 4096


def paint(o, folder):
    """The pictures of `paint`: one plain colour, the joints as a normal map, and baked shadows."""
    m = bpy.data.materials["paint"]
    n = 2048
    img = textures.blank("ao", n)
    textures.bake([o], img, "AO", 48)
    a = textures.numbers(img)
    ao = np.where(a[..., 3] > 0, a[..., 0], 1.0)
    textures.glow(m, "place")
    img2 = textures.blank("place", n)
    textures.bake([o], img2, "EMIT", 1)
    p = textures.numbers(img2)[..., :3] - 20
    rough = 0.30 + 0.10 * textures.clouds(p, 2.5, 5) + 0.05 * np.clip((1.6 - p[..., 2]) / 0.8, 0, 1)
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    grey = textures.srgb(np.array([0.60, 0.61, 0.62]))
    colour = np.ones((textures.SIZE, textures.SIZE, 3), np.float32) * grey
    textures.connect(m, textures.picture("paint", colour, folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"), textures.picture("paint_normal", textures.seams(), folder))


def underframe(o, folder):
    """Colours, dust and shadows of everything below the body and on the roof."""
    m = bpy.data.materials[UNDER]
    parts = [o["equipment"], o["frame"]]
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
        print("BAKED", what)
    ao = np.where(layers["ao"][..., 3] > 0, layers["ao"][..., 0], 1.0)
    p, up = layers["place"][..., :3] - 20, layers["normal"][..., 2] - 1
    tint, metal = layers["tint"][..., :3], layers["metal"][..., 0]
    big, fine = textures.clouds(p, 3.0, 1), textures.clouds(p, 22.0, 2)
    low = np.clip((1.25 - p[..., 2]) / 1.1, 0, 1)
    # Brake dust from below, settled dust on what faces up, less on bright paint
    dust = np.clip((big * 1.5 - 0.35) * (0.08 + 0.30 * low) + np.clip(up, 0, 1) * 0.18 * (0.4 + fine), 0, 0.5)
    bright = tint.max(-1)
    dust *= np.clip(1.15 - bright * 1.2, 0.25, 1)
    brown = np.array([0.105, 0.080, 0.060])
    colour = tint * (0.82 + 0.36 * fine[..., None]) * (0.55 + 0.45 * ao[..., None])
    colour = colour * (1 - dust[..., None]) + brown * dust[..., None] * (0.7 + 0.6 * fine[..., None])
    # Edges and corners collect dirt.
    colour *= (0.72 + 0.28 * np.clip(ao * 1.6, 0, 1))[..., None]
    metal = np.clip(metal * (1 - dust * 0.8), 0, 1)
    rough = np.clip(0.50 + 0.18 * fine + 0.35 * dust - 0.22 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm, folder, kind="JPEG"))


def main(folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects()
    os.makedirs(folder, exist_ok=True)
    textures.connect(bpy.data.materials["mesh"], textures.picture("mesh", textures.srgb(textures.mesh()), folder, True))
    textures.connect(bpy.data.materials["buffer"], textures.picture("buffer", textures.srgb(textures.buffers()), folder, True))
    if not quick:
        unwrap([o["equipment"], o["frame"], o["axle"]])
        print("SECONDS", round(time.time() - start))
        # What is transparent casts no shadow.
        for hidden in [o["fittings"], o["glass"]]:
            hidden.hide_render = True
        paint(o["body"], folder)
        print("SECONDS", round(time.time() - start))
        underframe(o, folder)
        for p in bpy.context.scene.objects:
            p.hide_render = False
        print("SECONDS", round(time.time() - start))
    else:
        m = bpy.data.materials[UNDER]
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "class-101.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], "quick" in args)
