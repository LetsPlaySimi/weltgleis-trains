"""Where every painted face lies in `paint`, and the pictures for the materials. All of them are calculated here; none is from a photo."""
import os
import bpy
import numpy as np
import body
from measures import *

SIZE = 4096
# The layout of `paint`, in pixels from the top left corner. Sides and roof have SIDE_SCALE pixels for a metre, the two fronts FRONT_SCALE.
SIDE_SCALE, FRONT_SCALE = 221.0, 620.0
MIDDLE = 2048
ROW_LEFT, ROW_RIGHT = 8, 716  # Z = 3.93 of the left side (+X, front on the left) and of the right side (-X, front on the right)
ROW_ROOF = 1696  # the middle line of the roof, seen from above with the front on the left
ROW_FRONT, COLUMN_FRONT, COLUMN_REAR = 1996, 712, 2140  # upper edge and middle line of the fronts
HIGHEST = 3.93


def _s(p):
    """How far up the upper front a point is."""
    lo, hi = 0.0, body.S_END
    s = np.linspace(lo, hi, 80)
    for _ in range(3):
        d = [np.linalg.norm(body.upper(p[0], q) - p) for q in s]
        k = int(np.argmin(d))
        s = np.linspace(s[max(k - 1, 0)], s[min(k + 1, len(s) - 1)], 12)
    return float(s[np.argmin([np.linalg.norm(body.upper(p[0], q) - p) for q in s])])


def place(island, pts, normals):
    """The corners of a painted face in the texture."""
    if island == "front_edge":
        # The edge of a sheet has the colour of the line where it begins.
        near = [pts[0:2], pts[3:1:-1]]
        near = max(near, key=lambda q: abs(q[:, 1]).mean())
        pts, island = np.array([near[0], near[1], near[1], near[0]]), "front"
    c = pts.mean(0)
    out = []
    if island == "front":
        rear = c[1] > 0
        for p in pts:
            q = np.array([-p[0], -p[1], p[2]]) if rear else p
            up = c[2] > CREASE
            v = ROW_FRONT + ((body.S_END - _s(q)) if up else body.S_END + (CREASE - q[2]) * 1.02) * FRONT_SCALE
            out.append(((COLUMN_REAR if rear else COLUMN_FRONT) + q[0] * FRONT_SCALE, v))
    elif island == "roof":
        out = [(MIDDLE + p[1] * SIDE_SCALE, ROW_ROOF + p[0] * SIDE_SCALE) for p in pts]
    else:
        s = 1 if c[0] > 0 else -1
        for x, y, z in pts:
            # Around the corner of the nose the surface is longer than it looks from the side.
            t = min(max((abs(y) - 7.94) / 0.5, 0), 1)
            y += np.sign(y) * 0.5 * t * t * (3 - 2 * t) * (SIDE - abs(x))
            out.append((MIDDLE + s * y * SIDE_SCALE, (ROW_LEFT if s > 0 else ROW_RIGHT) + (HIGHEST - z) * SIDE_SCALE))
    return [(u / SIZE, 1 - v / SIZE) for u, v in out]


# ---- Pictures

def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def picture(name, rgb, folder, colour=False, kind="PNG"):
    """Saves a picture (rows from the bottom) and gives it back for Blender."""
    h, w = rgb.shape[:2]
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = rgb if rgb.ndim == 3 else rgb[..., None]
    i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False)
    i.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    i.pixels.foreach_set(np.clip(a, 0, 1).ravel())
    path = os.path.join(folder, f"{name}.{'jpg' if kind == 'JPEG' else 'png'}")
    i.filepath_raw, i.file_format = path, kind
    i.save(quality=93) if kind == "JPEG" else i.save()
    bpy.data.images.remove(i)
    i = bpy.data.images.load(path)
    i.name = name
    i.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    return i


