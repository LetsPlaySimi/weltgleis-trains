"""Turns shapes into Blender objects with materials."""
import bpy
import numpy as np

# Name: colour (linear), roughness, metallic, alpha
MATERIALS = {
    "paint": ((0.62, 0.63, 0.64), 0.35, 0.0, 1),
    "underframe": ((0.075, 0.077, 0.080), 0.6, 0.0, 1),
    "metal": ((0.55, 0.56, 0.57), 0.32, 1.0, 1),
    "rubber": ((0.012, 0.012, 0.013), 0.55, 0.0, 1),
    "glass": ((0.02, 0.03, 0.03), 0.04, 0.0, 0.35),
    "lamp_glass": ((0.5, 0.5, 0.5), 0.04, 0.0, 0.12),
    "grille": ((0.02, 0.02, 0.022), 0.6, 0.0, 1),
    "tread": ((0.055, 0.056, 0.057), 0.7, 0.0, 1),
    "hole": ((0.003, 0.003, 0.003), 1.0, 0.0, 1),
    "buffer": ((0.3, 0.3, 0.3), 0.6, 0.0, 1),
    "light_head": ((0.85, 0.87, 0.88), 0.12, 0.0, 1),
    "light_tail": ((0.05, 0.006, 0.005), 0.15, 0.0, 1),
    "interior": ((0.17, 0.175, 0.18), 0.8, 0.0, 1),
    # The cab: plastic in several colours, painted sheet, floor, plate with raised drops, cloth, sheet with holes
    "lining": ((0.77, 0.745, 0.68), 0.5, 0.0, 1),
    "hood": ((0.46, 0.46, 0.45), 0.5, 0.0, 1),
    "blue": ((0.012, 0.115, 0.36), 0.4, 0.0, 1),
    "kick": ((0.03, 0.03, 0.032), 0.6, 0.0, 1),
    "feet": ((0.36, 0.37, 0.38), 0.45, 0.0, 1),
    "floor": ((0.115, 0.130, 0.145), 0.6, 0.0, 1),
    "chequer": ((0.50, 0.495, 0.48), 0.35, 1.0, 1),
    "cloth": ((0.050, 0.062, 0.185), 0.95, 0.0, 1),
    "perforated": ((0.50, 0.50, 0.49), 0.5, 0.0, 1),
    "cab_panel": ((0.05, 0.05, 0.05), 0.5, 0.0, 1),
    "screen": ((0.01, 0.01, 0.012), 0.25, 0.0, 1),
}

# Fine textures that repeat: which one, and how many metres of the surface it shows
TILED = {"lining": ("moulded", 0.5), "hood": ("moulded", 0.5), "blue": ("moulded", 0.5), "kick": ("moulded", 0.5), "feet": ("flakes", 0.3), "floor": ("speckled", 0.5), "chequer": ("drops", 0.24), "cloth": ("ribs", 0.10), "perforated": ("holes", 0.096)}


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
