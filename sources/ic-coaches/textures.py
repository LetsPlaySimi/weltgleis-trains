"""Where every painted face lies in `paint`, and the pictures for the materials. All of them are calculated here; none is from a photo."""
import math
import os
import bpy
import numpy as np
import body
import nose
from measures import *

SIZE = 4096
# The layout of `paint`, the same for both vehicles, in pixels from the top left corner. Each side is cut at Y = 0 into two rows:
# left front, left rear (front on the left), right rear, right front (front on the right). Beside them the roof in two columns.
SIDE_SCALE, FRONT_SCALE = 255.0, 280.0  # pixels for a metre
ROOF_SCALE, ROOF_ACROSS = 205.0, 110.0  # along the coach and across it
LONG, HIGHEST, LOWEST = 13.2, 3.45, 0.50
MARGIN, ROW = 8, 758
ROWS = {(1, -1): MARGIN, (1, 1): MARGIN + ROW, (-1, 1): MARGIN + 2 * ROW, (-1, -1): MARGIN + 3 * ROW}  # (side, half): z = HIGHEST
ROOF = {-1: 3566, 1: 3916}  # the middle line of the roof of the front half and of the rear half, the front at the top
ROOF_HALF = 171  # as far as the dome of the driving trailer may reach
ROW_FRONT = 3046  # the upper edge of the ends
COLUMN_FRONT, COLUMN_REAR = 480, 1400  # their middle lines, seen from outside
END_TOP = 4.06
CLOTH = 2000, 3060, 256  # the cloth for the heads: x, y, size

# How far the front reaches along its surface beside the middle, halfway up
_x = np.linspace(0, nose.FACE, 60)
_q = np.array([nose.front(x, nose.s_of(2.3)) for x in _x])
_g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_q, axis=0), axis=1))])


def spread(x):
    return float(np.interp(abs(x), _x, _g)) * (1 if x > 0 else -1)


def _s(p):
    """How far up the front a point is."""
    lo, hi = 0.0, nose.S_TOP + 0.1
    s = np.linspace(lo, hi, 70)
    for _ in range(3):
        d = [np.linalg.norm(nose.front(p[0], q) - p) for q in s]
        k = int(np.argmin(d))
        s = np.linspace(s[max(k - 1, 0)], s[min(k + 1, len(s) - 1)], 12)
    return float(s[np.argmin([np.linalg.norm(nose.front(p[0], q) - p) for q in s])])


def place(island, pts, normals):
    """The corners of a painted face in the texture."""
    c = pts.mean(0)
    half = 1 if c[1] > 0 else -1
    if island == "front":
        out = [(COLUMN_FRONT + spread(p[0]) * FRONT_SCALE, ROW_FRONT + (nose.S_TOP - _s(p)) * FRONT_SCALE) for p in pts]
    elif island == "end":
        out = [((COLUMN_REAR if half > 0 else COLUMN_FRONT) - half * p[0] * FRONT_SCALE, ROW_FRONT + (END_TOP - p[2]) * FRONT_SCALE) for p in pts]
    elif island == "roof":
        out = [(ROOF[half] + math.copysign(min(body.arc(p[0], p[2]) * ROOF_ACROSS, ROOF_HALF), p[0]), MARGIN + (p[1] + (LONG if half < 0 else 0)) * ROOF_SCALE) for p in pts]
    elif island == "cloth":
        x, y, n = CLOTH
        lo, hi = pts.min(0), pts.max(0)
        out = [(x + n * (0.1 + 0.8 * (p[0] - lo[0]) / (hi[0] - lo[0])), y + n * (0.9 - 0.8 * (p[2] - 0.98) / 0.22)) for p in pts]
    else:
        s = 1 if c[0] > 0 else -1
        for_corner = lambda x, y: y + math.copysign(0.6 * max(body.taper(y) - abs(x), 0) if abs(y) > 11 else 0, y)
        out = [(MARGIN + (s * for_corner(p[0], p[1]) + (LONG if s * half < 0 else 0)) * SIDE_SCALE, ROWS[s, half] + (HIGHEST - max(p[2], LOWEST)) * SIDE_SCALE) for p in pts]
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
    i.save(quality=93 if colour else 86) if kind == "JPEG" else i.save()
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


