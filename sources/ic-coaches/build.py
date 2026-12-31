"""Makes the coaches.

blender --background --factory-startup --python-exit-code 1 --python build.py -- <coach|trailer> <folder for the results> [quick]

The folder gets a .blend, model.glb and the textures. `quick` leaves out what is baked, which takes minutes.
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
import coach
import fine
import interior
import scene
import textures
from measures import *
from shapes import *
from sheet import SWATCH

UNDER, INNER = "underframe", "interior"
GLASS = ("glass", "lamp_glass", "clear", "milk")
ATLAS, ROOM = 4096, 2048


def only(shape, test):
    m = Mesh()
    m.faces = [f for f in shape.faces if test(f[2])]
    return m


def objects(kind):
    outside, inside, places = coach.open_coach() if kind == "coach" else coach.driving_trailer()
    frame, axle, seat = Mesh(), Mesh(), interior.seat()
    (bogie.md523 if kind == "coach" else bogie.sig725)(frame)
    bogie.wheelset(axle)
    n = [outside.triangles(), inside.triangles() + seat.triangles() * len(places), frame.triangles(), axle.triangles()]
    made = cab.build() if kind == "trailer" else None
    if made:
        print("TRIANGLES cab", made[0].triangles() + sum(p[1].triangles() for p in made[1]) + made[4].triangles())
    print("TRIANGLES outside", n[0], "inside", n[1], "of these", len(places), "seats with", seat.triangles(), "bogie", n[2], "wheelset", n[3], "file", sum(n), "drawn", n[0] + n[1] + 2 * n[2] + 4 * n[3])
    o = {
        "body": scene.make("body", only(outside, lambda m: m == "paint"), textures.place),
        "equipment": scene.make("equipment", only(outside, lambda m: m == UNDER)),
        "fittings": scene.make("fittings", only(outside, lambda m: m not in ("paint", "sign", UNDER, *GLASS))),
        # Of its own, because glass must not cast shadows. The milky one belongs to the fittings
        "glass": scene.make("glass", only(outside, lambda m: m in GLASS and m != "milk")),
        "milk": scene.make("milk", only(outside, lambda m: m == "milk")) if any(f[2] == "milk" for f in outside.faces) else None,
        "room": scene.make("room", only(inside, lambda m: m == INNER)),
        "lamps": scene.make("lamps", only(inside, lambda m: m == "lamp")),
    }
    # The signs for the destination: the game finds them by their names and draws on them.
    signs = only(outside, lambda m: m == "sign").faces
    o["signs"] = []
    for i, face in enumerate(signs):
        one = Mesh()
        one.faces = [face]
        o["signs"].append(scene.make("sign_side" if i == 0 else f"sign_side.{i:03}", one))
    o["cab"], o["cab_parts"] = None, []
    if made:
        driver(o, *made)
    o["seats"] = []
    for i, matrix in enumerate(interior.seats(places)):
        if i == 0:
            s = scene.make("seat", seat, textures.place)
        else:
            s = bpy.data.objects.new(f"seat_{i}", o["seats"][0].data)
            bpy.context.collection.objects.link(s)
        s.matrix_world = matrix
        o["seats"].append(s)
    parts = {"frame": (only(frame, lambda m: m == UNDER), 0, 0), "cables": (only(frame, lambda m: m != UNDER), 0, 0),
             "axle_1": (axle, -WHEELBASE / 2, WHEEL), "axle_2": (axle, WHEELBASE / 2, WHEEL)}
    for name, y, turned in (("front", -PIVOTS / 2, 0.0), ("rear", PIVOTS / 2, math.pi)):
        b = scene.empty(f"bogie_{name}", (0, y, 0), turned)
        for part, (shape, py, pz) in parts.items():
            what = part.split("_")[0]
            called = f"axle_{name}_{part[-1]}" if what == "axle" else f"{part}_{name}"
            if what in o:
                other = bpy.data.objects.new(called, o[what].data)
                bpy.context.collection.objects.link(other)
                other.location, other.parent = (0, py, pz), b
            else:
                o[what] = scene.make(called, shape, parent=b, location=(0, py, pz))
    bpy.context.view_layer.update()
    return o


def driver(o, base, parts, sheet, flat, glass):
    """The cab. The game knows its parts by their names."""
    front = scene.empty("cab_front", (0, 0, 0))
    o["sheet"], o["flat"] = sheet, flat
    o["cab"] = scene.make("cab_room", only(base, lambda m: m in scene.TILED), parent=front)
    o["cab_parts"] = [scene.make("cab_fixed", only(base, lambda m: m not in scene.TILED), parent=front)]
    for name, shape, place in parts:
        p = scene.make(name, shape, parent=front)
        p.matrix_local = place
        o["cab_parts"].append(p)
    o["cab_parts"].append(scene.empty("driver_eye", EYE, parent=front))
    o["cab_glass"] = scene.make("cab_glass", glass, parent=front)


def unwrap(parts, what, size, angle=60):
    """One layout without overlaps for all of these parts."""
    for o in bpy.context.scene.objects:
        o.select_set(o in parts)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0006, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=0.0006, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    area = world = 0
    for o in parts:
        uv, p = o.data.uv_layers.active.uv, o.data
        p.calc_loop_triangles()
        for t in p.loop_triangles:
            a, b, c = (np.array(uv[i].vector) for i in t.loops)
            area += abs((b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0]) / 2
            world += t.area
    print(f"UNWRAPPED {what}: {area:.0%} of the texture used, {math.sqrt(area / world) * size:.0f} pixels for a metre")


def paint(o, folder, kind):
    """The pictures of `paint`: one plain colour, the joints as a normal map, and baked shadows."""
    m = bpy.data.materials["paint"]
    n = 2048
    img = textures.blank("ao", n)
    textures.bake([o["body"]], img, "AO", 48)
    a = textures.numbers(img)
    ao = np.where(a[..., 3] > 0, a[..., 0], 1.0)
    textures.glow(m, "place")
    img2 = textures.blank("place", n)
    textures.bake([o["body"]], img2, "EMIT", 1)
    p = textures.numbers(img2)[..., :3] - 20
    rough = 0.30 + 0.10 * textures.clouds(p, 2.5, 5) + 0.05 * np.clip((1.3 - p[..., 2]) / 0.8, 0, 1)
    x, y, s = (v // 2 for v in textures.CLOTH)
    rough[n - y - s:n - y, x:x + s] = 0.95
    orm = np.stack([0.25 + 0.75 * ao, rough, np.zeros_like(ao)], 2)
    plain(m, folder, kind, textures.picture("paint_orm", orm, folder, kind="JPEG"))


def plain(m, folder, kind, orm=None):
    grey = textures.srgb(np.array(scene.MATERIALS["paint"][0]))
    colour = np.ones((textures.SIZE, textures.SIZE, 3), np.float32) * grey
    textures.connect(m, textures.picture("paint", colour, folder, True), orm, textures.picture("paint_normal", textures.seams(kind == "trailer"), folder))


def layers(material, still, moving, size, samples):
    """Shadows, colour, metal, place and normal of every point of these objects, as pictures of numbers."""
    out = {}
    img = textures.blank("ao", size)
    textures.bake(still, img, "AO", samples)
    if moving:
        # The wheels turn, so only their own shadows are baked.
        textures.bake(moving, img, "AO", samples, others_visible=False)
    out["ao"] = textures.numbers(img)
    for what in ("tint", "metal", "place", "normal"):
        textures.glow(material, what)
        img = textures.blank(what, size)
        textures.bake(still + moving, img, "EMIT", 1)
        out[what] = textures.numbers(img)
    return out


def underframe(o, folder):
    """Colours and shadows of everything below the body. Clean, since the game adds the dirt; only a trace of dust in the corners."""
    m = bpy.data.materials[UNDER]
    l = layers(m, [o["equipment"], o["frame"]], [o["axle"]], ATLAS, 24)
    ao = np.where(l["ao"][..., 3] > 0, l["ao"][..., 0], 1.0)
    p = l["place"][..., :3] - 20
    tint, metal = l["tint"][..., :3], l["metal"][..., 0]
    big, fine = textures.clouds(p, 3.0, 1), textures.clouds(p, 22.0, 2)
    dust = np.clip((big * 1.3 - 0.45) * 0.30 + (1 - ao) * 0.12, 0, 0.35) * np.clip(1.15 - tint.max(-1) * 1.2, 0.25, 1)
    brown = np.array([0.105, 0.085, 0.068])
    colour = tint * (0.84 + 0.32 * fine[..., None]) * (0.55 + 0.45 * ao[..., None])
    colour = colour * (1 - dust[..., None]) + brown * dust[..., None]
    metal = np.clip(metal * (1 - dust * 0.8), 0, 1)
    rough = np.clip(0.50 + 0.18 * fine + 0.35 * dust - 0.22 * metal, 0.2, 0.95)
    orm = np.stack([0.15 + 0.85 * ao, rough, metal], 2)
    textures.connect(m, textures.picture("underframe", textures.srgb(colour), folder, True, "JPEG"), textures.picture("underframe_orm", orm[::1], folder, kind="JPEG"))


def inner(o, folder):
    """The inside: mostly shadows, because the light comes only through the windows."""
    m = bpy.data.materials[INNER]
    bpy.context.scene.world.light_settings.distance = 0.8
    l = layers(m, [o["room"], o["seats"][len(o["seats"]) // 2]], [], ROOM, 48)
    ao = np.where(l["ao"][..., 3] > 0, l["ao"][..., 0], 1.0)
    p = l["place"][..., :3] - 20
    fine = textures.clouds(p, 60.0, 2)
    tint, metal = l["tint"][..., :3], l["metal"][..., 0]
    colour = tint * (0.88 + 0.24 * fine[..., None]) * (0.60 + 0.40 * ao[..., None])
    orm = np.stack([0.20 + 0.80 * ao, np.clip(0.62 + 0.2 * fine - 0.3 * metal, 0, 1), metal], 2)
    textures.connect(m, textures.picture("interior", textures.srgb(colour), folder, True, "JPEG"), textures.picture("interior_orm", orm, folder, kind="JPEG"))


BRIGHTEST = 1.3
PANEL_SHADE = 0.55


def surfaces(folder, shade=None):
    """The surfaces of the cab: pictures that repeat, and the shadows of the whole room."""
    done = {}
    for name, (which, _) in scene.TILED.items():
        if which not in done:
            tone, rough, metal, normal = fine.FINE[which]()
            # Lighter than 1 does not fit into a picture, so all of it is darker and the colour lighter.
            top = max(BRIGHTEST, float(np.percentile(tone, 99.9)))
            orm = np.stack([np.ones_like(rough), rough, np.zeros_like(rough) if metal is None else metal], 2)
            # Smaller than the picture of the shadows: the exporter would join two of the same size into a large PNG.
            h, w = rough.shape
            if h > 512:
                orm = orm.reshape(512, h // 512, 512, w // 512, 3).mean((1, 3))
            done[which] = top, (textures.picture(f"cab_{which}", textures.srgb(np.clip(tone / top, 0, 1)), folder, True, "JPEG"), textures.picture(f"cab_{which}_orm", orm, folder, kind="JPEG"), textures.picture(f"cab_{which}_normal", normal, folder, kind="JPEG"))
        top, pictures = done[which]
        textures.connect(bpy.data.materials[name], *pictures, [min(c * top, 1.0) for c in scene.MATERIALS[name][0]], shade)


def panel(o, folder, shade=None):
    """The black panels. Without baked shadows everything has the same."""
    s = o["sheet"]
    rough, metal, normal = s.finish()
    h, w = rough.shape
    half = lambda a: a.reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    dim = np.full((h // 2, w // 2), PANEL_SHADE, np.float32) if shade is None else shade[::-1]
    orm = np.stack([dim, half(rough), half(metal)], 2)
    textures.connect(bpy.data.materials["cab_panel"], textures.picture("cab_panel", s.image[::-1], folder, True), textures.picture("cab_panel_orm", orm[::-1], folder, kind="JPEG"), textures.picture("cab_panel_normal", normal[::-1], folder, kind="JPEG"))


def cab_room(o, folder):
    """The shadows of the cab, in a second UV map."""
    me = o["cab"].data
    me.uv_layers.new(name="shade")
    me.uv_layers.active = me.uv_layers["shade"]
    unwrap([o["cab"]], "cab", 1024)
    light = bpy.context.scene.world.light_settings
    pictures = {}
    for what, far in (("ao", 0.4), ("open", 30)):
        # Shade in the corners, and how much of the sky comes in through the windows
        light.distance = far
        img = textures.blank(what, 1024)
        textures.bake([o["cab"]], img, "AO", 128)
        pictures[what] = textures.numbers(img)
    used = pictures["ao"][..., 3] > 0
    ao, sky = np.where(used, pictures["ao"][..., 0], 1.0), np.where(used, pictures["open"][..., 0], 0.5)
    print("SKY", round(float(sky[used].mean()), 2))
    # Light walls throw most of the light on, so it does not get as dark as the sky alone would leave it.
    shade = np.clip(0.74 + 0.9 * sky, 0, 1) * (0.55 + 0.45 * ao)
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
        p.hide_render = p.name.startswith(("button", "lamp_", "needle", "hand_")) or "_key_" in p.name
    for i, shape in enumerate(o["flat"]):
        # First the panels, then what lies on them.
        t = scene.make(f"flat_{i}", shape)
        for v in t.data.vertices:
            v.co += v.normal * 0.0004
        textures.bake([t], img, "AO", 64)
        bpy.data.objects.remove(t)
    a = textures.numbers(img)
    shade = PANEL_SHADE * np.where(a[..., 3] > 0, 0.25 + 0.75 * a[..., 0], 1.0)
    shade[:SWATCH // 2] = 0.70
    return shade


def join_seats(o):
    """All seats and the room become one object: that is one call to the graphics card instead of forty."""
    for s in o["seats"]:
        s.data = s.data.copy()
    for x in bpy.context.scene.objects:
        x.select_set(x in o["seats"] or x == o["room"])
    bpy.context.view_layer.objects.active = o["room"]
    bpy.ops.object.join()


def tinted(name):
    """Without baking the colours come from the corners."""
    m = bpy.data.materials[name]
    a = m.node_tree.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "tint"
    m.node_tree.links.new(a.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def main(kind, folder, quick):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    w = bpy.context.scene.world = bpy.data.worlds.new("World")
    w.light_settings.distance = 1.2
    os.makedirs(folder, exist_ok=True)
    o = objects(kind)
    took = lambda what: print("SECONDS", round(time.time() - start), what, flush=True)
    took("shapes")
    textures.connect(bpy.data.materials["grille"], textures.picture("grille", textures.srgb(textures.slats()), folder, True))
    textures.connect(bpy.data.materials["buffer"], textures.picture("buffer", textures.srgb(textures.buffers()), folder, True))
    if quick:
        plain(bpy.data.materials["paint"], folder, kind)
        tinted(UNDER)
        tinted(INNER)
        if o["cab"]:
            surfaces(folder)
            panel(o, folder)
    else:
        unwrap([o["equipment"], o["frame"], o["axle"]], "underframe", ATLAS)
        unwrap([o["room"]], "room", ROOM)
        seat(o)
        took("unwrapped")
        hidden = [*o["signs"], o["glass"], o["fittings"], o["room"], o["lamps"], *o["seats"]] + ([o["milk"]] if o["milk"] else [])
        inside = [o["cab"], *o["cab_parts"], o["cab_glass"]] if o["cab"] else []
        hidden += inside
        for x in hidden:
            x.hide_render = True
        paint(o, folder, kind)
        took("paint")
        underframe(o, folder)
        took("underframe")
        # For the room the walls around it stay, so that light comes in where the windows are
        for x in (o["room"], *o["seats"]):
            x.hide_render = False
        inner(o, folder)
        took("room")
        if inside:
            for x in bpy.context.scene.objects:
                x.hide_render = x not in inside[:-1]
            cab_room(o, folder)
            panel(o, folder, panel_shadows(o))
            for x in bpy.context.scene.objects:
                x.hide_render = False
            took("cab")
        for x in hidden:
            x.hide_render = False
    join_seats(o)
    for i in list(bpy.data.images):
        if i.users == 0 or not i.filepath_raw:
            bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, f"{kind}.blend"))
    if not quick:
        path = os.path.join(folder, "model.glb")
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_vertex_color="NONE", export_tangents=False,
                                  export_animations=False, export_draco_mesh_compression_enable=False, export_image_format="AUTO")
        print("MODEL", round(os.path.getsize(path) / 1e6, 1), "MB")


def seat(o):
    """The seat gets a corner of the picture of the room: the room is scaled to leave it free."""
    s = o["seats"][0]
    me = s.data
    cloth = [i for i, m in enumerate(me.materials) if m.name == "paint"][0]
    keep = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.uv.foreach_get("vector", keep)
    keep = keep.reshape(-1, 2)
    unwrap([s], "seat", ROOM // 3)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.uv.foreach_get("vector", uv)
    uv = uv.reshape(-1, 2) * 0.30 + 0.695
    for p in me.polygons:
        if p.material_index == cloth:
            uv[list(p.loop_indices)] = keep[list(p.loop_indices)]
    me.uv_layers.active.uv.foreach_set("vector", uv.ravel())
    # The room takes the L-shaped rest: islands that lie in the corner of the seat are moved out by scaling the whole
    r = o["room"].data
    q = np.empty(len(r.loops) * 2, np.float32)
    r.uv_layers.active.uv.foreach_get("vector", q)
    q = q.reshape(-1, 2)
    q[:, 1] *= 0.69
    r.uv_layers.active.uv.foreach_set("vector", q.ravel())


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], args[1], "quick" in args)
