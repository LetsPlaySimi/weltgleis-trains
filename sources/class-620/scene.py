"""Changes shapes into Blender objects with materials."""
import bpy
import numpy as np

# Name: color (linear), roughness, metallic, alpha
MATERIALS = {
    "paint": ((0.60, 0.61, 0.62), 0.35, 0.0, 1),
    "underframe": ((0.075, 0.077, 0.080), 0.6, 0.0, 1),
    "bellows": ((0.030, 0.031, 0.034), 0.7, 0.0, 1),
    "rubber": ((0.013, 0.013, 0.014), 0.55, 0.0, 1),
    "plastic": ((0.020, 0.021, 0.022), 0.5, 0.0, 1),
    "black": ((0.010, 0.010, 0.011), 0.08, 0.0, 1),  # the printed edges of the windows
    "trim": ((0.42, 0.42, 0.42), 0.35, 0.6, 1),
    "button": ((0.02, 0.16, 0.07), 0.3, 0.0, 1),
    "glass": ((0.012, 0.016, 0.017), 0.04, 0.0, 0.76),
    "windscreen": ((0.05, 0.06, 0.06), 0.03, 0.0, 0.22),
    "lamp_glass": ((0.5, 0.5, 0.5), 0.04, 0.0, 0.12),
    "hole": ((0.003, 0.003, 0.003), 1.0, 0.0, 1),
    "screen": ((0.006, 0.007, 0.006), 0.12, 0.0, 1),
    "sign": ((0.006, 0.007, 0.006), 0.35, 0.0, 1),  # what the game shows while a display is off
    "light_head": ((0.85, 0.87, 0.88), 0.12, 0.0, 1),
    "lens": ((0.42, 0.43, 0.44), 0.18, 0.0, 1),
    "diode": ((0.80, 0.82, 0.84), 0.15, 0.2, 1),
    "light_tail": ((0.28, 0.015, 0.012), 0.15, 0.0, 1),
    # Inside: walls, gray edges, floor, steps, the seats with their head rests, shells, arms and wood pads, rails and lamps
    "lining": ((0.62, 0.62, 0.59), 0.5, 0.0, 1),
    "hood": ((0.20, 0.21, 0.22), 0.5, 0.0, 1),
    "floor": ((0.150, 0.160, 0.170), 0.6, 0.0, 1),
    "feet": ((0.12, 0.125, 0.13), 0.5, 0.0, 1),
    "cloth": ((0.022, 0.062, 0.300), 0.95, 0.0, 1),
    "leather": ((0.028, 0.020, 0.052), 0.5, 0.0, 1),
    "seat": ((0.100, 0.105, 0.115), 0.5, 0.0, 1),
    "arm": ((0.46, 0.47, 0.48), 0.45, 0.0, 1),
    "wood": ((0.50, 0.265, 0.100), 0.5, 0.0, 1),
    "rail": ((0.52, 0.52, 0.51), 0.35, 0.8, 1),
    "lamp": ((0.85, 0.85, 0.80), 0.4, 0.0, 1),
    # The cab: lining, desk with its cover, covers below the desk, cupboard, edges at the floor, floor, plate with raised drops, cloth of the seat,
    # blind, sheet with holes, panels, displays
    "cab_lining": ((0.60, 0.60, 0.575), 0.5, 0.0, 1),
    "cab_desk": ((0.180, 0.235, 0.345), 0.5, 0.0, 1),
    "cab_cover": ((0.330, 0.330, 0.295), 0.5, 0.0, 1),
    "cab_grey": ((0.350, 0.360, 0.355), 0.5, 0.0, 1),
    "cab_kick": ((0.030, 0.031, 0.034), 0.6, 0.0, 1),
    "cab_floor": ((0.085, 0.088, 0.092), 0.6, 0.0, 1),
    "cab_plate": ((0.300, 0.300, 0.300), 0.4, 1.0, 1),
    "cab_cloth": ((0.085, 0.088, 0.098), 0.95, 0.0, 1),
    "cab_blind": ((0.085, 0.100, 0.130), 0.95, 0.0, 1),
    "cab_holes": ((0.58, 0.59, 0.58), 0.5, 0.0, 1),
    "cab_panel": ((0.05, 0.05, 0.05), 0.5, 0.0, 1),
    "cab_screen": ((0.01, 0.01, 0.012), 0.25, 0.0, 1),
}