def noise(p, scale, seed=0):
    """Smooth noise from 0 to 1 at points in space, so that it goes on across the seams of a texture."""
    q = p * scale + seed * 17.3
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    out = np.zeros(p.shape[:-1], np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + seed * 1274126177
                h = (h ^ (h >> 13)) * 1274126177
                r = ((h ^ (h >> 16)) & 0xFFFF).astype(np.float32) / 65535
                out += r * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return out


def clouds(p, scale, seed=0):
    return noise(p, scale, seed) * 0.55 + noise(p, scale * 2.3, seed + 1) * 0.28 + noise(p, scale * 5.1, seed + 2) * 0.17


def seams():
    """The normal map of `paint`: joints between the sheets, which are too fine to be modelled."""
    n = SIZE
    h = np.zeros((n, n), np.float32)

    def line(u0, v0, u1, v1, w=1.4, d=1.0):
        u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)
        a, b, c, e = int(u0 - 4), int(u1 + 5), int(v0 - 4), int(v1 + 5)
        y, x = np.mgrid[c:e, a:b].astype(np.float32)
        q = np.maximum(np.maximum(u0 - x, x - u1), np.maximum(v0 - y, y - v1))
        h[c:e, a:b] = np.minimum(h[c:e, a:b], -d * np.clip(1 - np.maximum(q, 0) / w, 0, 1))

    for row, s in ((ROW_LEFT, 1), (ROW_RIGHT, -1)):
        U, W = lambda y: MIDDLE + s * y * SIDE_SCALE, lambda z: row + (HIGHEST - z) * SIDE_SCALE
        line(U(-7.92), W(SOLE), U(7.92), W(SOLE))
        line(U(-5.88), W(3.14), U(5.88), W(3.14), d=0.6)
        for y in (-5.90, 5.90):
            line(U(y), W(3.26), U(y), W(1.02))
        for y in (-3.8, 1.2, 3.8):
            line(U(y), W(3.13), U(y), W(SOLE + 0.01), d=0.45)
        # Covers in the frame
        for y in (-3.95, 3.95):
            for d in (-0.075, 0.075):
                line(U(y + d), W(1.30), U(y + d), W(1.19), 2.0)
    for y in (-3.05, 3.05):
        line(MIDDLE + y * SIDE_SCALE, ROW_ROOF - 1.2 * SIDE_SCALE, MIDDLE + y * SIDE_SCALE, ROW_ROOF + 1.2 * SIDE_SCALE, d=0.4)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.55
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.55
    # Rows from the top here; green points up in glTF.
    v = np.stack([-gx, gy, np.ones_like(h)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return (v * 0.5 + 0.5)[::-1]


def slats():
    """Upright bars in front of a dark space, for the air inlets. One tile is 0.1 m wide."""
    x = (np.arange(256) + 0.5) / 256
    k = (x * 4) % 1
    b = np.clip(np.minimum(k - 0.16, 0.60 - k) / 0.07, 0, 1)
    colour = 0.004 + b * (0.055 + 0.035 * np.clip((0.5 - k) * 2, 0, 1))
    return np.repeat(np.repeat(colour[None, :, None], 32, 0), 3, 2)


def buffers():
    """The faces of the two buffers beside each other, after photos: rubbed steel with scratches and specks, a dirty edge, and grease."""
    h, w = 384, 608
    out = []
    for seed, (cx, cz) in enumerate(((0.045, -0.02), (-0.03, 0.005))):
        x, z = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * 0.534, ((np.arange(h) + 0.5) / h - 0.5) * 0.338)
        p = np.stack([x, z, np.full_like(x, 0.37)], 2)
        fine, mid, big = noise(p, 420, seed), noise(p, 90, seed + 5), noise(p, 16, seed + 9)
        scratch = noise(p * np.array([0.25, 1, 1]), 500, seed + 3)
        steel = 0.25 + 0.07 * (scratch - 0.5) + 0.07 * (mid - 0.5) + 0.12 * (big - 0.5)
        # Specks of dirt
        steel *= 1 - 0.45 * np.clip((fine * 0.65 + mid * 0.35 - 0.68) / 0.08, 0, 1)
        # Paint and dirt are left at the edge
        edge = np.minimum(0.267 - np.abs(x), 0.169 - np.abs(z)) + 0.010 * (big - 0.5) + 0.006 * (mid - 0.5) + 0.004 * (fine - 0.5)
        k = np.clip((edge - 0.016) / 0.010, 0, 1)
        colour = (1 - k)[..., None] * np.array([0.085, 0.080, 0.070]) + (k * steel)[..., None] * np.array([1, 0.99, 0.96])
        # Grease, with the rings that the other buffer has drawn into it
        r = np.hypot((x - cx) / 0.170, (z - cz) / 0.118) + 0.30 * (big - 0.5) + 0.05 * (mid - 0.5) + 0.12 * (fine - 0.5)
        g = np.clip((1 - r) / 0.10, 0, 1) * np.clip(edge / 0.012, 0, 1)
        q = np.hypot((x - cx + 0.03) / 1.3, z - cz)
        rings = np.exp(-(((q - 0.048) / 0.0025) ** 2)) + 0.7 * np.exp(-(((q - 0.026) / 0.003) ** 2))
        grease = 0.026 + 0.012 * (big - 0.4) + 0.05 * rings * np.clip(mid * 2 - 0.7, 0, 1)
        bare = np.clip((0.012 + 0.012 * (mid - 0.5) - q) / 0.004, 0, 1)
        grease = grease + bare * 0.13
        colour = colour * (1 - g)[..., None] + (g * grease)[..., None] * np.array([1, 0.97, 0.93])
        out.append(np.clip(colour, 0.01, 0.6))
    return np.concatenate(out, 1)


def bake(objects, image, what, samples, others_visible=True):
    """Bakes shadows ("AO") or what the material glows with into a picture, and gives it back as numbers."""
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    s.render.bake.margin = 6
    s.render.bake.use_clear = False
    hidden = []
    if not others_visible:
        hidden = [o for o in s.objects if o not in objects and not o.hide_render]
        for o in hidden:
            o.hide_render = True
    for o in objects:
        for x in s.objects:
            x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        for m in o.data.materials:
            t = m.node_tree.nodes.get("bake") or m.node_tree.nodes.new("ShaderNodeTexImage")
            t.name, t.image = "bake", image
            m.node_tree.nodes.active = t
        bpy.ops.object.bake(type=what)
    for o in hidden:
        o.hide_render = False


def numbers(image):
    a = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(image.size[1], image.size[0], 4)


def blank(name, size):
    i = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True, is_data=True)
    i.generated_color = (0, 0, 0, 0)
    return i


