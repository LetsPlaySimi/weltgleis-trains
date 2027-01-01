"""Makes the three cars of the class 620: driving car A, middle car C (class 621) and driving car B.

blender --background --factory-startup --python-exit-code 1 --python build.py -- a|b|c <folder for the results> [quick]

The folder gets <car>.blend, model.glb and the textures. `quick` does not bake the textures, because that is slow.
"""
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import bogie
import cab
import front
import interior
import roof
import scene
import shell
import textures
from measures import *
from shapes import *
from sheet import SIZE, SWATCH

UNDER, GLASS = "underframe", ("glass", "windscreen", "lamp_glass")
BRIGHTEST = 1.3
# Which bogies have a gearbox, and where the engines are: -1 for the front, 1 for the rear [2]
POWERED = {"a": (True, False), "b": (True, True), "c": (False, True)}
ENGINES = {"a": (-1,), "b": (-1, 1), "c": (1,)}
ATLAS = 4096


def shapes(car):
    """All parts: the body and what is inside."""
    whole, inside = Mesh(), Mesh()
    start = SEAM if car != "c" else -(END - shell.BEVEL)
    half = Mesh()
    shell.side(half, car, start)
    shell.roof(half, start)
    shell.below(half, car, 11.9)
    whole.extend(half)
    whole.extend(half, MIRROR_X)
    for s in (-1, 1):
        (shell.engine if s in ENGINES[car] else shell.tanks)(whole, s)
    end = Mesh()
    shell.end_wall(end)
    whole.extend(end)
    if car == "c":
        whole.extend(end, TURN)
    else:
        front.build(whole)
    roof.build(whole, car, start)
    interior.build(inside, car, start)
    if car != "c":
        whole, inside = (Mesh().extend(m, move(0, SHIFT, 0)) for m in (whole, inside))
    return whole, inside


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects(car):
    whole, inside = shapes(car)
    shift = SHIFT if car != "c" else 0.0
    # What you see through the windows is a part of the inside, also where the shell made it.
    inside.extend(only(whole, lambda m: m in scene.INSIDE))
    whole = only(whole, lambda m: m not in scene.INSIDE)
    o = {
        "body": scene.make("body", only(whole, lambda m: m == "paint"), lambda i, p, k: textures.place(i, p, k, shift)),
        "equipment": scene.make("equipment", only(whole, lambda m: m == UNDER)),
        "fittings": scene.make("fittings", only(whole, lambda m: m not in ("paint", UNDER, *GLASS))),
        # An object of its own, because glass must not cast shadows
        "glass": scene.make("glass", only(whole, lambda m: m in GLASS)),
        "inside": scene.make("inside", inside),
    }
    n = 0
    if car != "c":
        base, parts, o["sheet"], o["flat"] = cab.build(SHIFT)
        n = base.triangles() + sum(p[1].triangles() for p in parts)
        driver(o, base, parts)
    place = (SIGN_PLACE if car == "c" else -SIGN_PLACE)
    for s in (1, -1):
        scene.make("sign_side", shell.sign(s, place), location=(0, shift, 0))
    if car != "c":
        scene.make("sign_front", front.sign(), location=(0, shift, 0))
    frames, axles, bogies = {}, {}, 0
    for i, (name, y, turned) in enumerate((("front", -PIVOTS / 2, 0.0), ("rear", PIVOTS / 2, math.pi))):
        powered, leading = POWERED[car][i], i == 0 and car != "c"
        b = scene.empty(f"bogie_{name}", (0, y + shift, 0), turned)
        if (powered, leading) not in frames:
            f = Mesh()
            bogie.frame(f, powered, leading)
            frames[powered, leading] = f
        f = frames[powered, leading]
        bogies += f.triangles()
        o[f"frame_{name}"] = scene.make(f"frame_{name}", only(f, lambda m: m == UNDER), parent=b)
        scene.make(f"cables_{name}", only(f, lambda m: m != UNDER), parent=b)
        for k, py in ((1, -WHEELBASE / 2), (2, WHEELBASE / 2)):
            called = f"axle_{name}_{k}"
            if powered not in axles:
                a = Mesh()
                bogie.wheelset(a, powered)
                axles[powered] = scene.make(called, a, parent=b, location=(0, py, WHEEL))
                o[f"axle_{powered}"] = axles[powered]
                axles[powered]["triangles"] = a.triangles()
            else:
                # Wheelsets share their mesh.
                other = bpy.data.objects.new(called, axles[powered].data)
                bpy.context.collection.objects.link(other)
                other.location, other.parent = (0, py, WHEEL), b
            bogies += axles[powered]["triangles"]
    bpy.context.view_layer.update()
    print("TRIANGLES body", whole.triangles(), "inside", inside.triangles(), "cab", n, "bogies", bogies, "drawn", whole.triangles() + inside.triangles() + n + bogies)
    count = {}
    for f in whole.faces + inside.faces:
        count[f[2]] = count.get(f[2], 0) + len(f[0]) - 2
    print("MATERIALS", dict(sorted(count.items(), key=lambda q: -q[1])))
    return o


