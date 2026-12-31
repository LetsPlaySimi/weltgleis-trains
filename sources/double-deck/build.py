"""Makes the double-deck coach and the driving trailer, which share nearly everything.

blender --background --factory-startup --python-exit-code 1 --python build.py -- coach|trailer <folder for the results> [quick]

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

UNDER, GLASS = "underframe", ("glass", "lamp_glass")
BRIGHTEST = 1.3


def cab_room(m):
    """The room of the driver, only as much of it as is seen from outside. The real one is made with the cab."""
    f = shell.offset(nose.hood, -0.07)
    back = nose.SEAM + 0.02
    for s in (-1, 1):
        zs = np.linspace(1.36, 4.05, 9)
        line = [(s * nose.CUT, 1.36)] + [(s * nose.a_side(back, z), shell.s_of(z)) for z in zs] + [(s * nose.CUT, shell.s_of(4.05))]
        hole = [(s * a, b) for a, b in nose.smaller(0.04)]
        m.surface(f, line, "lining", holes=[hole], step=(0.25, 0.3), flip=True)
    m.surface(f, [(-nose.CUT, 1.36), (nose.CUT, 1.36), (nose.CUT, 2.20), (-nose.CUT, 2.20)], "hood", step=(0.3, 0.3), flip=True)
    m.surface(f, [(-nose.CUT, 3.26), (nose.CUT, 3.26), (nose.CUT, shell.s_of(4.05)), (-nose.CUT, shell.s_of(4.05))], "lining", step=(0.3, 0.3), flip=True)
    interior.plate(m, (-1.30, -12.4), (1.30, back, 1.36), "floor")
    interior.plate(m, (-1.05, -12.3), (1.05, back, 3.50), "lining", -1)
    interior.flat(m, [(-1.36, back, 1.36), (1.36, back, 1.36), (1.36, back, 3.55), (-1.36, back, 3.55)], "lining", (0, -1, 0))
    # A desk below the windscreen, and the seat
    m.box((-0.85, -12.95, 1.36), (0.85, -12.35, 2.20), "hood", 0.05)
    interior.pair(m, 0.26, -11.50, 1.52, -1, n=1)


def shapes(trailer):
    """All parts: the body, what is inside, the bogie and the wheelset."""
    sides = shell.TRAILER if trailer else shell.COACH
    whole, inside, frame, axle = Mesh(), Mesh(), Mesh(), Mesh()
    front = nose.SEAM if trailer else -(END - shell.BEVEL)
    ahead = [(-10.93, -9.25, -9.15, -8.05)] if trailer else [(-COOLER[1], -COOLER[0], -12.55, -11.12)]
    half = {"left": Mesh(), "right": Mesh()}
    for name, m in half.items():
        shell.side(m, sides[name], front)
        shell.roof(m, front, ahead + [(COOLER[0], COOLER[1], 11.12, 12.55)])
        shell.below(m, -12.0 if trailer else -(END - 0.02))
    whole.extend(half["left"])
    whole.extend(half["right"], MIRROR_X)
    rear = Mesh()
    ends.coach_end(rear)
    end = Mesh()
    shell.end_wall(end)
    whole.extend(rear, TURN)
    whole.extend(end)
    ends.boxes(whole, 1)
    if trailer:
        nose.build(whole)
        ends.trailer_front(whole)
        cab_room(inside)
    else:
        whole.extend(rear)
        whole.extend(end, TURN)
        ends.boxes(whole, -1)
    interior.build(inside, sides, trailer, front)
    bogie.frame(frame)
    bogie.wheelset(axle)
    if trailer:
        moved = [Mesh().extend(m, move(0, SHIFT, 0)) for m in (whole, inside)]
        whole, inside = moved
    return whole, inside, frame, axle


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects(trailer):
    whole, inside, frame, axle = shapes(trailer)
    # What is seen through the windows belongs to the inside, also where the shell made it.
    inside.extend(only(whole, lambda m: m in scene.INSIDE))
    whole = only(whole, lambda m: m not in scene.INSIDE)
    n = [whole.triangles(), inside.triangles(), frame.triangles(), axle.triangles()]
    print("TRIANGLES body", n[0], "inside", n[1], "bogie", n[2], "wheelset", n[3], "file", sum(n), "drawn", n[0] + n[1] + 2 * n[2] + 4 * n[3])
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
    bpy.context.view_layer.update()
    return o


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
    """The colour of the model without a livery: grey, with a darker roof and light doors."""
    n = textures.SIZE
    body, dark, door = (textures.srgb(np.array(c)) for c in ((0.50, 0.51, 0.52), (0.24, 0.25, 0.26), (0.68, 0.68, 0.67)))
    colour = np.ones((n, n, 3), np.float32) * dark.astype(np.float32)
    for rows, columns, x, y, z, which in textures.regions(trailer):
        c = np.ones((*x.shape, 3), np.float32) * body.astype(np.float32)
        if which in ("left", "right"):
            a = np.abs(y)
            c[(a > DOOR[0]) & (a < DOOR[1]) & (z < DOOR_Z[1]) & (z > DOOR_Z[0])] = door
        c[z > 4.10] = dark
        if trailer and which != "end":
            c[(textures.mask(x, z) > 0) & (y < -11.0)] = dark
        colour[rows, columns] = c
    return colour[::-1]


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
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    textures.connect(m, textures.picture("paint", plain(trailer), folder, True), textures.picture("paint_orm", orm, folder, kind="JPEG"), textures.picture("paint_normal", textures.seams(trailer), folder))


def underframe(o, folder):
    """Colours and shadows of everything below the body and on the roof. No dirt: the game adds it."""
    m = bpy.data.materials[UNDER]
    parts = [o["equipment"], o["frame"]]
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
    colour = tint * (0.80 + 0.28 * fine_[..., None] + 0.12 * big[..., None]) * (0.55 + 0.45 * ao[..., None])
    rough = np.clip(0.48 + 0.18 * fine_ + 0.10 * big - 0.20 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm, folder, kind="JPEG"))


def fine(folder, shade=None):
    """The surfaces inside: pictures that repeat, and the shadows of the whole room."""
    made = {}
    for name, (which, _) in scene.TILED.items():
        if which not in made:
            tone, rough, metal, normal = textures.FINE[which](512)
            # Lighter than 1 does not fit into a picture, so all of it is darker and the colour lighter.
            grey = textures.srgb(np.clip(tone / BRIGHTEST, 0, 1))
            orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough) if metal is None else metal], 2)
            made[which] = (textures.picture(f"in_{which}", grey, folder, True, "JPEG"), textures.picture(f"in_{which}_orm", orm, folder, kind="JPEG"), textures.picture(f"in_{which}_normal", normal, folder, kind="JPEG"))
        factor = [min(c * BRIGHTEST, 1.0) for c in scene.MATERIALS[name][0]]
        textures.connect(bpy.data.materials[name], *made[which], factor, shade)


def room(o, folder):
    """Shadows of the inside in the second UV map."""
    me = o["inside"].data
    me.uv_layers.new(name="shade")
    me.uv_layers.active = me.uv_layers["shade"]
    n = 2048
    unwrap([o["inside"]], "INSIDE", n)
    light = bpy.context.scene.world.light_settings
    layers = {}
    for what, far, samples in (("ao", 0.5, 32), ("open", 30, 64)):
        img = textures.blank(what, n)
        light.distance = far
        textures.bake([o["inside"]], img, "AO", samples)
        layers[what] = textures.numbers(img)
    used = layers["ao"][..., 3] > 0
    ao, sky = np.where(used, layers["ao"][..., 0], 1.0), np.where(used, layers["open"][..., 0], 0.5)
    print("SKY", round(float(sky[used].mean()), 2))
    # Light walls throw most of the light on, so it does not get as dark as the sky alone would leave it.
    shade = np.clip(0.55 + 1.2 * sky, 0, 1) * (0.45 + 0.55 * ao)
    for l in me.uv_layers:
        l.active_render = l.name == "UVMap"
    me.uv_layers.active = me.uv_layers["UVMap"]
    fine(folder, textures.picture("inside_shade", shade, folder, kind="JPEG"))


def main(vehicle, folder, quick):
    start = time.time()
    trailer = vehicle == "trailer"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    o = objects(trailer)
    os.makedirs(folder, exist_ok=True)
    textures.connect(bpy.data.materials["grille"], textures.picture("grille", textures.srgb(textures.slats()), folder, True))
    textures.connect(bpy.data.materials["buffer"], textures.picture("buffer", textures.srgb(textures.buffers()), folder, True))
    if not quick:
        unwrap([o["equipment"], o["frame"], o["axle"]], "UNDERFRAME", ATLAS // 2)
        # What is transparent casts no shadow.
        for hidden in (o["fittings"], o["glass"], o["inside"]):
            hidden.hide_render = True
        paint(o["body"], folder, trailer)
        print("SECONDS", round(time.time() - start))
        underframe(o, folder)
        print("SECONDS", round(time.time() - start))
        o["inside"].hide_render = False
        room(o, folder)
        for p in bpy.context.scene.objects:
            p.hide_render = False
        print("SECONDS", round(time.time() - start))
    else:
        fine(folder)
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
