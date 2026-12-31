"""Where every painted face lies in `paint`, and the pictures for the materials. All of them are calculated here; none is from a photo."""
import math
import os
import bpy
import numpy as np
import nose
from measures import *
from shell import COACH, CUPBOARD, DEEP, MID, TRAILER, TRAILER_CUPBOARD, s_of, s_of_x, section

SIZE = 4096
# The layout of `paint`, in pixels from the top left corner; the same for both vehicles. Each side is divided into two halves in rows below
# each other: left side front and rear, right side front and rear. Both halves go on for OVER metres behind the middle.
WALL_SCALE, ROW, OVER, LOW = 240.0, 894, 0.85, 0.50
LONG = 13.50, 13.25  # what fits before and behind the middle
# On the right of them: the front of the driving trailer, and the two end walls
COLUMN, FRONT_SCALE, END_SCALE = 3773, 294.0, 220.0
FRONT_TOP, REAR_ROW, END_ROW = 4.06, 1520, 2342
# Below: the roof seen from above, front on the left
ROOF_SCALE, ROOF_ROW = 150.0, 3790


def on_wall(y, s, right=False, rear=False):
    """The pixel of a place on the wall."""
    if right:
        u = (LONG[1] if rear else OVER) - y
    else:
        u = y + (OVER if rear else LONG[0])
    return 6 + u * WALL_SCALE, 4 + (2 * right + rear) * ROW + (EDGE - s) * WALL_SCALE


def place(island, pts, normals, shift=0.0):
    """The corners of a painted face in the texture. `shift`: how far the vehicle was moved."""
    pts = np.array(pts, float) - (0, shift, 0)
    c = pts.mean(0)
    right = c[0] < 0
    out = []
    if island == "wall":
        rear = c[1] > 0
        out = [on_wall(p[1], s_of(p[2]), right, rear) for p in pts]
    elif island == "cheek":
        for x, y, z in pts:
            yc, a = nose.y_corner(z), abs(nose.a_of(x, z))
            if y < yc - 1e-4:
                y = yc - (1 - a) * nose.ARC
            out.append(on_wall(y, s_of(z), right))
    elif island == "front":
        out = [(COLUMN + p[0] * FRONT_SCALE, 4 + (FRONT_TOP - nose.up_front(p[2])) * FRONT_SCALE) for p in pts]
    elif island == "roof":
        out = [(4 + (p[1] + 13.3) * ROOF_SCALE, ROOF_ROW + math.copysign(MID - s_of_x(p[0]), p[0]) * ROOF_SCALE) for p in pts]
    elif island == "end":
        # Seen from outside: at the rear +X is on the right
        k = 1 if c[1] > 0 else -1
        out = [(COLUMN - k * p[0] * END_SCALE, (REAR_ROW if k > 0 else END_ROW) + (TOP - p[2]) * END_SCALE) for p in pts]
    return [(u / SIZE, 1 - v / SIZE) for u, v in out]


