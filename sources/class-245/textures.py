"""Where every painted face lies in `paint`, and the pictures for the materials. All of them are calculated here; none is from a photo."""
import math
import os
import bpy
import numpy as np
import body
from measures import *

SIZE = 4096
# The layout of `paint`, in pixels from the top left corner. Sides and roof have SIDE_SCALE pixels for a metre, the two fronts FRONT_SCALE.
SIDE_SCALE, FRONT_SCALE = 221.0, 620.0
MIDDLE = 2048
ROW_LEFT, ROW_RIGHT = 8, 692  # Z = HIGHEST of the left side (+X, front on the left) and of the right side (-X, front on the right)
ROW_ROOF = 1632  # the middle line of the roof, seen from above with the front on the left
ROW_FRONT, COLUMN_FRONT, COLUMN_REAR = 1902, 726, 2168  # upper edge and middle line of the fronts
COLUMN_GABLE, ROW_GABLE = 3480, (1930, 2170)  # the ends of the high roof above the cabs, front and rear
HIGHEST = 3.86


def _s(p):
    """How far up the front a point is."""
    x, y, z = p
    k = (x / 1.15) ** 2
    front = 1 - np.clip((body._ml - body.s_of(3.2)) / (body.S_ROOF - body.s_of(3.2)), 0, 1)
    d = (body._mp[:, 0] + 0.035 * k * front - y) ** 2 + (body._mp[:, 1] - z) ** 2
    i = int(np.argmin(d))
    a, b = max(i - 1, 0), min(i + 1, len(d) - 1)
    # Between the points of the line: the lowest place of the parabola through three distances
    if 0 < i < len(d) - 1:
        c = d[a] - 2 * d[i] + d[b]
        if c > 1e-15:
            return float(body._ml[i] + (body._ml[b] - body._ml[a]) / 2 * 0.5 * (d[a] - d[b]) / c)
    return float(body._ml[i])


def place(island, pts, normals):
    """The corners of a painted face in the texture."""
    if island.endswith("_bar"):
        # Thin bars have the colour of the place where they stand, and no place of their own.
        c = pts.mean(0)
        return place(island[:-4], np.array([c]), None) * len(pts)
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
            out.append(((COLUMN_REAR if rear else COLUMN_FRONT) + q[0] * FRONT_SCALE, ROW_FRONT + (body.S_ROOF - _s(q)) * FRONT_SCALE))
    elif island == "roof":
        out = [(MIDDLE + p[1] * SIDE_SCALE, ROW_ROOF + p[0] * SIDE_SCALE) for p in pts]
    elif island == "gable":
        rear = c[1] > 0
        out = [(COLUMN_GABLE + (-p[0] if rear else p[0]) * SIDE_SCALE, ROW_GABLE[int(rear)] + (4.21 - p[2]) * SIDE_SCALE) for p in pts]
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
        U, W = lambda y: MIDDLE + s * y * SIDE_SCALE, lambda z: row + (HIGHEST - z) * SIDE_SCALE
        # Frame and wall, beside the machine room and below the cabs
        line(U(-6.07), W(SOLE_MID), U(6.07), W(SOLE_MID))
        for k in (-1, 1):
            line(U(k * 6.09), W(SOLE), U(k * 7.13), W(SOLE), d=0.6)
            line(U(k * 7.23), W(SOLE), U(k * 8.50), W(SOLE), d=0.6)
            line(U(k * CAB_END), W(3.29), U(k * CAB_END), W(0.98), 2.0)
            line(U(k * 7.865), W(1.36), U(k * 7.865), W(0.83), d=0.35)
        # Posts welded to the wall [2]
        for y in (-5.87, -4.66, -3.93, 0.37, -1.03, 4.66, 5.87):
            for d in (-0.040, 0.040):
                line(U(y + d), W(3.11), U(y + d), W(SOLE_MID + 0.01), 1.2, 0.45)
        line(U(-6.02), W(3.13), U(6.02), W(3.13), 1.2, 0.5)
    # Lids in the roof of the cab, the rear one over the air conditioner
    for k in (-1, 1):
        X, Y = lambda y: MIDDLE + y * SIDE_SCALE, lambda x: ROW_ROOF + x * SIDE_SCALE
        for y in (6.14, 6.95):
            line(X(k * y), Y(-0.62), X(k * y), Y(0.62), d=0.8)
        for x in (-0.62, 0.62):
            line(X(k * 6.14), Y(x), X(k * 6.95), Y(x), d=0.8)
    for k in (-1, 1):
        line(MIDDLE + k * 7.62 * SIDE_SCALE, ROW_ROOF - 1.04 * SIDE_SCALE, MIDDLE + k * 7.62 * SIDE_SCALE, ROW_ROOF + 1.04 * SIDE_SCALE, d=0.5)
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