def driver(o, base, parts):
    """The cab. The game knows its parts by their names."""
    empty = scene.empty("cab_front", (0, 0, 0))
    o["cab"] = scene.make("cab_room", only(base, lambda m: m in scene.CAB), parent=empty)
    o["cab_parts"] = [scene.make("cab_fixed", only(base, lambda m: m not in scene.CAB), parent=empty)]
    for name, shape, place in parts:
        p = scene.make(name, shape, parent=empty)
        p.matrix_local = place
        o["cab_parts"].append(p)
    o["cab_parts"].append(scene.empty("driver_eye", (EYE[0], EYE[1] + SHIFT, EYE[2]), parent=empty))


def unwrap(parts, what, size):
    """One layout without overlaps for all of these parts."""
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0008, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    area = world = 0
    for o in parts:
        uv, p = o.data.uv_layers.active.uv, o.data
        p.calc_loop_triangles()
        for t in p.loop_triangles:
            a, b, c = (np.array(uv[i].vector) for i in t.loops)
            area += abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]) / 2
            world += t.area
    print(f"{what} {area:.0%} of the texture is used, {math.sqrt(area / world) * size:.0f} pixels for one meter")


def plain(car):
    """The color of the model without a livery: light gray, with a darker roof and lower edge."""
    n = textures.SIZE
    body, dark = (textures.srgb(np.array(c)).astype(np.float32) for c in ((0.62, 0.63, 0.63), (0.115, 0.125, 0.130)))
    colour = np.ones((n, n, 3), np.float32) * dark
    for rows, columns, x, y, z, which in textures.regions(car):
        c = np.ones((*x.shape, 3), np.float32) * (dark if which == "end" else body)
        c[z < SOLE] = dark
        if which == "front":
            c[(z > 3.50) & (np.abs(x) < 1.04)] = dark
        colour[rows, columns] = c
    if car != "c":
        j = np.clip(textures.joints(car, True) * 2, 0, 1)[..., None]
        colour = colour * (1 - j) + 0.02 * j
    return colour[::-1]