def glow(material, what):
    """Lets a material shine with one of its own properties, so that it can be baked."""
    t = material.node_tree
    n = t.nodes
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    e = n.get("glow") or n.new("ShaderNodeEmission")
    e.name = "glow"
    if what in ("tint", "metal"):
        a = n.new("ShaderNodeAttribute")
        a.attribute_name = "tint"
        t.links.new(a.outputs["Color" if what == "tint" else "Alpha"], e.inputs["Color"])
    else:
        g = n.new("ShaderNodeNewGeometry")
        if what == "place":
            # Colours cannot be negative
            m = n.new("ShaderNodeVectorMath")
            m.operation, m.inputs[1].default_value = "ADD", (20, 20, 20)
            t.links.new(g.outputs["Position"], m.inputs[0])
            t.links.new(m.outputs[0], e.inputs["Color"])
        else:
            m = n.new("ShaderNodeVectorMath")
            m.operation, m.inputs[1].default_value = "ADD", (1, 1, 1)
            t.links.new(g.outputs["Normal"], m.inputs[0])
            t.links.new(m.outputs[0], e.inputs["Color"])
    t.links.new(e.outputs[0], out.inputs["Surface"])


def connect(material, colour=None, orm=None, normal=None):
    """The pictures of a material, in the way that the glTF exporter understands."""
    t = material.node_tree
    n, l = t.nodes, t.links
    for x in list(n):
        if x.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            n.remove(x)
    b = n["Principled BSDF"]
    l.new(b.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs["Surface"])
    if colour:
        i = n.new("ShaderNodeTexImage")
        i.image, i.location = colour, (-700, 300)
        l.new(i.outputs["Color"], b.inputs["Base Color"])
    if orm:
        i, s = n.new("ShaderNodeTexImage"), n.new("ShaderNodeSeparateColor")
        i.image, i.location, s.location = orm, (-900, 0), (-500, 0)
        l.new(i.outputs["Color"], s.inputs[0])
        l.new(s.outputs[1], b.inputs["Roughness"])
        l.new(s.outputs[2], b.inputs["Metallic"])
        g = bpy.data.node_groups.get("glTF Material Output")
        if not g:
            g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
            g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        o = n.new("ShaderNodeGroup")
        o.node_tree, o.location = g, (0, -400)
        l.new(s.outputs[0], o.inputs["Occlusion"])
    if normal:
        i, m = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap")
        i.image, i.location, m.location = normal, (-700, -400), (-300, -400)
        l.new(i.outputs["Color"], m.inputs["Color"])
        l.new(m.outputs[0], b.inputs["Normal"])
