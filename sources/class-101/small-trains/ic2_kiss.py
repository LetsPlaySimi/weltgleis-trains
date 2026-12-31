"""The double-deck multiple unit Stadler KISS of the Intercity 2 (class 4110): the outermost small train of today. Its leading car only.

Sources: width 2.80 m, wheels 0.92 m (German Wikipedia, "Stadler KISS"), height 4.595 m (English Wikipedia). Everything else is measured in two photos of
Wikimedia Commons, "J40 713 Bf Leipzig Berl Bf, 4110 615" and "L00 878 Bf Doberlug-Kirchhain, 4110 117": their cameras were calculated from ten pairs of places
left and right on the front, with the crash elements about 1.78 m apart at 1.03 m above the rails, a wheelbase of 2.5 m and a car of 25.2 m. These four are estimates
from usual values, and so are all parts under the floor (bogies, coupling, plough), the equipment on the roof, the holders of the mirrors and the colours.

`s` is the distance behind the crash elements, which stand at y = FRONT; that is not half the length of the car, because only its first part is seen.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame

FRONT, LENGTH = -10.0, 25.2
TOP, GUTTER, FLOOR = 4.595, 4.15, 0.47  # the ridge, the upper edge of the white wall, the lower edge of the front


# ---- The surface of the body

def curve(*points):
    """A smooth line through (x, y) that does not swing over (cubic, with the slopes of Fritsch and Carlson)."""
    x, y = np.array(points, float).T
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    rising = d[1:] * d[:-1] > 0
    m = np.concatenate([[d[0]], np.where(rising, 2 * d[1:] * d[:-1] / np.where(rising, d[1:] + d[:-1], 1), 0), [d[-1]]])

    def at(q):
        q = np.clip(q, x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(h) - 1)
        t = (q - x[i]) / h[i]
        return (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return at


# For each height z: half the width, where the nose is in the middle, where the straight wall begins, and how square the nose is between them
half = curve((0.25, 1.17), (0.45, 1.31), (0.62, 1.38), (0.8, 1.40), (2.95, 1.40), (3.3, 1.385), (3.6, 1.33), (3.9, 1.245), (4.08, 1.15), (4.17, 1.075), (4.27, 0.90), (4.38, 0.71),
             (4.48, 0.49), (4.56, 0.24), (TOP, 0.0))
nose = curve((0.25, 0.25), (0.6, 0.15), (1.0, 0.115), (1.6, 0.115), (2.03, 0.155), (2.3, 0.225), (2.8, 0.375), (3.4, 0.64), (3.77, 0.865), (4.0, 1.06), (4.2, 1.32), (4.35, 1.65),
             (4.47, 2.05), (4.55, 2.6), (TOP, 3.2))
back = curve((0.25, 1.05), (1.39, 0.97), (3.53, 1.60), (4.16, 2.10), (4.35, 2.55), (4.5, 3.0), (TOP, 3.2))
square = curve((0.25, 2.5), (1.8, 2.5), (2.4, 2.8), (3.4, 3.4), (TOP, 3.0))
# Half the width of the opening for the coupling, and above it of the dark mask
inner = curve((0.25, 0.672), (1.40, 0.672), (1.53, 0.60), (2.028, 0.72), (2.045, 0.765), (2.11, 0.80), (2.294, 0.838), (2.54, 0.90), (2.87, 0.975), (3.3, 1.045),
              (3.54, 1.07), (3.74, 1.092), (3.95, 1.106), (4.15, 1.11))
OPENING, MASK = 1.53, 2.028


def level(z, turn):
    """The outline of the body at the height z. `turn` from 0 in the middle of the nose to pi/2 where the straight wall begins."""
    n, c = square(z), nose(z)
    return half(z) * np.sin(turn) ** (2 / n), c + (back(z) - c) * (1 - np.maximum(np.cos(turn), 0) ** (2 / n))


def way(x, s, z):
    """How far (x, s) is from the middle of the nose: |x| and s added, which grows all the way round to the end of the wall."""
    return np.sign(x) * (abs(x) + s - nose(z))


def on_nose(x, z):
    """The place with this x on the nose, seen from the front."""
    q = 1 - min(abs(x) / half(z), 1) ** square(z)
    return x, nose(z) + (back(z) - nose(z)) * (1 - q ** (1 / square(z))), z


def on_wall(s, z, k):
    """The place at this distance on the side k (1 or -1), seen from the side."""
    q = max(1 - (s - nose(z)) / (back(z) - nose(z)), 0)
    return k * half(z) * (1 - q ** square(z)) ** (1 / square(z)), s, z


TURNS = np.linspace(0, math.pi / 2, 400) ** 1.5 / (math.pi / 2) ** 0.5


def spot(w, z, lift=0.0):
    """The place at the way w and the height z, in the world, `lift` above the surface."""
    def surface(w, z):
        x, s = level(z, TURNS)
        u = x + s - nose(z)
        a = abs(w)
        return np.array([math.copysign(np.interp(a, u, x), w), FRONT + (np.interp(a, u, s) if a < u[-1] else s[-1] + a - u[-1]), z])

    p = surface(w, z)
    if lift:
        n = np.cross(surface(w + 0.004, z) - surface(w - 0.004, z), surface(w, z + 0.004) - surface(w, z - 0.004))
        p = p + n / np.linalg.norm(n) * lift
    return p


# ---- Parts

def add(name, verts, faces, mats, index=None, smooth=True, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        me.materials.append(m)
    if index is not None:
        me.polygons.foreach_set("material_index", index)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, 3, "ANGLE", math.radians(35)
    return o


def box(name, x, s, z, mat, bevel=0.01):
    """From and to for each direction."""
    v = [(a, FRONT + b, c) for c in z for b in s for a in x]
    return add(name, v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], mat, smooth=False, bevel=bevel)


def rod(a, b, r, mat, sides=24, r2=None, bevel=0.0):
    """A cylinder or cone between two places (x, s, z)."""
    a, b = (np.array((p[0], FRONT + p[1], p[2]), float) for p in (a, b))
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    q = np.cross(d, u)
    ring = [(math.cos(t) * u + math.sin(t) * q) for t in np.arange(sides) * 2 * math.pi / sides]
    v = [a + r * k for k in ring] + [b + (r if r2 is None else r2) * k for k in ring]
    f = [(i, (i + 1) % sides, (i + 1) % sides + sides, i + sides) for i in range(sides)]
    o = add("rod", v, f + [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))], mat, smooth=False, bevel=bevel)
    for i in range(sides):
        o.data.polygons[i].use_smooth = True
    return o


def tube(points, r, mat, closed=False, world=False, name="tube"):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 3, True
    p = c.splines.new("POLY")
    p.points.add(len(points) - 1)
    for q, a in zip(p.points, points):
        q.co = (a[0], a[1] + (0 if world else FRONT), a[2], 1)
    p.use_cyclic_u, p.use_smooth = closed, True
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    return o


def hose(points, r, mat):
    """A tube that runs softly through the places."""
    return tube(flow(points, 30), r, mat)


def plate(name, outline, x0, x1, mat, bevel=0.01):
    """An outline in (s, z), as thick as from x0 to x1."""
    n = len(outline)
    v = [(x, FRONT + s, z) for x in (x0, x1) for s, z in outline]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return add(name, v, f, mat, smooth=False, bevel=bevel)


def soft(points, r, steps=6):
    """Rounds the corners of an outline. r: one radius, or one for each corner."""
    out, n = [], len(points)
    r = [r] * n if np.isscalar(r) else r
    for i in range(n):
        p, a, b = (np.array(points[j % n], float) for j in (i, i - 1, i + 1))
        if not r[i]:
            out.append(tuple(p))
            continue
        a, b = p + (a - p) * min(r[i] / np.linalg.norm(a - p), 0.5), p + (b - p) * min(r[i] / np.linalg.norm(b - p), 0.5)
        out += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b) for t in np.linspace(0, 1, steps)]
    return out


def fine(points, step=0.05, closed=True):
    """More places on the lines, so that they follow the surface."""
    p = [np.array(k, float) for k in points]
    out = []
    for a, b in zip(p, p[1:] + p[:1] if closed else p[1:]):
        n = max(int(np.linalg.norm(b - a) / step), 1)
        out += [tuple(a + (b - a) * i / n) for i in range(n)]
    return out if closed else out + [tuple(p[-1])]


def flow(points, n=40):
    """A soft line through the places instead of straight pieces."""
    p = np.array(points, float)
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    lines = [curve(*zip(t, q)) for q in p.T]
    return [tuple(float(f(k)) for f in lines) for k in np.linspace(0, t[-1], n)]


def front(points, r=0.0, closed=True):
    """An outline seen from the front, (x, z), as (way, z)."""
    return [(way(*on_nose(x, z)), z) for x, z in fine(soft(points, r) if closed else points, closed=closed)]


def side(points, k, r=0.0, closed=True):
    """An outline seen from the side, (s, z), as (way, z)."""
    return [(way(*on_wall(s, z, k)), z) for s, z in fine(soft(points, r) if closed else points, closed=closed)]


def patch(name, outline, mat, lift=0.004, step=0.05):
    """A field that lies on the surface. outline: (way, z)."""
    p = np.array(outline)
    lo, hi = p.min(0), p.max(0)
    grid = [(a, b) for a in np.arange(lo[0] + step / 2, hi[0], step) for b in np.arange(lo[1] + step / 2, hi[1], step)]
    v, _, f, *_ = delaunay_2d_cdt([Vector(map(float, q)) for q in outline + grid], [], [list(range(len(outline)))], 1, 1e-5)
    return add("flat " + name, [spot(*q, lift) for q in v], [tuple(q) for q in f], mat)


def ribbon(line, wide, mat, lift=0.006, closed=False):
    """A joint: a thin line on the surface. line: (way, z)."""
    p = np.array(line)
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None] * wide / 2
    v = [spot(*q, lift) for q in np.concatenate([p + n, p - n])]
    c = len(p)
    return add("flat joint", v, [(i, (i + 1) % c, (i + 1) % c + c, i + c) for i in range(c if closed else c - 1)], mat)


def rim(outline, r, mat, lift=0.004):
    """A round frame along an outline (way, z)."""
    return tube([spot(*q, lift) for q in outline], r, mat, closed=True, world=True, name="flat rim")


# ---- The train

def colours():
    m = frame.material
    return {
        "white": m("white", "#e3e6e8", 0.4), "red": m("red", "#c4040a", 0.8), "mask": m("mask", "#2b3138", 0.5), "roof": m("roof", "#66727b", 0.5),
        "fairing": m("fairing", "#7d8992", 0.5), "apron": m("apron", "#4d545a", 0.5),
        "plough": m("plough", "#3c4349", 0.6), "black": m("black", "#14171a", 0.6), "inside": m("inside", "#0c0e10", 1.0), "pad": m("pad", "#59626a", 0.7),
        "steel": m("steel", "#6d767c", 0.5),
        "bogie": m("bogie", "#2b2f33", 0.7), "wheel": m("wheel", "#3a3e42", 0.6), "joint": m("joint", "#a3a9ad", 0.6), "dark_joint": m("dark joint", "#4a5055", 0.6),
        "panel": m("panel", "#8a949c", 0.5), "housing": m("housing", "#d3d7da", 0.35), "ring": m("ring", "#8d9499", 0.4), "lamp": m("lamp", "#ffffff", 0.2, glow=0.5),
        "tail": m("tail lamp", "#e3c3c0", 0.7), "chrome": m("chrome", "#c4c9cc", 0.35),
        "screen": frame.glass("screen", "#b3bfc9", "#dfe5e9", 2.3, 3.3), "pane": frame.glass("pane", "#aebbc5", "#eef2f4", 2.1, 3.1),
        "deck": frame.glass("deck", "#434c54", "#8b96a0", 1.1, 4.1),
    }


def levels():
    """Heights for the rows of faces, with all heights where something begins."""
    z = np.concatenate([np.linspace(FLOOR, 1.0, 14), np.linspace(1.0, 4.0, 90), np.linspace(4.0, 4.2, 20), TOP - (TOP - 4.2) * np.linspace(1, 0, 40) ** 2,
                        [0.8, 1.39, 1.40, OPENING, MASK, 2.034, 2.045, 2.06, 2.08, GUTTER]])
    return np.unique(z.round(5))


def body(c):
    zs, k = levels(), 44
    # The nose: for each height k steps to the edge of the opening or the mask, and k to the straight wall
    v, f, index = [], [], []
    for z in zs:
        edge = math.asin(min(inner(z) / max(half(z), 1e-6), 1) ** (square(z) / 2))
        t = np.concatenate([np.linspace(0, edge, k + 1), np.linspace(edge, math.pi / 2, k + 1)[1:]])
        x, s = level(z, t)
        v += [(a, FRONT + b, z) for a, b in zip(np.concatenate([-x[:0:-1], x]), np.concatenate([s[:0:-1], s]))]
    wide = 4 * k + 1
    for r, z in enumerate(zs[:-1]):
        for i in range(wide - 1):
            within = k <= i < 3 * k
            if within and z < OPENING:
                continue
            a = r * wide + i
            f.append((a, a + 1, a + 1 + wide, a + wide))
            index.append(1 if z >= GUTTER or (within and z >= MASK) else 2 if z < 0.8 else 0)
    add("nose", v, f, [c["white"], c["mask"], c["apron"]], index)

    # Wall and roof behind it, above the bogies
    up = zs[zs >= 1.0]
    for m in (1, -1):
        v = [(m * half(z), FRONT + s, z) for z in up for s in (back(z), LENGTH)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::m] for i in range(len(up) - 1)]
        add("wall", v, f, [c["white"], c["roof"]], [int(z >= GUTTER) for z in up[:-1]])
        # Below: the lower edge runs over the bogies
        s = np.unique(np.concatenate([np.linspace(0.97, 7.0, 121), np.linspace(7.0, LENGTH, 100)]))
        rows = 14
        v, f, index = [], [], []
        for q in s:
            low = lower_edge(q)
            cut = min(max(low, 0.8), 0.99)  # white above, grey below
            for z in np.concatenate([np.linspace(low, cut, rows // 2), np.linspace(cut, 1.003, rows // 2 + 1)[1:]]):
                v.append((m * half(z), FRONT + max(q, back(z)), z))
        n = len(v) // len(s)
        for i in range(len(s) - 1):
            for j in range(n - 1):
                f.append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1)[::m])
                index.append(int(j < rows // 2 - 1))
        add("lower wall", v, f, [c["white"], c["apron"]], index)
        # The edge of the sheet over the bogie, seen from below
        edge = [(q, lower_edge(q)) for q in s]
        v = [(m * (half(z) - d), FRONT + q, z) for q, z in edge for d in (0, 0.22)]
        add("lining", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(s) - 1)], c["inside"])
    box("core", (-1.18, 1.18), (1.1, LENGTH), (0.62, 1.05), c["inside"], 0)
    box("core", (-0.95, 0.95), (7.0, LENGTH - 7.0), (0.32, 0.7), c["inside"], 0)
    add("end", [(x, FRONT + LENGTH, z) for z in up for x in (-half(z), half(z))], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(up) - 1)], c["inside"])


ARCH = curve((1.0, FLOOR), (1.32, 0.50), (1.68, 0.636), (2.10, 0.82), (2.52, 0.94), (3.05, 0.995), (4.88, 0.985), (5.33, 0.86), (5.76, 0.66), (6.06, 0.42),
             (6.35, 0.29), (6.6, 0.28))


def lower_edge(s):
    return float(ARCH(s) if s < LENGTH / 2 else ARCH(LENGTH - s + 0.6))


def mask(c):
    """What belongs to the front above the lamps: windscreen, line of the mask, upper lamp, wiper."""
    screen = [(-0.62, 2.222), (0.62, 2.222), (0.69, 3.335), (-0.69, 3.335)]
    patch("frame of the windscreen", front(screen, 0.04), c["black"], 0.008)
    rim(front(screen, 0.04), 0.012, c["black"], 0.006)
    pane = front([(-0.552, 2.305), (0.552, 2.305), (0.62, 3.272), (-0.62, 3.272)], 0.03)
    patch("windscreen", pane, c["screen"], 0.012)
    ribbon(front([(-1.045, 3.402), (1.045, 3.402)], closed=False), 0.014, c["black"])
    lamp = [(-0.262, 3.768), (0.262, 3.768), (0.155, 4.028), (-0.155, 4.028)]
    patch("upper lamp", front(lamp, 0.03), c["panel"], 0.006, 0.02)
    rim(front(lamp, 0.03), 0.009, c["black"])
    patch("upper lamp, lens", front([(0.098 * math.cos(t), 3.888 + 0.098 * math.sin(t)) for t in np.arange(24) * math.pi / 12]), c["lamp"], 0.012, 0.02)
    grille = [(-0.13, 4.09), (0.13, 4.09), (0.13, 4.30), (-0.13, 4.30)]
    patch("grille", front(grille), c["black"], 0.006)
    # The wiper: two arms from the white flap to the joint of the blade
    base, joint = (0.02, 1.885), (0.465, 2.77)
    for d in (0.0, 0.055):
        tube([spot(way(*on_nose(x, z)), z, h) for x, z, h in ((base[0] + d, base[1], 0.03), (0.25 + d, 2.33, 0.06),
            (joint[0] - 0.02 + d * 0.5, joint[1], 0.05))], 0.013, c["black"], world=True)
    tube([spot(way(*on_nose(x, z)), z, 0.035) for x, z in ((0.45, 3.12), joint, (0.46, 2.33))], 0.014, c["black"], world=True)
    rod((base[0] - 0.04, 0.08, base[1]), (base[0] + 0.095, 0.08, base[1]), 0.045, c["black"], bevel=0.01)
    ribbon(front([(-0.36, 1.77), (0.36, 1.77), (0.36, 2.03), (-0.36, 2.03)], 0.04), 0.008, c["joint"], closed=True)


def lamps(c, k):
    unit = [(1.222, 1.798), (1.19, 1.816), (0.645, 1.819), (0.535, 1.522), (0.62, 1.522), (0.76, 1.546), (0.99, 1.613), (1.14, 1.695)]
    unit = front([(k * x, z) for x, z in unit[:4] + flow(unit[4:], 20)], [0.02, 0.02, 0.03, 0.03] + [0] * 20)
    patch("lamp unit", unit, c["housing"], 0.006, 0.03)
    rim(unit, 0.007, c["dark_joint"])
    for r, mat, h in ((0.088, "ring", 0.010), (0.068, "lamp", 0.014)):
        patch("lamp", front([(k * 0.717 + r * math.cos(t), 1.683 + r * math.sin(t)) for t in np.arange(28) * math.pi / 14]), c[mat], h, 0.02)
    signal = front([(k * x, z) for x, z in ((0.862, 1.786), (1.09, 1.784), (1.05, 1.745), (0.95, 1.69), (0.866, 1.672))], 0.02)
    patch("signal", signal, c["tail"], 0.013, 0.02)
    rim(signal, 0.006, c["ring"])


def cab_window(c, k):
    """The big drop in its dark frame, from the nose to the wall: two panes behind the joint, one before it."""
    rise = [(0.995, 0.329, 2.07), (1.122, 0.46, 2.344), (1.23, 0.605, 2.594), (1.306, 0.758, 2.807), (1.366, 0.95, 2.971), (1.393, 1.154, 3.057), (1.398, 1.48, 3.092),
            (1.398, 1.80, 3.095)]
    rise = flow([(k * way(*q), q[2]) for q in rise])
    ends = [(k * way(x, s, z), z) for x, s, z in ((1.398, 2.107, 3.085), (1.40, 2.107, 2.035), (1.012, 0.331, 2.031))]
    outline = soft(rise + ends, [0] * len(rise) + [0.08, 0.08, 0.02])
    patch("cab window", fine(outline), c["mask"], 0.005, 0.03)
    rim(fine(outline), 0.010, c["black"])
    for pane, r in (([(2.045, 2.15), (2.045, 3.015), (1.67, 3.03), (1.645, 2.15)], 0.05), ([(1.56, 2.15), (1.575, 3.03), (1.40, 3.02), (1.30, 2.24), (1.345, 2.15)], 0.05)):
        p = side(pane, k, r)
        patch("pane", p, c["pane"], 0.010, 0.03)
        rim(p, 0.007, c["black"], 0.008)
    rise = flow([(k * way(x, s, z), z) for x, s, z in ((1.095, 0.42, 2.25), (1.145, 0.50, 2.38), (1.225, 0.625, 2.57), (1.30, 0.79, 2.77), (1.355, 0.96, 2.91),
                                                       (1.385, 1.17, 2.985))])
    p = fine(soft(rise + [(k * way(1.40, 0.90, 2.25), 2.25)], [0.03] + [0] * (len(rise) - 2) + [0.03, 0.03]))
    patch("pane", p, c["pane"], 0.010, 0.03)
    # The holder of the mirror, and the mirror folded against the wall
    box("holder", sorted((k * 1.36, k * 1.50)), (0.72, 0.92), (2.16, 2.34), c["black"], 0.02)


def livery(c, k):
    """The red stripe: from the last car to the front at half height, then down to the crash elements."""
    upper = [(LENGTH, 2.343), (5.18, 2.343), (4.73, 2.325), (4.17, 2.245), (3.52, 2.085), (2.99, 1.922), (2.38, 1.728), (1.60, 1.475), (1.03, 1.325)]
    lower = [(1.03, 1.15), (1.60, 1.255), (2.38, 1.471), (2.99, 1.655), (3.52, 1.82), (4.05, 1.96), (4.61, 2.05), (5.17, 2.068), (LENGTH, 2.068)]
    top, low = curve(*upper[::-1]), curve(*lower)
    s = np.concatenate([np.linspace(1.03, 5.2, 90), np.linspace(5.4, LENGTH, 40)])
    line = [(way(*on_wall(q, top(q), k)), float(top(q))) for q in s[::-1]] + front([(k * 1.33, 1.285), (k * 1.2, 1.275), (k * 0.674, 1.265), (k * 0.674, 1.13),
        (k * 1.2, 1.125), (k * 1.33, 1.13)], closed=False)
    line += [(way(*on_wall(q, low(q), k)), float(low(q))) for q in s]
    patch("stripe", fine(line), c["red"], 0.004, 0.06)


def window(c, k, outline, r, glass="deck", frame_width=0.014):
    p = side(outline, k, r)
    patch("window", p, c[glass], 0.012, 0.06)
    rim(p, frame_width, c["black"], 0.008)


def wall(c, k):
    """What is on the straight wall."""
    def oblong(s0, s1, z0, z1):
        return [(s0, z0), (s1, z0), (s1, z1), (s0, z1)]

    # The joint between the front and the wall, and the one above the lower part of the front
    ribbon([(way(k * half(z), back(z), z), z) for z in np.linspace(FLOOR + 0.02, 4.13, 90)], 0.014, c["dark_joint"], 0.003)
    start = math.asin((0.672 / half(1.39)) ** (square(1.39) / 2))
    ribbon([(way(k * x, s, 1.39), 1.39) for x, s in zip(*level(1.39, np.linspace(start, math.pi / 2, 40)))], 0.020, c["dark_joint"], 0.005)
    ribbon(side([(2.2, 2.955), (LENGTH, 2.955)], k, closed=False), 0.012, c["joint"])
    ribbon(side([(back(3.532), 3.532), (5.40, 3.532), (5.33, 4.107)], k, closed=False), 0.016, c["dark_joint"])
    # The technical compartment behind the cab: a panel and a grille
    patch("panel", side([(2.574, 3.62), (4.07, 3.614), (3.87, 4.10), (2.61, 4.10)], k, 0.02), c["panel"], 0.006)
    patch("grille", side([(4.242, 3.71), (4.637, 3.71), (4.717, 4.07), (4.335, 4.07)], k, 0.02), c["roof"], 0.006)
    for z in np.linspace(3.75, 4.03, 6):
        ribbon(side([(4.29, z), (4.66, z)], k, closed=False), 0.022, c["mask"], 0.009)
    patch("panel", side([(4.80, 3.64), (5.27, 3.62), (5.25, 4.065), (4.80, 4.05)], k, 0.02), c["panel"], 0.006)
    # Upper deck: the windows in a dark band
    patch("band", side([(7.87, 3.24), (18.40, 3.24), (18.52, 4.01), (7.95, 4.01)], k, 0.08), c["mask"], 0.005, 0.08)
    for a, b, d, e in ((7.90, 8.40, 7.97, 8.52), (9.47, 10.85, 9.50, 10.90), (11.36, 12.82, 11.46, 12.88), (13.35, 14.78, 13.42, 14.87), (15.36, 16.80, 15.38, 16.80),
                       (17.87, 18.36, 17.88, 18.50)):
        window(c, k, [(a, 3.28), (b, 3.28), (e, 3.98), (d, 3.98)], 0.10)
    # Entrance level and lower deck
    window(c, k, oblong(5.16, 5.72, 2.10, 2.88), 0.12, "pane", 0.018)
    window(c, k, oblong(20.5, 21.4, 2.10, 2.88), 0.12)
    patch("band", side(oblong(9.35, 16.80, 1.12, 2.0), k, 0.08), c["mask"], 0.005, 0.08)
    for a in np.linspace(9.45, 14.97, 4):
        window(c, k, oblong(a, a + 1.65, 1.16, 1.95), 0.10)
    for a in (7.26, 17.26):
        ribbon(side(oblong(a, a + 1.64, 0.50, 2.71), k, 0.04), 0.022, c["dark_joint"], closed=True)
        window(c, k, oblong(a + 0.60, a + 1.08, 1.54, 2.36), 0.10)
        ribbon(side([(a - 0.8, 2.90), (a + 2.47, 2.90)], k, closed=False), 0.03, c["joint"], 0.012)
    louvre = side(oblong(6.54, 6.89, 1.50, 1.80), k)
    patch("louvre", louvre, c["housing"], 0.005)
    ribbon(louvre, 0.012, c["joint"], 0.007, closed=True)
    # The gutter
    tube([(k * (half(GUTTER) + 0.004), s, GUTTER) for s in (2.2, LENGTH)], 0.016, c["dark_joint"])
    # The fairings beside the equipment on the roof, sloping towards the front
    for a, b, h, slope in ((2.5, 6.9, 4.42, 0.7), (6.95, LENGTH - 0.5, 4.40, 0.03)):
        plate("fairing", [(a, 4.2), (b, 4.2), (b, h), (a + slope, h)], k * 0.50, k * 0.93, c["fairing"], 0.05)


def pads(c, k):
    """The crash elements left and right of the coupling, with their ribs."""
    z0, z1 = 0.79, 1.245
    v = [(k * x, FRONT + s, z) for s, out in ((0.05, 1.075), (0.42, 1.21)) for z in (z0, z1) for x in (0.715, out)]
    add("pad", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c["pad"], smooth=False, bevel=0.03)
    h = (z1 - z0 - 0.05) / 5
    for i in range(5):
        z = z0 + 0.025 + i * h
        rib = [(0.06, z + 0.008), (-0.005, z + 0.022), (-0.005, z + h * 0.62), (0.06, z + h - 0.006)]
        plate("rib", rib, k * 0.725, k * 1.068, c["pad"], 0.006)


def coupling(c):
    """The automatic coupling with its opening, hoses and the plough."""
    v = [(x, FRONT + s, z) for s in (0.16, 1.05) for x, z in ((-0.672, 0.52), (0.672, 0.52), (0.672, 1.40), (0.60, 1.53), (-0.60, 1.53), (-0.672, 1.40))]
    add("cavity", v, [(6, 7, 8, 9, 10, 11), (1, 2, 8, 7), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (5, 0, 6, 11)], c["inside"], smooth=False)
    box("core", (-0.9, 0.9), (0.62, 1.15), (0.24, 0.56), c["inside"], 0)
    box("head", (-0.27, 0.27), (-0.16, 0.10), (0.845, 1.20), c["steel"], 0.02)
    rod((-0.12, -0.16, 1.03), (-0.12, -0.27, 1.03), 0.115, c["steel"], r2=0.07, bevel=0.008)
    rod((0.13, -0.10, 1.02), (0.13, -0.166, 1.02), 0.105, c["ring"])
    rod((0.13, -0.10, 1.02), (0.13, -0.168, 1.02), 0.088, c["inside"])
    box("contacts", (-0.17, 0.17), (-0.13, 0.12), (1.23, 1.385), c["ring"], 0.015)
    box("contacts", (-0.20, 0.20), (-0.10, 0.10), (1.20, 1.235), c["black"], 0.005)
    rod((0, 0.10, 1.02), (0, 0.95, 1.02), 0.10, c["bogie"])
    for s in np.linspace(0.18, 0.55, 7):
        rod((0, s, 1.02), (0, s + 0.03, 1.02), 0.125, c["black"])
    for k in (1, -1):
        hose([(k * 0.17, 0.0, 1.32), (k * 0.27, 0.02, 1.30), (k * 0.32, 0.03, 1.15), (k * 0.32, 0.06, 0.92), (k * 0.24, 0.15, 0.76), (k * 0.30, 0.5, 0.72)], 0.028, c["black"])
        hose([(k * 0.60, 0.30, 1.12), (k * 0.52, 0.22, 0.92), (k * 0.36, 0.20, 0.72), (k * 0.12, 0.28, 0.66)], 0.022, c["bogie"])
    rod((0.02, -0.15, 0.89), (0.42, -0.20, 0.66), 0.020, c["chrome"], 12)
    # The plough: a bent plate, farther back at its ends
    t = np.linspace(-1, 1, 49)
    rows = []
    for x, s, z in ((1.30, 0.06, 0.52), (1.27, 0.02, 0.42), (1.10, 0.05, 0.215), (1.08, 0.12, 0.205)):
        rows.append([(x * q, FRONT + s + 0.95 * abs(q) ** 2.6, z) for q in t])
    n = len(t)
    add("plough", sum(rows, []), [(r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1, r * n + i + 1) for r in range(3) for i in range(n - 1)], c["plough"])


def bogie(c, middle):
    axles = (middle - 1.25, middle + 1.25)
    for a in axles:
        rod((-0.75, a, 0.46), (0.75, a, 0.46), 0.08, c["bogie"])
        for k in (1, -1):
            rod((k * 0.685, a, 0.46), (k * 0.82, a, 0.46), 0.46, c["wheel"], 64, bevel=0.012)
            rod((k * 0.66, a, 0.46), (k * 0.69, a, 0.46), 0.488, c["wheel"], 64)
            rod((k * 0.815, a, 0.46), (k * 0.835, a, 0.46), 0.30, c["bogie"], 48, r2=0.24)
            rod((k * 0.83, a, 0.46), (k * 1.10, a, 0.46), 0.145, c["bogie"], 32, bevel=0.02)
            rod((k * 1.10, a, 0.46), (k * 1.125, a, 0.46), 0.085, c["steel"], 24, bevel=0.006)
            # Two springs on each axle box
            for d in (-0.21, 0.21):
                for z in np.linspace(0.58, 0.80, 5):
                    rod((k * 0.98, a + d, z), (k * 0.98, a + d, z + 0.03), 0.085, c["wheel"], 24)
    for k in (1, -1):
        m = middle
        beam = [(m - 1.62, 0.84), (m - 1.62, 0.74), (m - 0.92, 0.72), (m - 0.62, 0.46), (m - 0.25, 0.36), (m + 0.25, 0.36), (m + 0.62, 0.46), (m + 0.92, 0.72),
                (m + 1.62, 0.74), (m + 1.62, 0.84), (m + 0.75, 0.90), (m + 0.45, 0.72), (m - 0.45, 0.72), (m - 0.75, 0.90)]
        plate("bogie frame", beam, k * 0.90, k * 1.10, c["bogie"], 0.02)
        rod((k * 0.98, m, 0.70), (k * 0.98, m, 1.0), 0.27, c["black"], 40, bevel=0.04)
        # Dampers
        rod((k * 1.17, m + 0.35, 0.80), (k * 1.17, m + 1.05, 0.72), 0.045, c["steel"], bevel=0.005)
        rod((k * 1.17, m + 0.30, 0.80), (k * 1.17, m + 0.60, 0.767), 0.058, c["wheel"], bevel=0.005)
        rod((k * 1.18, m - 0.55, 0.38), (k * 1.18, m - 0.55, 0.92), 0.045, c["wheel"], bevel=0.005)
        rod((k * 1.18, m - 0.55, 0.52), (k * 1.18, m - 0.55, 0.92), 0.032, c["steel"])
        # Rail guard and sand pipe before the first wheel
        box("guard", sorted((k * 0.68, k * 0.95)), (m - 1.95, m - 1.78), (0.13, 0.62), c["bogie"], 0.02)


def build():
    c = colours()
    body(c)
    mask(c)
    coupling(c)
    for k in (1, -1):
        lamps(c, k)
        cab_window(c, k)
        livery(c, k)
        wall(c, k)
        pads(c, k)
    bogie(c, 4.19)
    bogie(c, LENGTH - 3.4)
    frame.sign(0.135, c["red"], spot(0, 1.63, 0.008), (1, 0, 0), (0, 0, 1))


# Places on the train and where they are on the wall
POINTS = [
    ((-0.798, FRONT + 0.25, 2.028), (4.352, 2.563)), ((0.798, FRONT + 0.25, 2.028), (4.638, 2.565)),  # the mask, below
    ((-0.552, None, 2.305), (4.377, 2.618)), ((0.552, None, 2.305), (4.583, 2.618)),  # the windscreen, below
    ((-0.62, None, 3.27), (4.318, 2.853)), ((0.62, None, 3.27), (4.530, 2.852)),  # and above
    ((-0.893, FRONT, 1.02), (4.345, 2.290)), ((0.893, FRONT, 1.02), (4.700, 2.297)),  # the crash elements
    ((-1.005, FRONT + 0.331, 2.033), (4.280, 2.562)), ((None, FRONT + 2.10, 2.05), (3.972, 2.563)), ((None, FRONT + 2.10, 3.07), (3.978, 2.790)),  # the window of the cab
    ((None, FRONT + 0.97, 1.39), (4.112, 2.385)), ((0, None, 1.63), (4.515, 2.465)),  # the joint beside the lamps, the sign
    # The outline of the roof, with the places on the model that make it when seen from there
    ((-0.38, FRONT + 2.66, 4.51), (4.110, 3.090)), ((-0.27, FRONT + 2.23, 4.49), (4.180, 3.095)), ((0.22, FRONT + 1.97, 4.45), (4.300, 3.077)),
    ((0.55, FRONT + 1.60, 4.30), (4.400, 3.047)), ((0.91, FRONT + 1.33, 4.10), (4.500, 3.015)),
    ((1.08, FRONT + 1.21, 3.92), (4.550, 2.978)), ((1.18, FRONT + 0.95, 3.53), (4.600, 2.895)), ((1.24, FRONT + 0.72, 2.99), (4.630, 2.780)),
    ((None, FRONT + 2.10, 4.15), (4.060, 3.022)), ((None, FRONT + 5.40, 3.53), (3.733, 2.823)), ((None, FRONT + 5.18, 2.20), (3.740, 2.605)),  # the wall
    ((-1.09, "far", 4.15), (3.600, 2.832)), ((-1.40, "far", 2.20), (3.600, 2.607)),  # the gutter and the stripe
]

if __name__ == "__main__":
    frame.main("ic2_kiss", build, POINTS)
