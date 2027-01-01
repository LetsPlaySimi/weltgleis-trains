"""Where each painted face is in the texture of `paint`, and the pictures for the materials. All pictures are calculated; none is from a photo."""
import math
import os
import bpy
import numpy as np
import hood
from measures import *
from section import EDGE, MID, s_of, s_of_x, section
from shell import panes

SIZE = 4096
# The layout of `paint`, in pixels from the top left corner; the same for all three vehicles. Each side has two halves in rows below each
# other: left side front and rear, right side front and rear. The halves continue for OVER meters behind the middle.
WALL_SCALE, OVER, BOTTOM = 240.0, 0.50, 0.28
ROW = math.ceil((EDGE - BOTTOM) * WALL_SCALE) + 12
LONG = 13.35, 12.95  # meters before and behind the middle
WIDE_ROW = round((LONG[0] + OVER) * WALL_SCALE) + 12
# On the right of them: the front hood and the two end walls
COLUMN, FRONT_SCALE, END_SCALE = 3720, 250.0, 210.0
FRONT_ROW, REAR_ROW, END_ROW = 4, 1180, 1930
FRONT_HIGH = 3.70
# Below: the roof from above, with the front on the left. A square without detail for small gray parts
ROOF_SCALE = 150.0
ROOF_ROW = 4 * ROW + 8 + math.ceil((MID - EDGE) * ROOF_SCALE) + 6
PLAIN = 3400, 2760, 3400 + 560, 2760 + 200


def on_wall(y, s, right=False, rear=False):
    """The pixel of a place on the wall."""
    u = ((LONG[1] if rear else OVER) - y) if right else (y + (OVER if rear else LONG[0]))
    return 6 + u * WALL_SCALE, 6 + (2 * right + rear) * ROW + (EDGE - s) * WALL_SCALE


def place(island, pts, normals, shift=0.0):
    """The corners of a painted face in the texture. `shift`: how far the vehicle was moved."""
    pts = np.array(pts, float) - (0, shift, 0)
    c = pts.mean(0)
    right = c[0] < 0
    if island in ("wall", "cheek"):
        out = [on_wall(p[1], s_of(p[2]), right, c[1] > 0) for p in pts]
    elif island == "front":
        out = [(COLUMN + p[0] * FRONT_SCALE, FRONT_ROW + (hood.up(FRONT_HIGH) - hood.up(p[2])) * FRONT_SCALE) for p in pts]
    elif island in ("roof", "dome"):
        out = [(6 + (p[1] + 13.3) * ROOF_SCALE, ROOF_ROW + math.copysign(min(MID - s_of_x(p[0]), MID - EDGE), p[0]) * ROOF_SCALE) for p in pts]
    elif island == "end":
        # Seen from the outside: at the rear, +X is on the right
        k = 1 if c[1] > 0 else -1
        out = [(COLUMN - k * p[0] * END_SCALE, (REAR_ROW if k > 0 else END_ROW) + (TOP - p[2]) * END_SCALE) for p in pts]
    elif island in ("gray", "plow"):
        # Gray parts without detail. The place follows from two of the three directions, so that baked shadows do not overlap much.
        k = int(np.argmax(np.abs(np.cross(pts[1] - pts[0], pts[2] - pts[0]))))
        u, v = ((1, 2), (0, 2), (0, 1))[k]
        out = [(PLAIN[0] + 20 + (280 if island == "plow" else 0) + (p[u] * 97.0) % 200, PLAIN[1] + 20 + (p[v] * 97.0) % 150) for p in pts]
        # A face must not go across the edge of the square
        a = np.array(out)
        for q in (0, 1):
            if np.ptp(a[:, q]) > 75:
                a[:, q] = a[:, q].mean()
        out = [tuple(p) for p in a]
    return [(u / SIZE, 1 - v / SIZE) for u, v in out]


