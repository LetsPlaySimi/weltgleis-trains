"""Where every painted face lies in `paint`, and the pictures for the materials. All of them are calculated here; none is from a photo."""
import math
import os
import bpy
import numpy as np
import body
from measures import *

SIZE = 4096
# The layout of `paint`, in pixels from the top left corner. Sides and roof have SIDE_SCALE pixels for a metre, the two fronts FRONT_SCALE.
SIDE_SCALE, FRONT_SCALE = 240.0, 620.0
MIDDLE = 2048
ROW_LEFT, ROW_RIGHT = 8, 700  # Z = HIGHEST of the left side (+X, front on the left) and of the right side (-X, front on the right)
ROW_ROOF = 1736  # the middle line of the roof, seen from above with the front on the left
ROW_FRONT, COLUMN_FRONT, COLUMN_REAR = 2096, 890, 2680  # upper edge and middle line of the fronts
HIGHEST = 3.64
# The way up the middle of the front, from its lower edge
_z = np.linspace(LOW - 0.02, EAVES + 0.02, 600)
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_z), np.diff([body.front_y(0, z) for z in _z])))])
S_END = float(_s[-1])


def s_of(z):
    return np.interp(z, _z, _s)


def place(island, pts, normals):
    """The corners of a painted face in the texture."""
    if island.endswith("_bar"):
        # Thin bars have the colour of the place where they stand, and no place of their own.
        c = pts.mean(0)
        return place(island[:-4], np.array([c]), None) * len(pts)
    c = pts.mean(0)
    if island == "front":
        rear = c[1] > 0
        out = [((COLUMN_REAR if rear else COLUMN_FRONT) + (-p[0] if rear else p[0]) * FRONT_SCALE, ROW_FRONT + (S_END - s_of(p[2])) * FRONT_SCALE) for p in pts]
    elif island == "roof":
        out = [(MIDDLE + p[1] * SIDE_SCALE, ROW_ROOF + p[0] * SIDE_SCALE) for p in pts]
    else:
        s = 1 if c[0] > 0 else -1
        out = [(MIDDLE + s * p[1] * SIDE_SCALE, (ROW_LEFT if s > 0 else ROW_RIGHT) + (HIGHEST - p[2]) * SIDE_SCALE) for p in pts]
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
        # Each side has the same places, seen from outside from its left to its right
        U, W = lambda y: MIDDLE + y * SIDE_SCALE, lambda z: row + (HIGHEST - z) * SIDE_SCALE
        line(U(-7.3), W(SOLE), U(7.3), W(SOLE), 1.5, 0.5)
        line(U(-6.05), W(GREY_TOP - 0.02), U(6.05), W(GREY_TOP - 0.02), 1.1, 0.10)
        # Welds between the sheets
        for y in (-5.13, -3.75, -2.20, 0.0, 2.20, 3.75, 5.13):
            line(U(y), W(2.76), U(y), W(BOTTOM), 1.2, 0.14)
        for y in (-6.10, 6.10):
            line(U(y), W(2.84), U(y), W(SOLE), 1.2, 0.12)
        # A lip where the frame comes down at the ends
        for k in (-1, 1):
            line(U(k * 7.15), W(BOTTOM), U(k * 6.15), W(BOTTOM), 1.4, -0.8)
    for column in (COLUMN_FRONT, COLUMN_REAR):
        # The ridge in the middle is a weld, and a lid goes across below the light field.
        line(column, ROW_FRONT + (S_END - s_of(2.70)) * FRONT_SCALE, column, ROW_FRONT + (S_END - s_of(1.33)) * FRONT_SCALE, 2.0, 0.10)
    for here, fold, _ in _meshes():
        h[here] = 1.1 * fold
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.55
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.55
    # Rows from the top here; green points up in glTF.
    v = np.stack([-gx, gy, np.ones_like(h)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return (v * 0.5 + 0.5)[::-1]


def _normals(h, pixel):
    """The normal map of a height in metres that repeats, with the first row below."""
    x, y = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * pixel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * pixel)
    n = np.stack([-x, -y, np.ones_like(h)], 2)
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


FOLD = 0.064  # metres from one slat to the next [3]


def _meshes():
    """For every inlet in the sides: its place in the picture, how far out each pixel of a slat is from 0 to 1, and whether it is a dark one."""
    for row, s in ((ROW_LEFT, 1), (ROW_RIGHT, -1)):
        for (y0, z0, y1, z1), dark in body.inlets_of(s):
            u0, u1 = sorted((MIDDLE + s * y0 * SIDE_SCALE, MIDDLE + s * y1 * SIDE_SCALE))
            here = slice(int(row + (HIGHEST - z1) * SIDE_SCALE), int(row + (HIGHEST - z0) * SIDE_SCALE) + 1), slice(int(u0), int(u1) + 1)
            x = (np.arange(here[1].start, here[1].stop) + 0.5 - u0) / SIDE_SCALE / FOLD
            yield here, np.clip(0.5 + 0.75 * np.cos(2 * math.pi * x), 0, 1)[None].astype(np.float32), dark


def grilles(image):
    """Draws the slats of the inlets into a finished `paint` (sRGB, rows from the top), with the dark between them."""
    for here, fold, dark in _meshes():
        image[here] = np.array([0.16, 0.165, 0.17]) * (0.45 + 0.75 * fold)[..., None] if dark else image[here] * (0.42 + 0.50 * fold)[..., None]
    return image


def wire(n=256, holes=8):
    """Woven wire over the fans, with the dark below it."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * holes
    d = np.minimum(np.abs(x % 1 - 0.5), np.abs(y % 1 - 0.5))
    k = np.clip((0.5 - np.maximum(np.abs(x % 1 - 0.5), np.abs(y % 1 - 0.5))) / 0.13, 0, 1)
    return (0.004 + 0.085 * (1 - k))[..., None] * np.array([1, 1, 1.02])


def buffers():
    """The faces of the two buffers beside each other, after photos: rubbed steel with scratches and specks. The game adds the grease."""
    h, w = 384, 768
    out = []
    for seed in range(2):
        x, z = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * 0.45, ((np.arange(h) + 0.5) / h - 0.5) * 0.45)
        p = np.stack([x, z, np.full_like(x, 0.37)], 2)
        fine, mid, big = noise(p, 420, seed), noise(p, 90, seed + 5), noise(p, 16, seed + 9)
        scratch = noise(p * np.array([0.25, 1, 1]), 500, seed + 3)
        steel = 0.150 + 0.05 * (scratch - 0.5) + 0.05 * (mid - 0.5) + 0.14 * (big - 0.5)
        # Specks of dirt
        steel *= 1 - 0.45 * np.clip((fine * 0.65 + mid * 0.35 - 0.68) / 0.08, 0, 1)
        # Paint and dirt are left at the edge
        edge = np.minimum(0.216 - np.abs(x), 0.161 - np.abs(z)) + 0.010 * (big - 0.5) + 0.006 * (mid - 0.5) + 0.004 * (fine - 0.5)
        k = np.clip((edge - 0.016) / 0.010, 0, 1)
        colour = (1 - k)[..., None] * np.array([0.085, 0.080, 0.070]) + (k * steel)[..., None] * np.array([1, 0.99, 0.96])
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


def connect(material, colour=None, orm=None, normal=None, factor=None, shade=None):
    """
    The pictures of a material, in the way that the glTF exporter understands. `factor` is a colour that the picture is multiplied with,
    `shade` a picture of the shadows for the second UV map.
    """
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
        if factor:
            f = n.new("ShaderNodeMix")
            f.data_type, f.blend_type, f.location = "RGBA", "MULTIPLY", (-300, 300)
            f.inputs[0].default_value = 1
            f.inputs[7].default_value = (*factor, 1)
            l.new(i.outputs["Color"], f.inputs[6])
            l.new(f.outputs[2], b.inputs["Base Color"])
        else:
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
        if shade:
            i, u = n.new("ShaderNodeTexImage"), n.new("ShaderNodeUVMap")
            i.image, i.location, u.uv_map, u.location = shade, (-300, -700), "shade", (-600, -700)
            l.new(u.outputs[0], i.inputs[0])
            l.new(i.outputs["Color"], o.inputs["Occlusion"])
        else:
            l.new(s.outputs[0], o.inputs["Occlusion"])
    if normal:
        i, m = n.new("ShaderNodeTexImage"), n.new("ShaderNodeNormalMap")
        i.image, i.location, m.location = normal, (-700, -400), (-300, -400)
        l.new(i.outputs["Color"], m.inputs["Color"])
        l.new(m.outputs[0], b.inputs["Normal"])
