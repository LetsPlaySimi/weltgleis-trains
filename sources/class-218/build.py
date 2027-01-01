"""Makes the class 218.

blender --background --factory-startup --python-exit-code 1 --python build.py -- <folder for the results> [quick]

The folder gets class-218.blend, model.glb and the textures. `quick` leaves out the textures, which take minutes.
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


WITH_CAB = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "desk.py"))
if WITH_CAB:
    import desk
    import fine
    from sheet import SWATCH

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
    whole, one = Mesh(), Mesh()
    body.end(one)
    ends.end(one)
    for m in (None, TURN):
        whole.extend(one, m)
    body.sides(whole)
    body.behind(whole)
    if not WITH_CAB:
        body.bulkheads(whole)
    roof.build(whole)
    ends.below(whole)
    frame, axle = Mesh(), Mesh()
    bogie.frame(frame)
    bogie.wheelset(axle)
    return whole, frame, axle


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects():
    whole, frame, axle = shapes()
    count()
    base, inside, sheet, flat = desk.build() if WITH_CAB else (Mesh(), [], None, None)
    # Meshes that are used more than once count only once in the file, but the game draws all of them.
    n = [whole.triangles(), base.triangles() + sum(p[1].triangles() for p in inside), frame.triangles(), axle.triangles()]
    print("TRIANGLES body", n[0], "cab", n[1], "bogie", n[2], "wheelset", n[3], "file", sum(n), "all", n[0] + 2 * (n[1] + n[2]) + 4 * n[3])
    o = {
        "body": scene.make("body", only(whole, lambda m: m == "paint"), textures.place),
        "equipment": scene.make("equipment", only(whole, lambda m: m == UNDER)),
        "fittings": scene.make("fittings", only(whole, lambda m: m not in ("paint", UNDER, *GLASS))),
        # Of its own, because glass must not cast shadows
        "glass": scene.make("glass", only(whole, lambda m: m in GLASS)),
        "sheet": sheet, "flat": flat,
    }
    if WITH_CAB:
        cabs(o, base, inside)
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


def cabs(o, base, parts):
    """The cab at the front, and the same turned round at the rear. The game knows their parts by their names."""
    front, rear = scene.empty("cab_front", (0, 0, 0)), scene.empty("cab_rear", (0, 0, 0), math.pi)
    o["cab"] = scene.make("cab_room", only(base, lambda m: m in scene.TILED), parent=front)
    o["cab_parts"] = [scene.make("cab_fixed", only(base, lambda m: m not in scene.TILED), parent=front)]
    for name, shape, place in parts:
        p = scene.make(name, shape, parent=front)
        p.matrix_local = place
        o["cab_parts"].append(p)
    o["cab_parts"].append(scene.empty("driver_eye", EYE, parent=front))
    o["cab_rear"] = []
    for p in [o["cab"], *o["cab_parts"]]:
        other = p.copy()
        bpy.context.collection.objects.link(other)
        other.parent = rear
        o["cab_rear"].append(other)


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
    colour = textures.grilles(np.ones((textures.SIZE, textures.SIZE, 3), np.float32) * textures.srgb(PLAIN))[::-1]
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


def surfaces(folder, shade=None):
    """The surfaces of the cab: pictures that repeat, and the shadows of the whole room."""
    made = {}
    for name, (which, _) in scene.TILED.items():
        if name not in bpy.data.materials:
            continue
        if which not in made:
            tone, rough, metal, normal = fine.FINE[which]()
            # Lighter than 1 does not fit into a picture, so all of it is darker and the colour lighter.
            grey = textures.srgb(np.clip(tone / BRIGHTEST, 0, 1))
            orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough) if metal is None else metal], 2)
            made[which] = (textures.picture(f"cab_{which}", grey, folder, True, "JPEG"), textures.picture(f"cab_{which}_orm", orm, folder, kind="JPEG"), textures.picture(f"cab_{which}_normal", normal, folder, kind="JPEG"))
        factor = [min(c * BRIGHTEST, 1.0) for c in scene.MATERIALS[name][0]]
        textures.connect(bpy.data.materials[name], *made[which], factor, shade)


BRIGHTEST = 1.3


def panel(o, folder, shade=None):
    """The black panels. Without baked shadows everything has the same."""
    s = o["sheet"]
    rough, metal, normal = s.finish()
    h, w = rough.shape
    half = lambda a: a.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    dim = np.full((h // 2, w // 2), PANEL_SHADE, np.float32) if shade is None else shade[::-1]
    orm = np.stack([dim, half(rough), half(metal)], 2)
    textures.connect(bpy.data.materials["cab_panel"], textures.picture("cab_panel", s.image[::-1], folder, True), textures.picture("cab_panel_orm", orm[::-1], folder, kind="JPEG"), textures.picture("cab_panel_normal", normal[::-1], folder, kind="JPEG"))


PANEL_SHADE = 0.62


def room(o, folder):
    """Shadows and dirt of the cab."""
    me = o["cab"].data
    # The first UV map is for the fine textures, the second for this.
    me.uv_layers.new(name="shade")
    me.uv_layers.active = me.uv_layers["shade"]
    unwrap([o["cab"]], "CAB", 2048)
    layers = {}
    light = bpy.context.scene.world.light_settings
    for what in ("ao", "open", "place", "normal"):
        img = textures.blank(what, 2048)
        if what in ("ao", "open"):
            # Dirt and shade in the corners, and how much of the sky comes in through the windows
            light.distance = 0.4 if what == "ao" else 30
            textures.bake([o["cab"]], img, "AO", 96)
        else:
            for name in (n for n in scene.TILED if n in bpy.data.materials):
                textures.glow(bpy.data.materials[name], what)
            textures.bake([o["cab"]], img, "EMIT", 1)
        layers[what] = textures.numbers(img)
    used = layers["ao"][..., 3] > 0
    ao = np.where(used, layers["ao"][..., 0], 1.0)
    p, up = layers["place"][..., :3] - 20, layers["normal"][..., 2] - 1
    sky = np.where(used, layers["open"][..., 0], 0.5)
    print("SKY", round(float(sky[used].mean()), 2))
    # Dirt stays in the corners, and on the floor where nobody walks. Hands leave some around the doors.
    big, mid = textures.clouds(p, 4.0, 1), textures.clouds(p, 14.0, 2)
    dirt = np.clip(1.25 * (1 - ao) * (0.35 + big), 0, 0.7) + np.clip(up, 0, 1) * 0.16 * np.clip(big + mid - 0.85, 0, 1)
    hands = np.exp(-(((np.abs(p[..., 1]) - 7.05) / 0.12) ** 2) - ((p[..., 2] - 2.4) / 0.35) ** 2) * (np.abs(p[..., 0]) > 1.3)
    dirt += 0.14 * hands * mid
    # Light walls throw most of the light on, so it does not get as dark as the sky alone would leave it.
    shade = np.clip(0.74 + 0.9 * sky, 0, 1) * (0.55 + 0.45 * ao) * (1 - np.clip(dirt, 0, 0.7) * 0.6)
    for l in me.uv_layers:
        l.active_render = l.name == "UVMap"
    me.uv_layers.active = me.uv_layers["UVMap"]
    surfaces(folder, textures.picture("cab_shade", shade, folder, kind="JPEG"))


def panel_shadows(o):
    """What the levers and buttons keep from the panels. The picture has the places of the sheet."""
    img = bpy.data.images.new("contact", 2048, 1024, alpha=True, float_buffer=True, is_data=True)
    img.generated_color = (0, 0, 0, 0)
    bpy.context.scene.world.light_settings.distance = 0.09
    # The faces of the buttons have the same places as the panel below them, which would be black.
    for p in o["cab_parts"]:
        p.hide_render = p.name.startswith("button") or "_key_" in p.name
    for i, shape in enumerate(o["flat"]):
        # First the panels, then what lies on them.
        t = scene.make(f"flat_{i}", shape)
        for v in t.data.vertices:
            v.co += v.normal * 0.0004
        textures.bake([t], img, "AO", 64)
        bpy.data.objects.remove(t)
    a = textures.numbers(img)
    shade = PANEL_SHADE * np.where(a[..., 3] > 0, 0.25 + 0.75 * a[..., 0], 1.0)
    # The panels at the side and at the rear are further from the windscreen but not below its edge. Small parts stand out of the panels.
    shade[:SWATCH // 2] = 0.70
    return shade


def main(folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects()
    os.makedirs(folder, exist_ok=True)
    overlap(o["body"])
    textures.connect(bpy.data.materials["wire"], textures.picture("wire", textures.srgb(textures.wire()), folder, True))
    textures.connect(bpy.data.materials["buffer"], textures.picture("buffer", textures.srgb(textures.buffers()), folder, True))
    if not quick:
        unwrap([o["equipment"], o["frame"], o["axle"]])
        print("SECONDS", round(time.time() - start))
        # What is transparent casts no shadow; the cab would only cost time.
        inside = [o["cab"], *o["cab_parts"], *o["cab_rear"]] if WITH_CAB else []
        for hidden in [o["glass"], *inside]:
            hidden.hide_render = True
        paint(o["body"], folder)
        print("SECONDS", round(time.time() - start))
        underframe(o, folder)
        outside = [p for p in bpy.context.scene.objects if p not in inside]
        for p in bpy.context.scene.objects:
            p.hide_render = p in outside or p in o["cab_rear"]
        if WITH_CAB:
            room(o, folder)
            panel(o, folder, panel_shadows(o))
        for p in bpy.context.scene.objects:
            p.hide_render = False
        print("SECONDS", round(time.time() - start))
    else:
        if WITH_CAB:
            surfaces(folder)
            panel(o, folder)
        m = bpy.data.materials[UNDER]
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        textures.connect(bpy.data.materials["paint"], None, None, textures.picture("paint_normal", textures.seams(), folder))
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "class-218.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], "quick" in args)