def regions(trailer):
    """
    For painting: the pieces of the picture as (rows, columns, x, y, z, which), with the place on the vehicle for each of their pixels.
    x, y and z are pictures of the size of the piece, z and x without the shift of the driving trailer.
    """
    heights = np.linspace(LOW - 0.1, TOP, 900)
    along = np.array([s_of(z) for z in heights])
    wide = np.array([section(s)[0] if z >= SOLE else nose.broad(z) if trailer else SIDE for s, z in zip(along, heights)])
    corner = np.array([nose.y_corner(z) for z in heights])
    out = []
    for right in (False, True):
        for rear in (False, True):
            top, columns = 4 + (2 * right + rear) * ROW, 3450
            u = (np.arange(columns) + 0.5 - 6) / WALL_SCALE
            y = ((LONG[1] if rear else OVER) - u) if right else (u - (OVER if rear else LONG[0]))
            s = EDGE - (np.arange(ROW) + 0.5) / WALL_SCALE
            z, w, c = (np.interp(s, along, a)[:, None] for a in (heights, wide, corner))
            y = np.broadcast_to(y[None], (ROW, columns)).copy()
            x = np.broadcast_to(w, y.shape).copy()
            if trailer and not rear:
                # Around the corner, y goes on as the way along the hood
                a = 1 - (c - y) / nose.ARC
                bent = y < c
                x = np.where(bent, w * np.interp(a, nose._arc, nose._q), x)
            out.append((slice(top, top + ROW), slice(0, columns), (-x if right else x).astype(np.float32), y.astype(np.float32), np.broadcast_to(z, y.shape).astype(np.float32), "right" if right else "left"))
    if trailer:
        h, half = REAR_ROW - 8, 322
        up = FRONT_TOP - (np.arange(h) + 0.5) / FRONT_SCALE
        z = np.interp(up, [nose.up_front(q) for q in heights], heights)
        x = np.broadcast_to((np.arange(2 * half) + 0.5 - half)[None] / FRONT_SCALE, (h, 2 * half))
        out.append((slice(4, 4 + h), slice(COLUMN - half, COLUMN + half), x.astype(np.float32), np.full(x.shape, -13.4, np.float32), np.broadcast_to(z[:, None], x.shape).astype(np.float32), "front"))
    for k, row in ((1, REAR_ROW), (-1, END_ROW)):
        h, half = 812, 312
        x = np.broadcast_to(-k * (np.arange(2 * half) + 0.5 - half)[None] / END_SCALE, (h, 2 * half))
        z = np.broadcast_to(TOP - (np.arange(h) + 0.5)[:, None] / END_SCALE, x.shape)
        out.append((slice(row, row + h), slice(COLUMN - half, COLUMN + half), x.astype(np.float32), np.full(x.shape, k * END, np.float32), z.astype(np.float32), "end"))
    return out


SLAT = 8 / WALL_SCALE  # metres from one slat of the grilles to the next: whole pixels, so that all are the same


def grilles(trailer, image):
    """Draws the slats of all grilles in the walls into the picture of `paint` (rows from the top, sRGB): grey metal with dark gaps. [3]"""
    bright, gap = np.array((0.60, 0.61, 0.60), np.float32), np.array((0.13, 0.135, 0.14), np.float32)
    for rows, columns, x, y, z, which in regions(trailer):
        if which not in ("left", "right"):
            continue
        for a, b, low, high in (TRAILER if trailer else COACH)[which]["louvres"] + (nose.slotted()[which] if trailer else []):
            inside = (y > a) & (y < b) & (z > low) & (z < high)
            k = ((y - a) / SLAT) % 1
            c = np.clip(np.minimum(k - 0.02, 0.62 - k) * 8 + 0.5, 0, 1)[..., None]
            c = (gap + (bright - gap) * c) * np.where(high - z < 0.035, 0.6, 1.0)[..., None]  # in the shadow of the frame
            image[rows, columns] = np.where(inside[..., None], c, image[rows, columns])


def mask(x, z):
    """Above 0 on the grey field around the windscreen and on the roof above it, as in photos [3]; in metres from its edge."""
    q = np.linspace(1.40, 4.30, 600)
    line = np.interp(q, (1.493, 1.51, 1.55, 1.612, 1.70, 1.85, 2.10, 2.57, 3.00, 3.51, 3.97, 4.08, 4.14, 4.20), (0.10, 0.50, 0.62, 0.70, 0.76, 0.81, 0.86, 0.91, 0.95, 1.00, 1.05, 1.12, 1.24, 1.45))
    k = np.hanning(41)
    line = np.convolve(np.pad(line, 20, "edge"), k / k.sum(), "valid")
    side = np.interp(z, q, line)
    return np.minimum(side - np.abs(x), (z - 1.493) * 0.7)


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


# [2], [3] The hood of plastic ends in a wide joint around the window, and another one is above its lower part: y, z; half as wide as this, in pixels
HOOD_JOINTS = [([(-11.17, EDGE - 0.02), (-11.17, 3.14), (-11.50, 3.135), (-11.65, 3.10), (-11.80, 3.03), (-11.93, 2.94), (-12.05, 2.81), (-12.15, 2.67), (-12.24, 2.50), (-12.32, 2.32), (-12.37, 2.18), (-12.41, 2.02), (-12.435, 1.88), (-12.45, 1.70),
                 (-12.45, 1.58), (-12.435, 1.47), (-12.39, 1.31), (-12.33, 1.20), (-12.25, 1.06), (-12.14, 0.975)], 3.4), ([(-12.25, 1.05), (-13.55, 1.05)], 1.9)]