def paint(o, folder, car):
    """The pictures of `paint`: plain colors, the joints as a normal map, and baked shadows."""
    m = bpy.data.materials["paint"]
    n = 2048
    img = textures.blank("ao", n)
    textures.bake([o], img, "AO", 48)
    a = textures.numbers(img)
    ao = np.where(a[..., 3] > 0, a[..., 0], 1.0)
    # Small gray parts share their place in the picture, so they cannot have baked shadows.
    u0, v0, u1, v1 = (q // 2 for q in textures.PLAIN)
    ao[n - v1:n - v0, u0:u1] = 1.0
    textures.glow(m, "place")
    img2 = textures.blank("place", n)
    textures.bake([o], img2, "EMIT", 1)
    p = textures.numbers(img2)[..., :3] - 20
    rough = 0.28 + 0.10 * textures.clouds(p, 2.5, 5) + 0.05 * np.clip((1.6 - p[..., 2]) / 0.8, 0, 1)
    base = plain(car)
    # The gray of roof and skirt is duller, so that it does not shine like metal below the sky.
    rough += 0.20 * (base[::2, ::2].mean(2) < 0.45)
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    textures.connect(m, textures.picture("paint", base, folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"), textures.picture("paint_normal", textures.seams(car), folder))


def underframe(o, folder):
    """Colors and shadows of all parts below the body and on the roof. There is no dirt: the game adds it."""
    m = bpy.data.materials[UNDER]
    parts = [o["equipment"], o["frame_front"], o["frame_rear"]]
    wheels = [v for k, v in o.items() if k.startswith("axle_")]
    layers = {}
    n = ATLAS // 2
    img = textures.blank("ao", n)
    textures.bake(parts, img, "AO", 32)
    # The wheels turn, so only their own shadows are baked.
    for w in wheels:
        textures.bake([w], img, "AO", 32, others_visible=False)
    layers["ao"] = textures.numbers(img)
    for what in ("tint", "metal", "place"):
        textures.glow(m, what)
        img = textures.blank(what, n)
        textures.bake(parts + wheels, img, "EMIT", 1)
        layers[what] = textures.numbers(img)
    ao = np.where(layers["ao"][..., 3] > 0, layers["ao"][..., 0], 1.0)
    p = layers["place"][..., :3] - 20
    tint, metal = layers["tint"][..., :3], layers["metal"][..., 0]
    big, fine_ = textures.clouds(p, 3.0, 1), textures.clouds(p, 22.0, 2)
    colour = tint * (0.90 + 0.12 * fine_[..., None] + 0.08 * big[..., None]) * (0.55 + 0.45 * ao[..., None])
    rough = np.clip(0.48 + 0.18 * fine_ + 0.10 * big - 0.20 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm, folder, kind="JPEG"))


MADE = {}


def fine(folder, names, shade=None):
    """The surfaces inside: pictures that repeat, and the shadows of the whole room."""
    for name in names:
        which = scene.TILED[name][0]
        if which not in MADE:
            tone, rough, metal, normal = textures.FINE[which](512)
            # A picture cannot hold values above 1. Thus the picture is darker and the color is lighter.
            grey = textures.srgb(np.clip(tone / BRIGHTEST, 0, 1))
            orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough) if metal is None else metal], 2)
            MADE[which] = (textures.picture(f"in_{which}", grey, folder, True, "JPEG"), textures.picture(f"in_{which}_orm", orm, folder, kind="JPEG"), textures.picture(f"in_{which}_normal", normal, folder, kind="JPEG"))
        factor = [min(c * BRIGHTEST, 1.0) for c in scene.MATERIALS[name][0]]
        if name in bpy.data.materials:
            textures.connect(scene.material(name), *MADE[which], factor, shade)


def passengers():
    return [n for n in scene.TILED if n not in scene.CAB]


def room(o, folder, what, names, near, dark, picture):
    """The shadows of a room, in the second UV map. `near`: how far corners reach. `dark`: how light it is where no sky comes in."""
    me = o[what].data
    me.uv_layers.new(name="shade")
    me.uv_layers.active = me.uv_layers["shade"]
    n = 2048
    unwrap([o[what]], what.upper(), n)
    light = bpy.context.scene.world.light_settings
    layers = {}
    for kind, far, samples in (("ao", near, 48), ("open", 30, 64)):
        img = textures.blank(kind, n)
        light.distance = far
        textures.bake([o[what]], img, "AO", samples)
        layers[kind] = textures.numbers(img)
    used = layers["ao"][..., 3] > 0
    ao, sky = np.where(used, layers["ao"][..., 0], 1.0), np.where(used, layers["open"][..., 0], 0.5)
    print("SKY", what, round(float(sky[used].mean()), 2))
    # Light walls reflect most of the light, so the room is not as dark as the sky alone makes it.
    shade = np.clip(dark + 1.2 * sky, 0, 1) * (0.45 + 0.55 * ao)
    for l in me.uv_layers:
        l.active_render = l.name == "UVMap"
    me.uv_layers.active = me.uv_layers["UVMap"]
    fine(folder, names, textures.picture(picture, shade, folder, kind="JPEG"))


