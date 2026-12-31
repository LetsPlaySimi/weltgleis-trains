"""Makes the class 245.

blender --background --factory-startup --python-exit-code 1 --python build.py -- <folder for the results> [quick]

The folder gets class-245.blend, model.glb and the textures. `quick` leaves out the textures, which take minutes.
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


def count():
    """Where the triangles are."""
    import inspect
    n = {}
    for module in (body, ends, roof, bogie):
        for name, f in inspect.getmembers(module, inspect.isfunction):
            if f.__module__ == module.__name__ and list(inspect.signature(f).parameters) == ["m"]:
                m = Mesh()
                f(m)
                n[f"{module.__name__}.{name}"] = m.triangles()
    print("COUNT", ", ".join(f"{k} {v}" for k, v in sorted(n.items(), key=lambda q: -q[1])[:34]))


def shapes():
    """All parts, each of them divided into what has the texture `underframe` and the rest."""
    end = Mesh()
    body.end(end)
    ends.end(end)
    roof.cab_top(end)
    room(end)
    whole = Mesh()
    for m in (None, TURN):
        whole.extend(end, m)
    body.sides(whole)
    roof.build(whole)
    ends.below(whole)
    frame, axle = Mesh(), Mesh()
    bogie.frame(frame)
    bogie.wheelset(axle)
    return whole, frame, axle


def room(m):
    """What can be seen through the glass, until there is a real cab."""
    w, z = 1.33, 1.62
    m.add([V(-w, -8.6, z), V(w, -8.6, z), V(w, -6.15, z), V(-w, -6.15, z)], "interior", tint=(0.05, 0.05, 0.05))
    m.add([V(-w, -6.15, z), V(w, -6.15, z), V(1.18, -6.15, 3.45), V(-1.18, -6.15, 3.45)], "interior")
    c = 1.18
    m.add([V(-c, -7.80, 3.45), V(-c, -6.15, 3.45), V(c, -6.15, 3.45), V(c, -7.80, 3.45)], "interior")
    m.box((-1.12, -8.60, z), (1.12, -7.98, 2.42), "interior", 0.05, tint=(0.05, 0.05, 0.05))
    for x in (-0.55, 0.62):
        m.box((x - 0.24, -7.55, 2.05), (x + 0.24, -7.05, 2.17), "interior", 0.05)
        m.box((x - 0.23, -7.10, 2.12), (x + 0.23, -6.98, 2.90), "interior", 0.05)


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects():
    whole, frame, axle = shapes()
    count()
    # Meshes that are used more than once count only once in the file, but the game draws all of them.
    n = [whole.triangles(), frame.triangles(), axle.triangles()]
    print("TRIANGLES body", n[0], "bogie", n[1], "wheelset", n[2], "file", sum(n), "all", n[0] + 2 * n[1] + 4 * n[2])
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
PLAIN = np.array([0.36, 0.366, 0.372])  # the grey without a livery


def overlap(o, n=2048):
    """How much of `paint` belongs to more than one face."""
    count = np.zeros((n, n), np.uint8)
    me = o.data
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
        y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + 0.5
        e = [((q - p)[0] * (y - p[1]) - (q - p)[1] * (x - p[0])) * np.sign(area) for p, q in ((a, b), (b, c), (c, a))]
        count[lo[1]:hi[1], lo[0]:hi[0]] += (np.minimum(np.minimum(*e[:2]), e[2]) > 0.02 * abs(area) ** 0.5)
    print(f"PAINT {(count > 0).mean():.0%} of the texture used, {(count > 1).mean():.3%} more than once")
    return count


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
    colour = np.ones((textures.SIZE, textures.SIZE, 3), np.float32) * textures.srgb(PLAIN)
    textures.connect(m, textures.picture("paint", colour, folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"), textures.picture("paint_normal", textures.seams(), folder))


def underframe(o, folder):
    """Colours and shadows of everything below the body and on the roof."""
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
    # Only a little: the game adds the dirt.
    low = np.clip((1.25 - p[..., 2]) / 1.1, 0, 1)
    dust = np.clip((big * 1.5 - 0.35) * 0.28 * low + np.clip(up, 0, 1) * 0.12 * (0.4 + fine), 0, 0.4)
    dust *= np.clip(1.15 - tint.max(-1) * 1.2, 0.25, 1)
    brown = np.array([0.105, 0.080, 0.060])
    colour = tint * (0.84 + 0.32 * fine[..., None]) * (0.55 + 0.45 * ao[..., None])
    colour = colour * (1 - dust[..., None]) + brown * dust[..., None] * (0.7 + 0.6 * fine[..., None])
    colour *= (0.72 + 0.28 * np.clip(ao * 1.6, 0, 1))[..., None]
    metal = np.clip(metal * (1 - dust * 0.8), 0, 1)
    rough = np.clip(0.48 + 0.18 * fine + 0.35 * dust - 0.22 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm, folder, kind="JPEG"))


def main(folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects()
    os.makedirs(folder, exist_ok=True)
    overlap(o["body"])
    tone, normal = textures.vents()
    textures.connect(bpy.data.materials["vents"], textures.picture("vents", textures.srgb(PLAIN * tone[..., None]), folder, True), None, textures.picture("vents_normal", normal, folder))
    textures.connect(bpy.data.materials["wire"], textures.picture("wire", textures.srgb(textures.wire()), folder, True))
    textures.connect(bpy.data.materials["buffer"], textures.picture("buffer", textures.srgb(textures.buffers()), folder, True))
    if not quick:
        unwrap([o["equipment"], o["frame"], o["axle"]])
        print("SECONDS", round(time.time() - start))
        # What is transparent casts no shadow.
        for hidden in [o["glass"]]:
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
        textures.connect(bpy.data.materials["paint"], None, None, textures.picture("paint_normal", textures.seams(), folder))
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "class-245.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], "quick" in args)