def seams(trailer, joints_only=False):
    """The normal map of `paint`: joints between the sheets and around the lids, which are too fine to be modelled."""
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
        p = [on_wall(y, s, right, rear) for y, s in points]
        for a, b in zip(p, p[1:]):
            line(a, b, **k)

    def box(y0, y1, z0, z1, right, rear, **k):
        path([(y0, z0), (y1, z0), (y1, z1), (y0, z1), (y0, z0)], right, rear, **k)

    top = EDGE - 0.02
    for right in (False, True):
        for rear in () if joints_only else (False, True):
            k = 1 if rear else -1
            front = trailer and not rear
            # Sheets of the wall
            path([(k * 0.0, 3.105), (k * (10.9 if front else 13.1), 3.105)], right, rear, d=0.35)
            for y in ((5.62, 8.62) if trailer else (4.0, 7.75)):
                path([(k * y, SOLE if y > 8.5 else SILL), (k * y, top)], right, rear, d=0.35)
            path([(0.0, 0.80), (k * 5.6, 0.80)], right, rear, d=0.3)
            path([(k * (11.4 if trailer else 11.35), 1.13), (k * (9.0 if front else 13.0), 1.13)] if not front else [(-8.0, 1.13), (-12.10, 1.13)], right, rear, d=0.3)
            if not front:
                path([(k * 13.06, SOLE), (k * 13.06, top)], right, rear, d=0.5)
                # The lid at the corner [3]
                a, b = sorted((k * 12.74, k * 13.03))
                box(a, b, 1.005, 1.215, right, rear)
                box(a + 0.035, b - 0.035, 1.03, 1.19, right, rear, d=0.6)
            if trailer:
                a, b = sorted((k * 5.55, k * 8.62))
                path([(k * 8.42, 1.20), (k * 8.42, 3.06), (k * 5.72, 3.06), (k * 5.72, 0.80)], right, rear, d=0.35)
        # The cupboards at the rear on the left side: [3]
        if not right and not joints_only:
            y0, y1 = TRAILER_CUPBOARD if trailer else CUPBOARD
            for w in (1.3, 2.6):
                box(y0, y1, 1.945, 3.095, right, True, w=w)
                box(y0, y1, 1.31, 1.90, right, True, w=w)
        if trailer:
            for points, width in HOOD_JOINTS:
                path(nose.soft(points, (1,), False), right, False, w=width)
            if joints_only:
                continue
            # A lid [2]
            path([(-12.56, 1.10), (-12.56, 1.375), (-12.84, 1.315), (-12.84, 1.10), (-12.56, 1.10)], right, False)
    if joints_only:
        return -h
    for y in (-8.6, -4.3, 0.0, 4.3, 8.6):
        for s in (-1, 1):
            u = 4 + (y + 13.3) * ROOF_SCALE
            line((u, ROOF_ROW), (u, ROOF_ROW + s * (MID - EDGE) * ROOF_SCALE), d=0.4)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.55
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.55
    # Rows from the top here; green points up in glTF.
    v = np.stack([-gx, gy, np.ones_like(h)], 2)
    v /= np.linalg.norm(v, axis=2, keepdims=True)
    return (v * 0.5 + 0.5)[::-1]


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


def holes(n=256):
    """Sheet with small holes, for the air."""
    y, x = ((np.mgrid[0:n, 0:n] + 0.5) / n * 12) % 1 - 0.5
    r = np.hypot(x, y) * 0.008
    open_ = np.clip((0.0022 - r) / 0.0003, 0, 1)
    return 1 - 0.96 * open_, 0.5 + 0.4 * open_, None, _normals(*_slopes(-0.0002 * open_, 0.096 / n))


FINE = {"moulded": moulded, "speckled": speckled, "squares": squares, "holes": holes}


def slats():
    """Upright bars in front of a dark space, for the air inlets. One tile is 0.1 m wide."""
    x = (np.arange(256) + 0.5) / 256
    k = (x * 4) % 1
    b = np.clip(np.minimum(k - 0.16, 0.60 - k) / 0.07, 0, 1)
    colour = 0.004 + b * (0.055 + 0.035 * np.clip((0.5 - k) * 2, 0, 1))
    return np.repeat(np.repeat(colour[None, :, None], 32, 0), 3, 2)


def buffers():
    """The faces of the two buffers beside each other, after photos: rubbed steel with scratches and specks. The game adds the grease."""
    h, w = 384, 608
    out = []
    for seed in range(2):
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