def normals(h, k=0.55):
    """The normal map of a height in pixels, with the first row at the top."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    # Green points up in glTF
    v = np.stack([-gx, gy, np.ones_like(h)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return (v * 0.5 + 0.5)[::-1]


def seams(trailer):
    """Joints between the sheets and the ribs of the roof, which are too fine to be modelled."""
    h = np.zeros((SIZE, SIZE), np.float32)

    def line(u0, v0, u1, v1, w=1.4, d=1.0):
        u0, u1, v0, v1 = min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1)
        a, b, c, e = int(max(u0 - 4, 0)), int(u1 + 5), int(max(v0 - 4, 0)), int(v1 + 5)
        y, x = np.mgrid[c:e, a:b].astype(np.float32)
        q = np.maximum(np.maximum(u0 - x, x - u1), np.maximum(v0 - y, y - v1))
        h[c:e, a:b] = np.minimum(h[c:e, a:b], -d * np.clip(1 - np.maximum(q, 0) / w, 0, 1))

    def along(y0, y1, z, **k):
        for (s, half), row in ROWS.items():
            a, b = (max(y0, 0), y1) if half > 0 else (y0, min(y1, 0))
            if b > a:
                U = lambda y: MARGIN + (s * y + (LONG if s * half < 0 else 0)) * SIDE_SCALE
                line(U(a), row + (HIGHEST - z) * SIDE_SCALE, U(b), row + (HIGHEST - z) * SIDE_SCALE, **k)

    def upright(y, z0, z1, **k):
        for (s, half), row in ROWS.items():
            if y * half > 0:
                u = MARGIN + (s * y + (LONG if s * half < 0 else 0)) * SIDE_SCALE
                line(u, row + (HIGHEST - z1) * SIDE_SCALE, u, row + (HIGHEST - z0) * SIDE_SCALE, **k)

    first = SEAM if trailer else -TAPER
    along(first, TAPER, SOLE + 0.215, d=0.5)  # [3] the edge of the strong beam below the wall
    along(first, TAPER, WALL_TOP, d=0.35)
    along(first, TAPER, GUTTER + 0.012, d=0.8, w=2.0)
    for y in (TAPER, -TAPER)[:1 if trailer else 2]:
        upright(y, APRON, HIGHEST, d=0.7)
    # Flaps in the skirt between the bogies
    for y in (-6.3, -4.9, -3.4, -1.9, -0.6, 0.7, 2.1, 3.7, 5.2, 6.4):
        upright(y, LOWEST, SOLE, d=0.7)
    if trailer:
        upright(SEAM, SOLE, HIGHEST, w=2.6, d=2.2)
        along(-11.85, SEAM, 1.12, w=2.2, d=1.8)
        upright(-11.85, SOLE, 1.12, w=2.0, d=1.6)
        along(-12.9, -11.3, SOLE, w=1.8, d=1.4)
    # The roof: its middle part has ribs along the coach, the ends are smooth [3]
    ribbed = 10.55
    girth = body.GIRTH - body.EDGE_L
    for half, mid in ROOF.items():
        a, b = ((-ribbed if not trailer else SEAM + 0.03) + LONG, LONG) if half < 0 else (0, ribbed)
        v0, v1 = int(MARGIN + a * ROOF_SCALE), int(MARGIN + b * ROOF_SCALE)
        u = np.arange(int(mid - girth * ROOF_ACROSS), int(mid + girth * ROOF_ACROSS))
        q = np.abs((u + 0.5 - mid) / ROOF_ACROSS)
        # Beads of 25 mm, every 0.115 m, not in the very middle
        k = np.abs((q / 0.115) % 1 - 0.5) * 0.115
        bead = np.clip(1.4 - k / 0.012, 0, 1) * (q > 0.10)
        h[v0:v1, u[0]:u[-1] + 1] = np.maximum(h[v0:v1, u[0]:u[-1] + 1], bead[None].astype(np.float32) * 1.3)
        for y in (-8.1, -5.4, -2.7, 2.7, 5.4, 8.1, *((-ribbed, ribbed) if not trailer else (SEAM, ribbed))):
            if y * half > 0:
                v = MARGIN + (y + (LONG if half < 0 else 0)) * ROOF_SCALE
                line(mid - girth * ROOF_ACROSS, v, mid + girth * ROOF_ACROSS, v, d=0.9)
    return normals(h)


def slats():
    """Upright bars in front of a dark space, for the air inlets. One tile is 0.1 m wide."""
    x = (np.arange(256) + 0.5) / 256
    k = (x * 4) % 1
    b = np.clip(np.minimum(k - 0.16, 0.60 - k) / 0.07, 0, 1)
    colour = 0.004 + b * (0.055 + 0.035 * np.clip((0.5 - k) * 2, 0, 1))
    return np.repeat(np.repeat(colour[None, :, None], 32, 0), 3, 2)


def buffers():
    """The faces of the two buffers beside each other: dark, worn plastic with a lighter ring where others rub [3]. The game adds the grease."""
    h, w = 256, 420
    out = []
    for seed in range(2):
        x, z = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * 0.60, ((np.arange(h) + 0.5) / h - 0.5) * 0.36)
        p = np.stack([x, z, np.full_like(x, 0.37)], 2)
        mid, big = noise(p, 90, seed + 5), noise(p, 16, seed + 9)
        r = np.hypot(x / 1.35, z) + 0.02 * (big - 0.5)
        ring = np.clip(1 - np.abs(r - 0.085) / 0.028, 0, 1)
        k = 0.045 + 0.012 * (mid - 0.5) + 0.07 * ring * (0.4 + big)
        out.append(k[..., None] * np.array([1, 0.99, 0.96]))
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
