"""Turns shapes into Blender objects with materials."""
import bpy
import numpy as np

# Name: colour (linear), roughness, metallic, alpha
MATERIALS = {
    "paint": ((0.36, 0.366, 0.372), 0.35, 0.0, 1),
    "underframe": ((0.075, 0.077, 0.080), 0.6, 0.0, 1),
    "metal": ((0.55, 0.56, 0.57), 0.32, 1.0, 1),
    "rubber": ((0.012, 0.012, 0.013), 0.55, 0.0, 1),
    "glass": ((0.02, 0.03, 0.03), 0.04, 0.0, 0.35),
    "lamp_glass": ((0.06, 0.06, 0.065), 0.04, 0.0, 0.38),
    "screen_edge": ((0.010, 0.010, 0.011), 0.12, 0.0, 1),
    "display": ((0.022, 0.021, 0.020), 0.16, 0.0, 1),
    "sign": ((0.026, 0.025, 0.023), 0.16, 0.0, 1),
    "wire": ((0.03, 0.03, 0.03), 0.6, 0.0, 1),
    "tread": ((0.045, 0.046, 0.047), 0.6, 0.0, 1),
    "hole": ((0.003, 0.003, 0.003), 1.0, 0.0, 1),
    "buffer": ((0.3, 0.3, 0.3), 0.6, 0.0, 1),
    "light_head": ((0.85, 0.87, 0.88), 0.12, 0.0, 1),
    "light_tail": ((0.30, 0.012, 0.010), 0.15, 0.0, 1),
    # The cab: plastic and painted sheet, floor, plate with raised drops, cloth of the seats and of the blinds, sheet with holes
    "lining": ((0.600, 0.530, 0.375), 0.5, 0.0, 1),
    "desk": ((0.092, 0.160, 0.098), 0.5, 0.0, 1),
    "hood": ((0.400, 0.395, 0.360), 0.5, 0.0, 1),
    "kick": ((0.030, 0.031, 0.034), 0.6, 0.0, 1),
    "floor": ((0.055, 0.054, 0.053), 0.6, 0.0, 1),
    "chequer": ((0.30, 0.295, 0.285), 0.35, 1.0, 1),
    "cloth": ((0.770, 0.770, 0.770), 0.95, 0.0, 1),
    "blind": ((0.05, 0.05, 0.055), 0.95, 0.0, 1),
    "perforated": ((0.50, 0.51, 0.43), 0.5, 0.0, 1),
    "cab_panel": ((0.05, 0.05, 0.05), 0.5, 0.0, 1),
    "screen": ((0.01, 0.01, 0.012), 0.25, 0.0, 1),
}

# Fine textures that repeat: which one, and how many metres of the surface it shows
TILED = {"lining": ("moulded", 0.5), "desk": ("moulded", 0.5), "hood": ("moulded", 0.5), "kick": ("moulded", 0.5), "floor": ("moulded", 0.5), "chequer": ("drops", 0.24), "cloth": ("squares", 0.24), "blind": ("moulded", 0.5), "perforated": ("holes", 0.096)}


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
