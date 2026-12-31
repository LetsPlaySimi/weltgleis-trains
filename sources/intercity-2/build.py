"""Makes the coaches of the Intercity 2: first class, second class and the driving trailer, which share nearly everything.

blender --background --factory-startup --python-exit-code 1 --python build.py -- first|second|trailer <folder for the results> [quick]

The folder gets <vehicle>.blend, model.glb and the textures. `quick` leaves out the baked textures, which take minutes.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import bogie
import ends
import interior
import nose
import scene
import shell
import textures
from measures import *
from shapes import *
from sheet import SWATCH

UNDER, GLASS = "underframe", ("glass", "lamp_glass")
BRIGHTEST = 1.3
WITH_CAB = True


def shapes(vehicle):
    """All parts: the body, what is inside, the bogie and the wheelset."""
    trailer = vehicle == "trailer"
    sides = shell.TRAILER if trailer else shell.COACH
    whole, inside, frame, axle = Mesh(), Mesh(), Mesh(), Mesh()
    front = nose.SEAM if trailer else -(END - shell.BEVEL)
    ahead = [(-11.03, -9.30, None, None)] if trailer else [(-COOLER[1], -COOLER[0], -12.50, -11.30)]
    half = {"left": Mesh(), "right": Mesh()}
    for name, m in half.items():
        shell.side(m, sides[name], front)
        shell.roof(m, front, ahead + [(COOLER[0], COOLER[1], 11.12, 12.55)])
        shell.below(m, -11.9 if trailer else -(END - 0.02), SLOPE if trailer else HIGH_SLOPE)
    whole.extend(half["left"])
    whole.extend(half["right"], MIRROR_X)
    rear = Mesh()
    ends.coach_end(rear)
    end = Mesh()
    shell.end_wall(end)
    whole.extend(rear, TURN)
    whole.extend(end)
    ends.boxes(whole, 1)
    box = Mesh()
    ends.box(box)
    whole.extend(box)
    if trailer:
        nose.build(whole)
        ends.boxes(whole, -1)
        ends.trailer_front(whole)
    else:
        whole.extend(rear)
        whole.extend(end, TURN)
        whole.extend(box, TURN)
    interior.build(inside, sides, vehicle, front)
    bogie.frame(frame)
    bogie.wheelset(axle)
    if trailer:
        moved = [Mesh().extend(m, move(0, SHIFT, 0)) for m in (whole, inside)]
        whole, inside = moved
    return whole, inside, frame, axle


def signs(trailer):
    """The displays that the game writes on. Each is an object of its own, and both sides have the same name."""
    shift = SHIFT if trailer else 0.0
    for s in (1, -1):
        scene.make("sign_side", shell.sign(s), location=(0, shift, 0))
    if trailer:
        scene.make("sign_front", nose.sign(), location=(0, shift, 0))


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects(vehicle):
    trailer = vehicle == "trailer"
    whole, inside, frame, axle = shapes(vehicle)
    # What is seen through the windows belongs to the inside, also where the shell made it.
    inside.extend(only(whole, lambda m: m in scene.INSIDE))
    whole = only(whole, lambda m: m not in scene.INSIDE)
    n = [whole.triangles(), inside.triangles(), 0, frame.triangles(), axle.triangles()]
    if trailer and WITH_CAB:
        import cab
        base, parts_, sheet, flat = cab.build(SHIFT)
        n[2] = base.triangles() + sum(p[1].triangles() for p in parts_)
    print("TRIANGLES body", n[0], "inside", n[1], "cab", n[2], "bogie", n[3], "wheelset", n[4], "file", sum(n), "drawn", sum(n[:3]) + 2 * n[3] + 4 * n[4])
    count = {}
    for f in whole.faces + inside.faces:
        count[f[2]] = count.get(f[2], 0) + len(f[0]) - 2
    print("MATERIALS", dict(sorted(count.items(), key=lambda q: -q[1])))
    shift = SHIFT if trailer else 0.0
    o = {
        "body": scene.make("body", only(whole, lambda m: m == "paint"), lambda i, p, k: textures.place(i, p, k, shift)),
        "equipment": scene.make("equipment", only(whole, lambda m: m == UNDER)),
        "fittings": scene.make("fittings", only(whole, lambda m: m not in ("paint", UNDER, *GLASS))),
        # Of its own, because glass must not cast shadows
        "glass": scene.make("glass", only(whole, lambda m: m in GLASS)),
        "inside": scene.make("inside", inside),
    }
    if trailer and WITH_CAB:
        o.update(sheet=sheet, flat=flat)
        driver(o, base, parts_)
    signs(trailer)
    parts = {"frame": (only(frame, lambda m: m == UNDER), 0, 0), "cables": (only(frame, lambda m: m != UNDER), 0, 0),
             "axle_1": (axle, -WHEELBASE / 2, WHEEL), "axle_2": (axle, WHEELBASE / 2, WHEEL)}
    for name, y, turned in (("front", -PIVOTS / 2, 0.0), ("rear", PIVOTS / 2, math.pi)):
        b = scene.empty(f"bogie_{name}", (0, y + shift, 0), turned)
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
    if trailer:
        extra = Mesh()
        bogie.grease(extra)
        o["grease"] = scene.make("grease", only(extra, lambda m: m == UNDER), parent=bpy.data.objects["bogie_front"])
        scene.make("grease_hoses", only(extra, lambda m: m != UNDER), parent=bpy.data.objects["bogie_front"])
    bpy.context.view_layer.update()
    return o


def driver(o, base, parts):
    """The cab. The game knows its parts by their names."""
    front = scene.empty("cab_front", (0, 0, 0))
    o["cab"] = scene.make("cab_room", only(base, lambda m: m in scene.CAB), parent=front)
    o["cab_parts"] = [scene.make("cab_fixed", only(base, lambda m: m not in scene.CAB), parent=front)]
    for name, shape, place in parts:
        p = scene.make(name, shape, parent=front)
        p.matrix_local = place
        o["cab_parts"].append(p)
    o["cab_parts"].append(scene.empty("driver_eye", (EYE[0], EYE[1] + SHIFT, EYE[2]), parent=front))


def unwrap(parts, what, size):
    """One layout without overlaps for all of these parts."""
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0008, shape_method="CONCAVE")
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


def plain(trailer):
    """The colour of the model without a livery: light grey, with a darker roof, front and lower edge."""
    n = textures.SIZE
    body, dark = (textures.srgb(np.array(c)) for c in ((0.62, 0.63, 0.63), (0.075, 0.082, 0.084)))
    colour = np.ones((n, n, 3), np.float32) * dark.astype(np.float32)
    for rows, columns, x, y, z, which in textures.regions(trailer):
        c = np.ones((*x.shape, 3), np.float32) * body.astype(np.float32)
        low = np.full(z.shape, 0.80 if trailer else 0.92)
        c[(z < low) | (z > ROOF)] = dark
        if which == "end":
            c[:] = dark
        elif trailer:
            k = (np.clip(textures.mask(x, z) * 200 + 0.5, 0, 1) * (y < -11.0))[..., None]
            c = c * (1 - k) + dark.astype(np.float32) * k
        colour[rows, columns] = c
    if trailer:
        j = np.clip(textures.seams(trailer, True) * 2, 0, 1)[..., None]
        colour = colour * (1 - j) + 0.02 * j
    textures.grilles(trailer, colour)
    return colour[::-1]


ROOF = 4.165  # [3] the grey of the roof begins here


def paint(o, folder, trailer):
    """The pictures of `paint`: plain colours, the joints as a normal map, and baked shadows."""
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
    # For the liveries: where in space every point of the picture is
    np.savez_compressed(os.path.join(folder, "place.npz"), place=p.astype(np.float32), used=a[..., 3] > 0)
    rough = 0.30 + 0.10 * textures.clouds(p, 2.5, 5) + 0.05 * np.clip((1.6 - p[..., 2]) / 0.8, 0, 1)
    # The grey of roof, front and end walls is duller, so that it does not shine like metal under the sky.
    rough += 0.22 * (plain(trailer)[::2, ::2].mean(2) < 0.45)
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    textures.connect(m, textures.picture("paint", plain(trailer), folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"), textures.picture("paint_normal", textures.seams(trailer), folder))


def underframe(o, folder):
    """Colours and shadows of everything below the body and on the roof. No dirt: the game adds it."""
    m = bpy.data.materials[UNDER]
    parts = [o[k] for k in ("equipment", "frame", "grease") if k in o]
    layers = {}
    img = textures.blank("ao", ATLAS // 2)
    textures.bake(parts, img, "AO", 32)
    # The wheels turn, so only their own shadows are baked.
    textures.bake([o["axle"]], img, "AO", 32, others_visible=False)
    layers["ao"] = textures.numbers(img)
    for what in ("tint", "metal", "place"):
        textures.glow(m, what)
        img = textures.blank(what, ATLAS // 2)
        textures.bake(parts + [o["axle"]], img, "EMIT", 1)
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
            tone, rough, metal, normal = textures.FINE[which](512 if which != "holes" else 256)
            # Lighter than 1 does not fit into a picture, so all of it is darker and the colour lighter.
            grey = textures.srgb(np.clip(tone / BRIGHTEST, 0, 1))
            orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough) if metal is None else metal], 2)
            MADE[which] = (textures.picture(f"in_{which}", grey, folder, True, "JPEG"), textures.picture(f"in_{which}_orm", orm, folder, kind="JPEG"), textures.picture(f"in_{which}_normal", normal, folder, kind="JPEG"))
        factor = [min(c * BRIGHTEST, 1.0) for c in scene.MATERIALS[name][0]]
        textures.connect(scene.material(name), *MADE[which], factor, shade)


def passengers():
    return [n for n in scene.TILED if n not in scene.CAB]


def room(o, folder, what, names, near, dark, picture):
    """Shadows of a room in the second UV map. `near`: how far corners reach; `dark`: how light it is where no sky comes in."""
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
    # Light walls throw most of the light on, so it does not get as dark as the sky alone would leave it.
    shade = np.clip(dark + 1.2 * sky, 0, 1) * (0.45 + 0.55 * ao)
    for l in me.uv_layers:
        l.active_render = l.name == "UVMap"
    me.uv_layers.active = me.uv_layers["UVMap"]
    fine(folder, names, textures.picture(picture, shade, folder, kind="JPEG"))


PANEL_SHADE = 0.62


def panel(o, folder, shade=None):
    """The panels of the cab. Without baked shadows everything has the same."""
    s = o["sheet"]
    rough, metal, normal = s.finish()
    h, w = rough.shape
    half = lambda a: a.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    dim = np.full((h // 2, w // 2), PANEL_SHADE, np.float32) if shade is None else shade[::-1]
    orm = np.stack([dim, half(rough), half(metal)], 2)
    textures.connect(bpy.data.materials["cab_panel"], textures.picture("cab_panel", s.image[::-1], folder, True), textures.picture("cab_panel_orm", orm[::-1], folder, kind="JPEG"), textures.picture("cab_panel_normal", normal[::-1], folder, kind="JPEG"))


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
    shade[:750, 1472:] *= 1.45
    shade[:SWATCH // 2] = 0.70
    return shade


def main(vehicle, folder, quick):
    start = time.time()
    trailer = vehicle == "trailer"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects(vehicle)
    os.makedirs(folder, exist_ok=True)
    textures.connect(bpy.data.materials["grille"], textures.picture("grille", textures.srgb(textures.slats()), folder, True))
    if not quick:
        unwrap([o["equipment"], o["frame"], o["axle"], *([o["grease"]] if trailer else [])], "UNDERFRAME", ATLAS // 2)
        # What is transparent casts no shadow.
        inside = [o["inside"], *([o["cab"], *o["cab_parts"]] if trailer and WITH_CAB else [])]
        for hidden in (o["fittings"], o["glass"], *inside):
            hidden.hide_render = True
        paint(o["body"], folder, trailer)
        print("SECONDS", round(time.time() - start))
        underframe(o, folder)
        print("SECONDS", round(time.time() - start))
        for p in inside:
            p.hide_render = False
        room(o, folder, "inside", passengers(), 0.5, 0.55, "inside_shade")
        if trailer and WITH_CAB:
            room(o, folder, "cab", list(scene.CAB), 0.4, 0.62, "cab_shade")
            panel(o, folder, panel_shadows(o))
        for p in bpy.context.scene.objects:
            p.hide_render = False
        print("SECONDS", round(time.time() - start))
    else:
        fine(folder, passengers())
        if trailer and WITH_CAB:
            fine(folder, list(scene.CAB))
            panel(o, folder)
        textures.connect(bpy.data.materials["paint"], textures.picture("paint", plain(trailer), folder, True), None, textures.picture("paint_normal", textures.seams(trailer), folder))
        m = bpy.data.materials[UNDER]
        a = m.node_tree.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{vehicle}.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], args[1], "quick" in args)