def regions(car):
    """For the liveries: pieces of the picture as (rows, columns, x, y, z, which), with the place on the vehicle for each of their pixels."""
    heights = np.linspace(BOTTOM - 0.05, TOP, 900)
    along = np.array([s_of(z) for z in heights])
    wide = np.array([section(s)[0] for s in along])
    out = []
    for right in (False, True):
        for rear in (False, True):
            top = (2 * right + rear) * ROW
            u = (np.arange(WIDE_ROW) + 0.5 - 6) / WALL_SCALE
            y = ((LONG[1] if rear else OVER) - u) if right else (u - (OVER if rear else LONG[0]))
            s = EDGE - (np.arange(ROW) + 0.5 - 6) / WALL_SCALE
            z, w = (np.interp(s, along, a)[:, None] for a in (heights, wide))
            shape = (ROW, WIDE_ROW)
            x = np.broadcast_to(-w if right else w, shape)
            out.append((slice(top, top + ROW), slice(0, WIDE_ROW), x.astype(np.float32), np.broadcast_to(y[None], shape).astype(np.float32), np.broadcast_to(z, shape).astype(np.float32), "right" if right else "left"))
    if car != "c":
        h, half = REAR_ROW - 20, 330
        ways = np.array([hood.up(z) for z in heights])
        z = np.interp(hood.up(FRONT_HIGH) - (np.arange(h) + 0.5) / FRONT_SCALE, ways, heights)
        x = np.broadcast_to((np.arange(2 * half) + 0.5 - half)[None] / FRONT_SCALE, (h, 2 * half))
        out.append((slice(FRONT_ROW, FRONT_ROW + h), slice(COLUMN - half, COLUMN + half), x.astype(np.float32), np.full(x.shape, -13.0, np.float32), np.broadcast_to(z[:, None], x.shape).astype(np.float32), "front"))
    for k, row in ((1, REAR_ROW), (-1, END_ROW)):
        h, half = 735, 300
        x = np.broadcast_to(-k * (np.arange(2 * half) + 0.5 - half)[None] / END_SCALE, (h, 2 * half))
        z = np.broadcast_to(TOP - (np.arange(h) + 0.5)[:, None] / END_SCALE, x.shape)
        out.append((slice(row, row + h), slice(COLUMN - half, COLUMN + half), x.astype(np.float32), np.full(x.shape, k * END, np.float32), z.astype(np.float32), "end"))
    return out


# [3] The joint above the coupler, which continues to the side window: x and z
JOINT_LINE = [(0.0, 1.373), (0.40, 1.377), (0.664, 1.40), (0.704, 1.402), (0.861, 1.437), (1.017, 1.487), (1.110, 1.522), (1.172, 1.548), (1.235, 1.577), (1.285, 1.597)]


def joints(car, hood_only=False):
    """A mask with the joints that are too fine for the model. `hood_only`: only the dark joints of the hood."""
    n = SIZE
    h = np.zeros((n, n), np.float32)

    def line(p, q, w=1.3, d=1.0):
        (u0, v0), (u1, v1) = p, q
        a, b, c, e = int(min(u0, u1) - 4), int(max(u0, u1) + 5), int(min(v0, v1) - 4), int(max(v0, v1) + 5)
        a, c, b, e = max(a, 0), max(c, 0), min(b, n), min(e, n)
        y, x = np.mgrid[c:e, a:b].astype(np.float32)
        du, dv = u1 - u0, v1 - v0
        k = np.clip(((x - u0) * du + (y - v0) * dv) / max(du * du + dv * dv, 1e-9), 0, 1)
        far = np.hypot(x - u0 - k * du, y - v0 - k * dv)
        h[c:e, a:b] = np.minimum(h[c:e, a:b], -d * np.clip(1 - far / w, 0, 1))

    def path(points, right, rear, **k):
        p = [on_wall(y, s_of(z), right, rear) for y, z in points]
        for a, b in zip(p, p[1:]):
            line(a, b, **k)

    def box(y0, y1, z0, z1, right, **k):
        path([(y0, z0), (y1, z0), (y1, z1), (y0, z1), (y0, z0)], right, y0 > 0, **k)

    for right in (False, True):
        if car != "c":
            path([(hood.front(x, z)[1], z) for x, z in JOINT_LINE if x > 1.0] + [(-12.40, 1.603)], right, False, w=2.2)
            path([(SEAM, 3.075), (SEAM, 3.63)], right, False, w=1.8)
            # The edge above the side window goes on to the joint with the wall
            path([(-11.22, 3.075), (SEAM, 3.075)], right, False, w=1.8)
            path([(-11.215, 1.72), (-11.215, 0.94)], right, False, w=1.4)
            path([(-12.47, 1.56), (-12.47, LOWER)], right, False, w=1.3)
        if hood_only:
            continue
        for y0, y1 in ((-7.35, -6.25), (-5.95, -4.55), (-1.75, -0.45), (0.45, 1.75), (4.55, 5.95), (6.25, 7.35)):
            box(y0, y1, 0.655, 0.90, right)
        for rear in (False, True):
            k = 1 if rear else -1
            path([(0, 0.935), (k * 12.8, 0.935)], right, rear, d=0.5)
            path([(k * 4.30, 0.935), (k * 4.30, SILL)], right, rear, d=0.6)
            path([(0, 3.12), (k * (12.8 if rear or car == "c" else -SEAM), 3.12)], right, rear, d=0.3)
            if rear or car == "c":
                box(*sorted((k * 11.1, k * 12.2)), 0.56, 0.88, right)
        # The lid below the second window, and the sign on the hood [3]
        if car == "b":
            box(-7.95, -6.45, 1.20, 1.49, right)
        if car != "c":
            path([(-11.86, 0.71), (-11.86, 0.885), (-11.33, 0.885), (-11.42, 0.71), (-11.86, 0.71)], right, False, d=0.6)
    if car != "c":
        # Across the front: the joint below the lamps
        for side in (-1, 1):
            p = [(COLUMN + side * x * FRONT_SCALE, FRONT_ROW + (hood.up(FRONT_HIGH) - hood.up(z)) * FRONT_SCALE) for x, z in JOINT_LINE if x > 0.6]
            for a, b in zip(p, p[1:]):
                line(a, b, w=2.2)
    return -h