PANEL_SHADE = 0.72


def panel(o, folder, shade=None):
    """The panels of the cab. Without baked shadows, all of them have the same shade."""
    s = o["sheet"]
    rough, metal, normal = s.finish()
    h, w = rough.shape
    half = lambda a: a.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    dim = np.full((h // 2, w // 2), PANEL_SHADE, np.float32) if shade is None else shade[::-1]
    orm = np.stack([dim, half(rough), half(metal)], 2)
    textures.connect(bpy.data.materials["cab_panel"], textures.picture("cab_panel", s.image[::-1], folder, True), textures.picture("cab_panel_orm", orm[::-1], folder, kind="JPEG"), textures.picture("cab_panel_normal", normal[::-1], folder, kind="JPEG"))


def panel_shadows(o):
    """The shadows of the levers and buttons on the panels. The picture has the places of the sheet."""
    img = bpy.data.images.new("contact", SIZE[0] // 2, SIZE[1] // 2, alpha=True, float_buffer=True, is_data=True)
    img.generated_color = (0, 0, 0, 0)
    bpy.context.scene.world.light_settings.distance = 0.09
    # The faces of the buttons have the same places as the panel below them. Without this, those places are black.
    for p in o["cab_parts"]:
        p.hide_render = p.name.startswith("button") or "_key_" in p.name
    for i, shape in enumerate(o["flat"]):
        # First the panels, then the pieces that lie on them
        t = scene.make(f"flat_{i}", shape)
        for v in t.data.vertices:
            v.co += v.normal * 0.0006
        textures.bake([t], img, "AO", 64)
        bpy.data.objects.remove(t)
    a = textures.numbers(img)
    shade = PANEL_SHADE * np.where(a[..., 3] > 0, 0.30 + 0.70 * a[..., 0], 1.0)
    shade[:SWATCH // 2] = 0.70  # the plain colors of small parts
    return shade


def main(car, folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects(car)
    os.makedirs(folder, exist_ok=True)
    if not quick:
        unwrap([v for k, v in o.items() if k == "equipment" or k.startswith(("frame_", "axle_"))], "UNDERFRAME", ATLAS // 2)
        # Transparent parts cast no shadow.
        rooms = [o["inside"], *([o["cab"], *o["cab_parts"]] if car != "c" else [])]
        for hidden in (o["fittings"], o["glass"], *rooms):
            hidden.hide_render = True
        paint(o["body"], folder, car)
        print("SECONDS", round(time.time() - start), flush=True)
        underframe(o, folder)
        print("SECONDS", round(time.time() - start), flush=True)
        for p in rooms:
            p.hide_render = False
        room(o, folder, "inside", passengers(), 0.5, 0.55, "inside_shade")
        if car != "c":
            room(o, folder, "cab", list(scene.CAB), 0.4, 0.62, "cab_shade")
            panel(o, folder, panel_shadows(o))
        for p in bpy.context.scene.objects:
            p.hide_render = False
        print("SECONDS", round(time.time() - start), flush=True)
    else:
        fine(folder, scene.TILED)
        if car != "c":
            panel(o, folder)
        textures.connect(bpy.data.materials["paint"], textures.picture("paint", plain(car), folder, True), None, textures.picture("paint_normal", textures.seams(car), folder))
        m = bpy.data.materials[UNDER]
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{car}.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], args[1], "quick" in args)