# Fine textures that repeat: which one, and how many meters of the surface it shows
TILED = {"lining": ("moulded", 0.5), "hood": ("moulded", 0.5), "feet": ("moulded", 0.5), "floor": ("speckled", 0.5), "cloth": ("squares", 0.16),
         "leather": ("moulded", 0.5), "seat": ("moulded", 0.5), "wood": ("moulded", 0.5), "arm": ("moulded", 0.5)}
INSIDE = {*TILED, "rail", "lamp"}
CAB = {"cab_lining": ("moulded", 0.5), "cab_desk": ("moulded", 0.5), "cab_cover": ("moulded", 0.5), "cab_grey": ("moulded", 0.5), "cab_kick": ("moulded", 0.5),
       "cab_floor": ("speckled", 0.5), "cab_plate": ("drops", 0.24), "cab_cloth": ("ribs", 0.10), "cab_blind": ("moulded", 0.5), "cab_holes": ("holes", 0.096)}
TILED.update(CAB)


def spread(mat, pts):
    """The place in a texture that repeats: metres along the two directions in which the face is largest."""
    n = np.abs(np.cross(pts[1] - pts[0], pts[2] - pts[0]))
    k = int(np.argmax(n))
    u, v = ((1, 2), (0, 2), (0, 1))[k]
    size = TILED[mat][1]
    return [(float(p[u] / size), float(p[v] / size)) for p in pts]


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    colour, rough, metal, alpha = MATERIALS[name]
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*colour, alpha)
    m.use_backface_culling = True
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def make(name, shape, uv=None, parent=None, location=(0, 0, 0), rotation=0.0):
    """An object from a Mesh. `uv` gives the place in the texture for a face with an island."""
    index, verts, faces, normals, mats, uvs, tints = {}, [], [], [], [], [], []
    names, known = sorted({f[2] for f in shape.faces}), set()
    for pts, nor, mat, isl, tint, t in shape.faces:
        face = []
        for p in pts:
            k = tuple(np.round(p, 5))
            if k not in index:
                index[k] = len(verts)
                verts.append(k)
            face.append(index[k])
        if len(set(face)) < len(face):
            keep = [i for i in range(len(face)) if face[i] != face[i - 1]]
            if len(keep) < 3 or len({face[i] for i in keep}) < len(keep):
                continue
            face, pts, nor = [face[i] for i in keep], pts[keep], nor[keep]
            t = None if t is None or isinstance(t, str) else [t[i] for i in keep]
        if tuple(sorted(face)) in known:
            continue
        known.add(tuple(sorted(face)))
        faces.append(face)
        normals += [tuple(n) for n in nor]
        mats.append(names.index(mat))
        if isl and uv:
            uvs += uv(isl, pts, nor)
        elif t is not None and not isinstance(t, str):
            uvs += [tuple(q) for q in t]
        elif mat in TILED:
            uvs += spread(mat, pts)
        else:
            uvs += [(0.0, 0.0)] * len(face)
        colour = tint or MATERIALS[mat][0]
        # The fourth number says how much it is bare metal
        tints += [(*colour[:3], colour[3] if len(colour) > 3 else 0.0)] * len(face)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for n in names:
        me.materials.append(material(n))
    me.polygons.foreach_set("material_index", mats)
    l = me.uv_layers.new(name="UVMap")
    l.uv.foreach_set("vector", np.array(uvs, np.float32).ravel())
    a = me.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
    a.data.foreach_set("color", np.array(tints, np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    if len(me.loops) != len(normals):
        raise ValueError(f"{name}: {len(me.loops)} corners, {len(normals)} normals")
    me.normals_split_custom_set(normals)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = location, (0, 0, rotation), parent
    return o


def empty(name, location, rotation=0.0, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = location, (0, 0, rotation), parent
    return o