def seams(car):
    """The normal map of `paint`."""
    h = -joints(car)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.55
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.55
    # Here the rows go from the top; in glTF, green points up.
    v = np.stack([-gx, gy, np.ones_like(h)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return (v * 0.5 + 0.5)[::-1]


LOWER = 0.53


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


# ---- Fine textures that repeat, for the cab. Each gives how light it is (1 is the plain colour), how rough, how metallic, and its normal map.

def grain(shape, wave, seed, wide=0.5):
    """Noise that repeats without a seam, with bumps of about `wave` pixels, and with 1 for its usual strength."""
    f = np.hypot(np.fft.fftfreq(shape[0])[:, None], np.fft.rfftfreq(shape[1])[None])
    f[0, 0] = 1
    a = np.random.default_rng(seed).standard_normal(shape, np.float32)
    a = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-(np.log(f * wave) / wide) ** 2 / 2), shape)
    return (a / a.std()).astype(np.float32)


def _normals(slope_x, slope_y):
    n = np.stack([-slope_x, -slope_y, np.ones_like(slope_x)], 2)
    return n / np.linalg.norm(n, axis=2, keepdims=True) * 0.5 + 0.5


def _slopes(h, pixel):
    """How steep a height in metres is, with the first row below."""
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * pixel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * pixel)


def _bumps(shape, wave, seed, steep):
    """Bumps whose sides have this slope."""
    x, y = _slopes(grain(shape, wave, seed), 1)
    k = steep / x.std()
    return x * k, y * k


def _add(*slopes):
    return sum(s[0] for s in slopes), sum(s[1] for s in slopes)


def _scratches(n, count, seed, length=(0.05, 0.3), wide=0.7):
    """Fine lines in all directions, across the edges to the other side."""
    r, out = np.random.default_rng(seed), np.zeros((n, n), np.float32)
    for _ in range(count):
        x, y, a, l, deep = r.random() * n, r.random() * n, r.random() * 6.28, r.uniform(*length) * n, r.uniform(0.25, 1)
        t = np.arange(0, l, 0.5)
        bend = r.normal() * 0.15 * t * t / l
        px, py = x + math.cos(a) * t - math.sin(a) * bend, y + math.sin(a) * t + math.cos(a) * bend
        np.maximum.at(out, (py.astype(int) % n, px.astype(int) % n), (deep * np.sin(np.pi * t / l) ** 0.5).astype(np.float32))
    return out


def moulded(n=1024):
    """Plastic from a mould: a fine grain, slightly uneven, wiped, with a few scratches."""
    s = (n, n)
    wiped, lines = np.clip(grain(s, 190, 1) * 0.6 + grain(s, 60, 2) * 0.4, -2, 2), _scratches(n, 46, 3)
    tone = 1 + 0.014 * grain(s, 5, 4) + 0.008 * wiped - 0.05 * lines
    rough = 0.46 + 0.040 * wiped + 0.02 * grain(s, 5, 5) + 0.12 * lines
    return tone, rough, None, _normals(*_add(_bumps(s, 4.5, 6, 0.034), _bumps(s, 34, 7, 0.006)))