FOLD = 0.030  # metres from one bar of a mesh to the next [3]


def _meshes():
    """For every mesh in the sides: its place in the picture, how far each pixel is into a fold from 0 to 1, and whether it is one of the dark ones."""
    for row, s in ((ROW_LEFT, 1), (ROW_RIGHT, -1)):
        motors, *others = body.inlets_of(s)
        for (y0, z0, y1, z1), dark in [(q, False) for q in motors] + [(q, True) for group in others for q in group]:
            u0, u1 = sorted((MIDDLE + s * y0 * SIDE_SCALE, MIDDLE + s * y1 * SIDE_SCALE))
            here = slice(int(row + (HIGHEST - z1) * SIDE_SCALE), int(row + (HIGHEST - z0) * SIDE_SCALE) + 1), slice(int(u0), int(u1) + 1)
            x = (np.arange(here[1].start, here[1].stop) + 0.5 - u0) / SIDE_SCALE / FOLD
            yield here, (0.5 + 0.5 * np.cos(2 * math.pi * x))[None].astype(np.float32), dark


def grilles(image):
    """Draws the meshes of the inlets into a finished `paint` (sRGB, rows from the top): bars in the colour of the wall and dark gaps."""
    for here, fold, dark in _meshes():
        image[here] *= ((0.20 + 0.30 * fold) if dark else (0.42 + 0.50 * fold))[..., None]
    return image


def wire(n=256, holes=8):
    """Woven wire over the fans, with the dark below it."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * holes
    d = np.minimum(np.abs(x % 1 - 0.5), np.abs(y % 1 - 0.5))
    k = np.clip((0.5 - np.maximum(np.abs(x % 1 - 0.5), np.abs(y % 1 - 0.5))) / 0.13, 0, 1)
    return (0.004 + 0.085 * (1 - k))[..., None] * np.array([1, 1, 1.02])


def buffers():
    """The faces of the two buffers beside each other, after photos: rubbed steel with scratches and specks. The game adds the grease."""
    h, w = 384, 664
    out = []
    for seed in range(2):
        x, z = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * 0.584, ((np.arange(h) + 0.5) / h - 0.5) * 0.338)
        p = np.stack([x, z, np.full_like(x, 0.37)], 2)
        fine, mid, big = noise(p, 420, seed), noise(p, 90, seed + 5), noise(p, 16, seed + 9)
        scratch = noise(p * np.array([0.25, 1, 1]), 500, seed + 3)
        steel = 0.150 + 0.05 * (scratch - 0.5) + 0.05 * (mid - 0.5) + 0.14 * (big - 0.5)
        # Specks of dirt
        steel *= 1 - 0.45 * np.clip((fine * 0.65 + mid * 0.35 - 0.68) / 0.08, 0, 1)
        # Paint and dirt are left at the edge
        edge = np.minimum(0.292 - np.abs(x), 0.169 - np.abs(z)) + 0.010 * (big - 0.5) + 0.006 * (mid - 0.5) + 0.004 * (fine - 0.5)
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