def speckled(n=1024):
    """The floor: rubber with light and dark specks, with the dust of shoes."""
    s = (n, n)
    a, b, dust = grain(s, 5, 21), grain(s, 7, 22), np.clip(grain(s, 150, 23) * 0.6 + grain(s, 30, 24) * 0.4, -2, 2)
    tone = 1 + 0.9 * np.clip((a - 1.5) / 0.3, 0, 1) - 0.45 * np.clip((b - 1.4) / 0.3, 0, 1) + 0.10 * np.clip(dust, 0, 2) + 0.04 * grain(s, 3, 25)
    return tone, 0.58 + 0.07 * dust, None, _normals(*_bumps(s, 7, 26, 0.09))


def squares(n=512):
    """Cloth of the seats: small dark squares in rows, a short pile, rubbed and faded in places. One tile has four by four."""
    s = (n, n)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    wobble = 0.012 * grain(s, 9, 41)
    d = np.maximum(np.abs((x * 4) % 1 - 0.5), np.abs((y * 4) % 1 - 0.5)) + wobble
    dark = np.clip((0.23 - d) / 0.03, 0, 1)
    fuzz, worn = grain(s, 2.4, 42), grain(s, 110, 43)
    tone = (1 - 0.68 * dark) * (1 + 0.09 * fuzz + 0.06 * worn)
    a, b = _slopes(0.00005 * fuzz + 0.00012 * dark, 0.16 / n)
    return tone, 0.93 + 0.03 * fuzz, None, _normals(a * 0.55, b * 0.55)


def drops(n=1024):
    """Plate with raised drops in pairs, each pair across the next. Between them is dirt, and shoes have polished their tops."""
    cells, metre = 8, 0.24
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n * cells
    h = np.zeros((n, n))
    size = metre / cells
    for i in range(-1, cells + 1):
        for j in range(-1, cells + 1):
            u, v = (x - i - 0.5) * size, (y - j - 0.5) * size
            near = (abs(u) < size) & (abs(v) < size)
            u, v = u[near], v[near]
            if (i + j) % 2:
                u, v = -v, u
            for side in (-0.0046, 0.0046):
                # A drop is pointed at both ends and a little bent.
                w = v - side - 0.0010 * np.cos(u / 0.012 * math.pi / 2)
                q = 1 - (u / 0.0145) ** 2 - (w / 0.0030) ** 2
                h[near] = np.maximum(h[near], np.clip(q * 1.5, 0, 1) ** 0.6)
    s = (n, n)
    big, fine, lines = grain(s, 170, 31), grain(s, 4, 32), _scratches(n, 260, 33, (0.02, 0.12))
    dirt = np.clip((1 - h) * (0.30 + 0.16 * big) + 0.05 * fine, 0, 0.75)
    edge = np.clip(1 - np.abs(h - 0.25) / 0.25, 0, 1)
    tone = (1 - dirt) * (0.86 + 0.14 * h) * (1 - 0.35 * edge) + 0.10 * lines
    rough = 0.40 + 0.35 * dirt - 0.12 * h + 0.03 * fine
    metal = np.clip(1 - 0.7 * dirt, 0, 1)
    return tone, rough, metal, _normals(*_add(_slopes(h * 0.0013, metre / n), _bumps(s, 3.5, 34, 0.03)))


def ribs(n=512):
    """Cloth of the seats: ribs lengthwise, woven across, rubbed and faded in places."""
    s = (n, n)
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n
    wave = 0.5 + 0.5 * np.cos(2 * math.pi * 32 * x + 0.35 * grain(s, 40, 41))
    yarn = 0.5 + 0.5 * np.cos(2 * math.pi * 86 * y + math.pi * np.floor(64 * x))
    fuzz, worn = grain(s, 2.8, 42), grain(s, 110, 43)
    h = 0.0006 * np.sqrt(wave) + 0.00016 * yarn * wave + 0.00004 * fuzz
    tone = (0.50 + 0.55 * wave) * (0.86 + 0.20 * yarn) * (1 + 0.10 * fuzz + 0.08 * worn)
    a, b = _slopes(h, 0.10 / n)
    return tone, 0.93 + 0.03 * fuzz, None, _normals(a * 0.55, b * 0.55)


def holes(n=256):
    """Sheet with small holes, for the air."""
    y, x = ((np.mgrid[0:n, 0:n] + 0.5) / n * 12) % 1 - 0.5
    r = np.hypot(x, y) * 0.008
    open_ = np.clip((0.0022 - r) / 0.0003, 0, 1)
    return 1 - 0.96 * open_, 0.5 + 0.4 * open_, None, _normals(*_slopes(-0.0002 * open_, 0.096 / n))


FINE = {"moulded": moulded, "speckled": speckled, "squares": squares, "drops": drops, "ribs": ribs, "holes": holes}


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
