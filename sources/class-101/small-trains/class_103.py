"""The class 103 (series 103.1 of 1970) in its first livery: the outermost of the small trains of then.

Sources
- German Wikipedia, "DB-Baureihe 103": 19.50 m over the buffers (20.20 m only from 103 216 on; the picture of the template shows the short cab), 3.09 m wide, roof 3.862 m high,
  4.492 m with the pantographs, wheels 1.25 m, 2.25 m between the axles of a bogie, 14.10 m between the outermost ones.
- Measured in photos of Wikimedia Commons, about 2 cm exact: along the side in "E 03 in Frankfurt Hbf, April 2013", across the front in "103 113 Luetzel 03042010", the shape
  of the nose in "103-113-7 München Hbf", the first livery in "103 135 in Emmerich (1973)" and "103 152 im Bahnbetriebswerk Wiesbaden".
- Buffers 1.05 m high and 1.75 m apart as on all vehicles of standard gauge.
Estimates: the section of the body between these places, everything below the frame, the skirt under the buffers (taken off in 1981/82),
the arms of the pantographs, all colours. As on the template the pantographs have a single arm, which the locomotives got only from 1976 on. The number is invented.

`d` is the distance from the front buffers along the locomotive. The rear end is like the front.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frame

LENGTH = 19.5
JOINT = 2.55  # d of the joint behind the cab: from here on the walls are straight
ROUND = 2.75  # exponent of the curve of the nose seen from above
BELT, STRIPE, FRAME = 1.78, (1.845, 1.965), (0.895, 1.205)  # upper edge of the red, the line above it, the grey frame
SHOULDER, ROOF = 3.45, 3.862  # where the wall bends into the roof, and its highest place
ROOF_EDGE = 3.60  # the grey of the roof goes down to here, as in the photo of 103 004

# Half of the width, and how far the middle of the nose is behind the buffers, by the height
WALL = [(1.0, 1.545), (1.9, 1.54), (2.6, 1.50), (2.9, 1.465), (3.2, 1.415), (SHOULDER, 1.36)]
NOSE = [(0.9, 0.585), (1.21, 0.565), (1.55, 0.54), (1.87, 0.524), (2.2, 0.545), (2.5, 0.60), (2.75, 0.68), (2.92, 0.79), (3.2, 0.97), (3.45, 1.13), (3.55, 1.19), (3.65, 1.27),
        (3.75, 1.41), (3.81, 1.61), (3.845, 1.96), (ROOF, 2.45)]


# ---- The shape of the body

def curve(table, x):
    """A smooth line through the places of the table that never overshoots (Fritsch and Carlson)."""
    X, Y = np.array(table, float).T
    h, s = np.diff(X), np.diff(Y) / np.diff(X)
    m = np.array([s[0], *(0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(s, s[1:])), s[-1]])
    i = int(np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1))
    t = (np.clip(x, X[0], X[-1]) - X[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * Y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def half_width(z):
    if z <= SHOULDER:
        return curve(WALL, z)
    s = min((z - SHOULDER) / (ROOF - SHOULDER), 1)
    return (1.36 - 0.22 * (z - SHOULDER)) * (1 - s ** 3) ** (1 / 3)


def front(x, z):
    """The place on the nose that is seen from the front at x, z."""
    f = curve(NOSE, z)
    return np.array([x, f + (JOINT - f) * (1 - (1 - min(abs(x) / half_width(z), 1) ** ROUND) ** (1 / ROUND)) - LENGTH / 2, z])


def side(d, z, s=1):
    """The place on the wall at d, z; s = 1 for the left side of the locomotive (+X), -1 for the right one."""
    back = min(max((JOINT - d) / (JOINT - curve(NOSE, z)), 0), 1)
    return np.array([s * half_width(z) * (1 - back ** ROUND) ** (1 / ROUND), d - LENGTH / 2, z])


def on(surface, a, z, lift=0.0):
    """A place on a surface, `lift` above it."""
    p, e = surface(a, z), 1e-3
    n = np.cross(surface(a + e, z) - surface(a - e, z), surface(a, z + e) - surface(a, z - e))
    n /= np.linalg.norm(n)
    outwards = p - (0, np.clip(p[1], JOINT - LENGTH / 2, None), 2.0)
    return p + n * lift * (1 if n @ outwards > 0 else -1)


# ---- Tools

def mesh(name, points, faces, mats, which=None, smooth=True, bevel=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in points], [], faces)
    for m in mats if isinstance(mats, (list, tuple)) else [mats]:
        me.materials.append(m)
    if which:
        me.polygons.foreach_set("material_index", which)
    me.polygons.foreach_set("use_smooth", [smooth] * len(faces))
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.harden_normals = bevel, 2, True
    return o


def box(at, size, mat, bevel=0.012, name="box"):
    x, y, z = at
    a, b, c = (k / 2 for k in size)
    p = [(x + i * a, y + j * b, z + k * c) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    return mesh(name, p, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, bevel=bevel)


def sweep(rings, mat, name="round", which=None):
    """A skin over rings of equally many places; the ends are closed with a face each."""
    n, k = len(rings), len(rings[0])
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    kinds = [which[i] if which else 0 for i in range(n - 1) for _ in range(k)]
    faces += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]
    kinds += [kinds[0], kinds[-1]]
    o = mesh(name, [p for r in rings for p in r], faces, mat, kinds)
    o.data.set_sharp_from_angle(angle=math.radians(38))
    return o


def lathe(at, way, profile, mat, name="round", steps=40, which=None):
    """Turned parts: profile is [(along the axis, radius), ...] from `at` in the direction `way`."""
    way = np.array(way, float) / np.linalg.norm(way)
    a = np.cross(way, (0, 0, 1) if abs(way[2]) < 0.9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(way, a)
    t = np.linspace(0, 2 * math.pi, steps, endpoint=False)
    return sweep([[np.array(at) + way * h + r * (a * math.cos(k) + b * math.sin(k)) for k in t] for h, r in profile], mat, name, which=which)


def tube(points, r, mat, name="tube", bend=True):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, 3, True
    s = c.splines.new("BEZIER" if bend else "POLY")
    if bend:
        s.bezier_points.add(len(points) - 1)
        for b, p in zip(s.bezier_points, points):
            b.co, b.handle_left_type, b.handle_right_type = p, "AUTO", "AUTO"
    else:
        s.points.add(len(points) - 1)
        for b, p in zip(s.points, points):
            b.co = (*p, 1)
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    return o


def rounded(corners, r, steps=6):
    """The outline of a shape with convex corners, each rounded with the radius r, anticlockwise."""
    out, c = [], [np.array(k, float) for k in corners]
    for i, p in enumerate(c):
        a, b = c[i - 1] - p, c[(i + 1) % len(c)] - p
        a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
        half = math.acos(np.clip(a @ b, -1, 1)) / 2
        middle = p + (a + b) / np.linalg.norm(a + b) * r / math.sin(half)
        u, v = p + a * r / math.tan(half) - middle, p + b * r / math.tan(half) - middle
        w = math.pi - 2 * half
        out += [middle + (u * math.sin(w * (1 - t)) + v * math.sin(w * t)) / math.sin(w) for t in np.linspace(0, 1, steps)]
    # Places on the long edges too, so that the shape follows the surface
    full = []
    for p, q in zip(out, out[1:] + out[:1]):
        n = max(1, int(np.linalg.norm(q - p) / 0.06))
        full += [p + (q - p) * k / n for k in range(n)]
    return full


def smaller(outline, by):
    """The outline moved inwards."""
    P = np.array(outline)
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    return list(P + n * by * (1 if ((P.mean(0) - P) * n).sum() > 0 else -1))


def field(surface, outline, lift, mat, name="flat"):
    """A thin area that follows the surface."""
    P, rings = np.array(outline), 8
    c, k = P.mean(0), len(P)
    points = [on(surface, *(c + (p - c) * r / rings), lift) for r in range(rings, 0, -1) for p in P] + [on(surface, *c, lift)]
    faces = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(rings - 1) for j in range(k)]
    faces += [((rings - 1) * k + j, (rings - 1) * k + (j + 1) % k, rings * k) for j in range(k)]
    return mesh(name, points, faces, mat)


def rim(surface, outline, width, high, mat, name="rim"):
    """A raised frame along the inside of the outline."""
    steps = [(0, -0.01), (0.15 * width, high), (0.85 * width, high), (width, -0.01)]
    lines = [[on(surface, *p, up) for p in smaller(outline, by)] for by, up in steps]
    k = len(outline)
    return mesh(name, [p for r in lines for p in r], [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(3) for j in range(k)], mat)


def line(surface, places, r, mat, lift=0.0, name="tube", bend=False):
    """A rod or a joint along the surface."""
    P = [np.array(p, float) for p in places]
    full = [p + (q - p) * k / 12 for p, q in zip(P, P[1:]) for k in range(12)] + [P[-1]]
    return tube([on(surface, *p, lift) for p in full], r, mat, name, bend)


def rectangle(a0, z0, a1, z1, r=0.03):
    return rounded([(a0, z0), (a1, z0), (a1, z1), (a0, z1)], r)


# ---- The parts

PAINTS = {  # colour and roughness
    "cream": ("#ded1a8", 0.5), "red": ("#8a1822", 0.45), "stripe": ("#7a101a", 0.45), "line": ("#ebe7da", 0.4), "frame": ("#46525e", 0.45),
    "roof": ("#4d5560", 0.55), "hood": ("#565f6a", 0.5), "black": ("#121416", 0.6), "beam": ("#1b1f22", 0.55), "dark": ("#30363b", 0.5),
    "buffer": ("#414a50", 0.45), "steel": ("#6d757c", 0.4), "metal": ("#aeb4bb", 0.3), "joint": ("#a39a7c", 0.6), "handle": ("#b9ab84", 0.5),
    "sky": ("#c3c9d6", 0.3), "grille": ("#bcc5c9", 0.5), "slats": ("#99a4aa", 0.5), "seal": ("#7f868d", 0.5), "insulator": ("#5b4a45", 0.4),
    "arm": ("#5d6570", 0.45), "number": ("#f0dcb0", 0.4), "plate": ("#23292d", 0.4), "silver": ("#c3cace", 0.35),
    "lamp": ("#ffffff", 0.2, 0, 0.9), "bulb": ("#b9cdd2", 0.2, 0, 0.35),
}


def paints():
    paint = {k: frame.material(k, *v) for k, v in PAINTS.items()}
    paint["panes"] = frame.glass("panes", "#3c444d", "#59636e", 2.9, 3.5)
    paint["side panes"] = frame.glass("side panes", "#8a90a4", "#5c6478", 2.9, 3.5)
    for k in ("red", "cream", "stripe", "black", "beam"):  # less of a shine, or the sky takes the colour away
        paint[k].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    return paint


def reflection(mat, colour, wide):
    """The sky in the panes, where they are turned towards the viewer: the outer part of the nearer windscreen, on either side of the locomotive."""
    t = mat.node_tree
    g, v, x, a, k, c = (t.nodes.new("ShaderNode" + i) for i in ("NewGeometry", "VectorTransform", "SeparateXYZ", "Math", "MapRange", "Mix"))
    v.vector_type, v.convert_from, v.convert_to = "NORMAL", "WORLD", "CAMERA"
    a.operation, c.data_type = "ABSOLUTE", "RGBA"
    k.inputs["From Min"].default_value, k.inputs["From Max"].default_value = wide + 0.015, wide - 0.015
    old = t.nodes["Principled BSDF"].inputs["Base Color"]
    t.links.new(g.outputs["Normal"], v.inputs[0])
    t.links.new(v.outputs[0], x.inputs[0])
    t.links.new(x.outputs[0], a.inputs[0])
    t.links.new(a.outputs[0], k.inputs["Value"])
    t.links.new(k.outputs[0], c.inputs[0])
    t.links.new(old.links[0].from_socket, c.inputs[6])
    c.inputs[7].default_value = (*frame.linear(colour), 1)
    t.links.new(c.outputs[2], old)


def body(c):
    """The walls and the roof in one skin. Its rows are heights, its columns run from the middle of one side around the nose to the middle of the other one."""
    turn = np.linspace(0, math.pi / 2, 26)[1:]
    heights = [*np.linspace(FRAME[1], BELT, 8), *np.linspace(BELT, SHOULDER, 26)[1:], *(SHOULDER + (ROOF - SHOULDER) * math.sin(t) ** (2 / 3) for t in turn)]
    i = int(np.argmin([abs(z - ROOF_EDGE) for z in heights]))
    heights[i] = ROOF_EDGE
    around = np.linspace(-math.pi / 2, math.pi / 2, 81)
    straight = np.linspace(LENGTH / 2, JOINT, 8)[:-1]
    rows = []
    for z in heights:
        w, f = half_width(z), curve(NOSE, z)
        nose = [(w * math.copysign(abs(math.sin(t)) ** (2 / ROUND), t), JOINT - (JOINT - f) * abs(math.cos(t)) ** (2 / ROUND)) for t in around]
        rows.append([(x, d - LENGTH / 2, z) for x, d in [(-w, d) for d in straight] + nose + [(w, d) for d in straight[::-1]]])
    n, k = len(rows), len(rows[0])
    faces, kinds = [], []
    for i in range(n - 1):
        for j in range(k - 1):
            faces.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
            z, out = heights[i + 1], j < len(straight) or j >= len(straight) + len(around) - 1
            kinds.append(0 if z <= BELT + 1e-6 else 2 if out and heights[i] >= ROOF_EDGE - 1e-6 else 1)
    points = [p for r in rows for p in r]
    for way in (1, -1):
        mesh("body", [(x, way * y, z) for x, y, z in points], faces if way == 1 else [f[::-1] for f in faces], [c["red"], c["cream"], c["roof"]], kinds)


def stripe(c):
    """The line above the red around the nose. It ends with a slope before the joint."""
    rows = []
    for z in np.linspace(*STRIPE, 4):
        end = 2.44 - 0.6 * (z - STRIPE[0])
        a = [on(front, x, z, 0.005) for x in np.linspace(-1.0, 1.0, 41)]
        b = [on(lambda d, h: side(d, h), d, z, 0.005) for d in np.linspace(front(1.0, z)[1] + LENGTH / 2, end, 25)[1:]]
        rows.append([p * (-1, 1, 1) for p in b[::-1]] + a + b)
    k = len(rows[0])
    mesh("flat stripe", [p for r in rows for p in r], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(3) for j in range(k - 1)], c["stripe"])


def nose_parts(c):
    window = rounded([(-1.0, 2.885), (1.0, 2.885), (0.925, 3.475), (-0.925, 3.475)], 0.085)
    rim(front, window, 0.05, 0.022, c["metal"])
    field(front, smaller(window, 0.03), 0.008, c["panes"], "panes")
    line(front, [(0, 2.90), (0, 3.46)], 0.026, c["metal"], 0.008)
    for s in (-1, 1):
        # wipers: arm, blade, bearing
        pivot, tip = on(front, s * 0.46, 2.735, 0.05), on(front, s * 0.80, 3.09, 0.05)
        tube([pivot, tip], 0.014, c["black"], bend=False)
        line(front, [(s * 0.78, 2.93), (s * 0.82, 3.32)], 0.013, c["black"], 0.036)
        lathe(on(front, s * 0.46, 2.735, -0.01), (0, -1, 0.2), [(0, 0.035), (0.075, 0.03)], c["dark"], steps=16)
        # the step to clean the panes
        a, b = (s * 0.66, 2.66), (s * 0.80, 2.47)
        tube([on(front, *a, 0), on(front, *a, 0.05), on(front, *b, 0.05), on(front, *b, 0)], 0.016, c["handle"], "flat handle", False)
        # the lower lamps, with their fairings that run into the wall
        ways, sizes = [(0.877, 0.60), (0.88, 0.70), (0.92, 0.80), (1.0, 0.90), (1.10, 0.99), (1.20, 1.09)], [0.122, 0.124, 0.115, 0.09, 0.055, 0.01]
        t = np.linspace(0, 2 * math.pi, 32, endpoint=False)
        sweep([[(s * (x + r * math.cos(k)), d - LENGTH / 2, 1.60 + r * math.sin(k)) for k in t] for (x, d), r in zip(ways, sizes)], c["red"])
        lamp(c, (s * 0.877, 0.60 - LENGTH / 2, 1.60))
    lathe((0, 0.72 - LENGTH / 2, 2.68), (0, -1, 0), [(0, 0.128), (0.10, 0.122)], c["cream"])
    lamp(c, (0, 0.62 - LENGTH / 2, 2.68))
    box((-0.25, 0.65 - LENGTH / 2, 2.69), (0.075, 0.09, 0.11), c["cream"])  # the socket beside it
    # the sign of the railway and the number
    plate = rounded([(-0.275, 2.04), (0.275, 2.04), (0.275, 2.42), (-0.275, 2.42)], 0.085)
    field(front, plate, 0.012, c["plate"], "sign")
    field(front, smaller(plate, 0.045), 0.016, c["silver"])
    at = on(front, 0, 2.23, 0.022)
    up = front(0, 2.3) - front(0, 2.12)
    frame.sign(0.135, c["plate"], at, (1, 0, 0), up)
    field(front, rectangle(-0.42, 1.485, 0.42, 1.715, 0.02), 0.010, c["red"], "number plate")
    number = frame.writing("103 255-8", 0.235, c["number"], on(front, 0, 1.60, 0.016), (1, 0, 0), front(0, 1.7) - front(0, 1.5), bold=0.012)
    number.scale.x *= 0.72  # the narrow letters of the railway


def lamp(c, at):
    """Ring, reflector and glass of a round lamp, 23 cm wide, with `at` in the middle of its rear."""
    lathe(at, (0, -1, 0), [(-0.02, 0.118), (0.035, 0.118), (0.045, 0.108), (0.045, 0.094), (0.02, 0.09)], c["metal"])
    lathe(at, (0, -1, 0), [(0.0, 0.092), (0.028, 0.09), (0.036, 0.06), (0.040, 0.045)], c["lamp"], "flat lamp")
    lathe(at, (0, -1, 0), [(0.039, 0.045), (0.043, 0.02)], c["bulb"], "flat bulb", 24)


def sides(c):
    for s in (-1, 1):
        wall = lambda d, z, s=s: side(d, z, s)
        # the window of the cab
        window = rounded([(1.44, 2.885), (2.335, 2.885), (2.335, 3.47), (1.63, 3.47)], 0.075)
        rim(wall, window, 0.045, 0.018, c["metal"])
        field(wall, smaller(window, 0.03), 0.006, c["side panes"], "panes")
        field(wall, [(1.93, 2.945), (2.07, 2.945), (2.09, 3.41), (1.95, 3.41)], 0.010, c["sky"])
        line(wall, [(1.83, 2.90), (1.85, 3.45)], 0.022, c["metal"], 0.006)
        line(wall, [(1.52, 3.44), (1.58, 3.53), (1.68, 3.555), (2.33, 3.555), (2.43, 3.53), (2.46, 3.44)], 0.012, c["joint"], 0.006, "flat gutter")
        # joints of the body
        for d in (JOINT, 6.53, LENGTH - 6.43, LENGTH - JOINT):
            line(wall, [(d, 1.80), (d, ROOF_EDGE)], 0.016, c["joint"], -0.004, "flat joint")
        # the doors
        for d0, way in ((3.0, 1), (LENGTH - 3.0, -1)):
            p = lambda a, z: (d0 + way * a, z)
            line(wall, [p(0, 1.86), p(0, 3.38), p(0.05, 3.43), p(0.36, 3.43), p(0.41, 3.38), p(0.55, 2.78), p(0.55, 1.86), p(0, 1.86)], 0.008, c["joint"], name="flat joint")
            line(wall, [p(-0.27, 3.47), p(-0.22, 3.53), p(0.68, 3.53), p(0.73, 3.47)], 0.012, c["joint"], 0.006, "flat gutter")
            for a in (-0.12, 0.66):
                field(wall, rectangle(d0 + way * a - 0.075, 1.85, d0 + way * a + 0.075, 2.71), 0.004, c["joint"])
                tube([on(wall, *p(a, z), 0.03) for z in (1.89, 2.67)], 0.016, c["metal"], "flat rail", False)
                tube([on(wall, *p(a, 1.26), 0), on(wall, *p(a, 1.28), 0.05), on(wall, *p(a, 1.75), 0.05), on(wall, *p(a, 1.77), 0)], 0.014, c["metal"], "flat rail", False)
            lathe(on(wall, *p(0.11, 2.67), 0), (s, 0, 0), [(0, 0.09), (0.006, 0.088)], c["joint"], "flat lock", 24)
            low, high = sorted((d0, d0 + way * 0.56))
            field(wall, rectangle(low, 1.525, high, 1.665, 0.06), 0.005, c["black"], "step")
            field(lambda d, z, s=s: frame_side(d, z, s), rectangle(low, 0.96, high, 1.09, 0.05), 0.005, c["black"], "step")
        # the grilles
        for k in range(5):
            a, b = 4.45 + 2.18 * k, 6.44 + 2.18 * k
            for z0, z1 in ((2.11, 2.72), (2.85, 3.45)):
                outline = rectangle(a, z0, b, z1, 0.015)
                field(wall, outline, 0.004, c["grille"])
                rim(wall, outline, 0.04, 0.016, c["seal"], "flat rim")
                quads, n = [], 24
                for i in range(n):
                    x = a + 0.06 + (b - a - 0.12) * (i + 0.25) / n
                    quads.append([on(wall, *q, 0.007) for q in ((x, z0 + 0.05), (x + 0.04, z0 + 0.05), (x + 0.04, (z0 + z1) / 2), (x, (z0 + z1) / 2))])
                    quads.append([on(wall, *q, 0.007) for q in ((x, (z0 + z1) / 2), (x + 0.04, (z0 + z1) / 2), (x + 0.04, z1 - 0.05), (x, z1 - 0.05))])
                mesh("flat slats", [p for q in quads for p in q], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(quads))], c["slats"])
        frame.sign(0.12, c["line"], on(wall, LENGTH / 2, 1.50, 0.004), (0, s, 0), (0, 0, 1))
        rim(wall, rounded([(LENGTH / 2 - 0.27, 1.33), (LENGTH / 2 + 0.27, 1.33), (LENGTH / 2 + 0.27, 1.67), (LENGTH / 2 - 0.27, 1.67)], 0.08), 0.03, 0.005, c["line"], "flat")


# ---- The frame and what is below

BEAM_D, BEAM_X = 0.62, 1.13  # the buffer beam, and its corners


def frame_side(d, z, s=1):
    d2 = min(d, LENGTH - d)
    return np.array([s * (1.552 - (1.552 - BEAM_X) * max((JOINT - d2) / (JOINT - BEAM_D), 0) ** 2.7), d - LENGTH / 2, z])


def underframe(c):
    ds = [*np.linspace(BEAM_D, JOINT, 21), *np.linspace(JOINT, LENGTH - JOINT, 5)[1:-1], *np.linspace(LENGTH - JOINT, LENGTH - BEAM_D, 21)]
    outline = [frame_side(d, 0) for d in ds] + [frame_side(d, 0, -1) for d in ds[::-1]]
    ring = lambda z, out=0.0: [(x + math.copysign(out, x), y, z) for x, y, _ in outline]
    lo, hi = FRAME
    sweep([ring(lo), ring(hi)], c["frame"], "frame")
    # the lines at its upper and its lower edge
    for s in (-1, 1):
        for z0, z1 in ((lo + 0.002, lo + 0.04), (hi - 0.05, hi - 0.004)):
            rows = [[frame_side(d, z, s) + (s * 0.005, 0, 0) for d in ds] for z in (z0, z1)]
            k = len(ds)
            mesh("flat line", rows[0] + rows[1], [(j, j + 1, k + j + 1, k + j) for j in range(k - 1)], c["line"])
    for way in (1, -1):
        front_end(c, way)


def front_end(c, way):
    """Buffers, coupling, hoses and skirt; way = -1 puts them at the rear."""
    y = lambda d: way * (d - LENGTH / 2)
    out = (0, -way, 0)
    box((0, y(BEAM_D - 0.01), 1.03), (2 * BEAM_X - 0.02, 0.05, 0.34), c["beam"])
    for s in (-1, 1):
        x = s * 0.875
        box((x, y(BEAM_D - 0.045), 1.02), (0.36, 0.05, 0.29), c["dark"])
        lathe((x, y(BEAM_D - 0.05), 1.05), out, [(0, 0.15), (0.05, 0.125), (0.27, 0.125), (0.28, 0.135), (0.32, 0.135), (0.33, 0.09), (0.53, 0.09)], c["buffer"])
        lathe((x, y(0.055), 1.05), out, [(0, 0.10), (0.015, 0.215), (0.03, 0.225), (0.045, 0.22), (0.053, 0.15), (0.055, 0.05)], c["buffer"], "buffer", 56)
        for a, long in ((0.44, 0.0), (0.63, 0.04)):  # the hoses of the brake
            hose = [(a, 0.57, 0.90), (a, 0.42, 0.84), (a + 0.02, 0.36, 0.62 - long), (a + 0.05, 0.43, 0.42 - long), (a + 0.07, 0.56, 0.36 - long)]
            tube([(s * u, y(d), z) for u, d, z in hose], 0.026, c["dark"])
            box((s * a, y(0.56), 0.90), (0.07, 0.08, 0.08), c["steel"])
    # the screw coupling, hanging down
    box((0, y(BEAM_D - 0.04), 1.01), (0.42, 0.04, 0.30), c["dark"])
    box((0, y(0.45), 1.06), (0.09, 0.30, 0.14), c["steel"], 0.03)
    for s in (-1, 1):
        tube([(s * 0.045, y(0.36), 1.08), (s * 0.11, y(0.34), 0.98), (s * 0.12, y(0.36), 0.72), (s * 0.09, y(0.38), 0.52)], 0.03, c["steel"])
    box((0, y(0.36), 0.80), (0.24, 0.06, 0.06), c["steel"], 0.02)
    box((0, y(0.38), 0.52), (0.26, 0.07, 0.08), c["steel"], 0.025)
    # the skirt
    rings = []
    for z, x, d in ((0.90, 1.36, 0.70), (0.55, 1.33, 0.72), (0.30, 1.26, 0.80), (0.22, 1.20, 0.86)):
        half = [(x * abs(math.sin(t)) ** 0.62 * math.copysign(1, t), y(1.95 - (1.95 - d) * abs(math.cos(t)) ** 0.62), z) for t in np.linspace(-math.pi / 2, math.pi / 2, 49)]
        rings.append(half[::way])
    sweep(rings, c["black"], "skirt")


def bogies(c):
    tyre = [(-0.03, 0.655), (0, 0.655), (0.01, 0.627), (0.135, 0.622), (0.14, 0.61), (0.14, 0.54), (0.10, 0.53), (0.09, 0.2), (0.15, 0.16), (0.16, 0.05)]
    for middle in (-4.8, 4.8):
        for s in (-1, 1):
            for a in (-2.25, 0, 2.25):
                at = (s * 0.70, middle + a, 0.625)
                lathe(at, (s, 0, 0), tyre, [c["dark"], c["steel"], c["black"]], "wheel", 56, [0, 0, 0, 1, 1, 0, 2, 0, 0])
                lathe((s * 0.85, middle + a, 0.625), (s, 0, 0), [(0, 0.20), (0.28, 0.19), (0.30, 0.17), (0.33, 0.10), (0.34, 0.04)], c["dark"], "axle", 32)
                # the arms and springs beside each axle
                for b in (-0.42, 0.42):
                    lathe((s * 1.08, middle + a + b, 0.42), (0, 0, 1), [(0, 0.11), (0.02, 0.11), (0.03, 0.09), (0.34, 0.09), (0.35, 0.11), (0.38, 0.11)], c["dark"], "spring", 20)
                box((s * 1.08, middle + a, 0.37), (0.16, 1.15, 0.08), c["dark"], 0.02)
            box((s * 1.10, middle, 0.86), (0.18, 6.5, 0.20), c["dark"], 0.03)
            for a, long in ((-3.05, 0.55), (-1.12, 0.5), (1.12, 0.5), (3.05, 0.55)):
                box((s * 1.26, middle + a, 0.72), (0.22, long, 0.26), c["buffer"], 0.04)
        box((0, middle, 0.55), (1.2, 5.6, 0.5), c["black"], 0.05)
    # between the bogies: tanks, boxes and the transformer
    box((0, 0, 0.62), (2.3, 2.3, 0.54), c["dark"], 0.06)
    for s in (-1, 1):
        lathe((s * 1.25, -1.5, 0.68), (0, 1, 0), [(0, 0.12), (0.05, 0.19), (0.95, 0.19), (1.0, 0.12)], c["dark"])
        box((s * 1.22, 0.65, 0.66), (0.35, 1.3, 0.42), c["dark"], 0.03)
    box((0, 0, 0.85), (2.4, LENGTH - 5.0, 0.12), c["black"], name="floor")


# ---- The roof

def insulator(c, x, d, z0, z1):
    n = 4
    p = [(0, 0.05)]
    for i in range(n):
        h = (z1 - z0) * (i + 0.5) / n
        p += [(h - 0.018, 0.05), (h - 0.008, 0.085), (h + 0.004, 0.085), (h + 0.022, 0.05)]
    lathe((x, d - LENGTH / 2, z0), (0, 0, 1), p + [(z1 - z0, 0.05)], c["insulator"], "insulator", 24)


def pan(c, y, z):
    """The contact strips across the track with their horns, 1.95 m wide."""
    for a in (-0.17, 0.17):
        half = [(0.52, 0), (0.62, -0.02), (0.76, -0.08), (0.90, -0.18), (0.965, -0.29)]
        tube([(-x, y + a, z + h) for x, h in half[::-1]] + [(x, y + a, z + h) for x, h in half], 0.018, c["arm"], "pan")
        box((0, y + a, z + 0.012), (1.08, 0.05, 0.035), c["dark"])
    for s in (-1, 1):
        tube([(s * 0.44, y - 0.17, z - 0.03), (s * 0.44, y + 0.17, z - 0.03)], 0.02, c["arm"], bend=False)


def pantograph(c, way, up):
    """A single-arm pantograph; way = 1 at the front. Its knee points to the end of the locomotive. up: the height of the strips."""
    y = lambda d: way * (d - LENGTH / 2)
    for x in (-0.80, 0.80):
        for d in (3.05, 4.50):
            insulator(c, x, d if way == 1 else LENGTH - d, 3.80, 4.02)
        tube([(x, y(3.0), 4.06), (x, y(4.55), 4.06)], 0.035, c["arm"], bend=False)
    for d in (3.05, 4.50):
        box((0, y(d), 4.06), (1.66, 0.07, 0.08), c["arm"])
    hinge = np.array((0, y(4.42), 4.13))
    if up > 4.6:
        d, z = 4.42 - 1.75 * math.cos(math.asin((up - 4.18) / 3.6)), 4.13 + 1.75 * (up - 4.18) / 3.6
    else:
        d, z = 2.45, 4.10
    knee, top = np.array((0, y(d), z)), np.array((0, y(4.15), up - 0.05))
    lathe(hinge - (0.32, 0, 0), (1, 0, 0), [(0, 0.05), (0.64, 0.05)], c["arm"], steps=16)
    tube([hinge, knee], 0.05, c["arm"], bend=False)
    tube([hinge + (0.0, way * -0.38, -0.02), knee + (0.0, way * -0.06, -0.10)], 0.018, c["arm"], bend=False)
    lathe(knee - (0.13, 0, 0), (1, 0, 0), [(0, 0.055), (0.26, 0.055)], c["arm"], steps=16)
    for s in (-1, 1):
        tube([knee + (s * 0.11, 0, 0), top + (s * 0.42, 0, 0)], 0.024, c["arm"], bend=False)
    tube([top - (0.44, 0, 0), top + (0.44, 0, 0)], 0.02, c["arm"], bend=False)
    pan(c, top[1], up)


def roof(c):
    # the hood in the middle, with its sloping sides and their panes
    d0, d1, top = 6.8, 12.75, 4.17
    low = [(-1.02, d0), (1.02, d0), (1.02, d1), (-1.02, d1)]
    high = [(-0.80, d0 + 0.32), (0.80, d0 + 0.32), (0.80, d1 - 0.32), (-0.80, d1 - 0.32)]
    points = [(x, d - LENGTH / 2, 3.72) for x, d in low] + [(x, d - LENGTH / 2, top) for x, d in high]
    mesh("hood", points, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c["hood"], bevel=0.05)
    for s in (-1, 1):
        flank = lambda d, z, s=s: np.array([s * (1.02 - 0.22 * (z - 3.72) / (top - 3.72)), d - LENGTH / 2, z])
        for k in range(5):
            a = d0 + 0.42 + k * 1.03
            rim(flank, rectangle(a, 3.93, a + 0.95, 4.11, 0.06), 0.025, 0.014, c["roof"])
            field(flank, rectangle(a + 0.02, 3.95, a + 0.93, 4.09, 0.05), 0.006, c["seal"])
    # the wire along the roof
    for d in (5.6, 8.0, 10.4, 12.5, 14.0):
        insulator(c, 0.45, d, 3.84 if d < 7 or d > 13 else top, 4.40)
    tube([(x, d - LENGTH / 2, z) for x, d, z in ((0.80, 4.6, 4.08), (0.45, 5.6, 4.42), (0.45, 14.0, 4.42), (0.80, 14.9, 4.08))], 0.016, c["arm"], bend=False)
    lathe((-0.3, 5.4 - LENGTH / 2, 4.05), (0, 1, 0), [(0, 0.08), (0.05, 0.11), (0.6, 0.11), (0.65, 0.08)], c["roof"])
    pantograph(c, 1, 4.48)
    pantograph(c, -1, 5.75)


def build():
    c = paints()
    reflection(c["panes"], "#7f8899", 0.2)
    body(c)
    stripe(c)
    nose_parts(c)
    sides(c)
    underframe(c)
    bogies(c)
    roof(c)


def at(d):
    return d - LENGTH / 2


# Places on the locomotive and where they are on the wall
POINTS = [
    ((-0.877, at(0.56), 1.60), (-4.902, 2.459)), ((0.877, at(0.56), 1.60), (-4.525, 2.435)), ((0, at(0.58), 2.68), (-4.720, 2.706)),  # the lamps
    ((0.875, at(0), 1.05), (-4.561, 2.280)),  # the buffer; the other one is drawn too far inside
    ((-1.0, None, 2.885), (-4.875, 2.787)), ((1.0, None, 2.885), (-4.450, 2.775)),  # the windscreen, below
    ((-0.925, None, 3.475), (-4.842, 2.930)), ((0.925, None, 3.475), (-4.447, 2.930)),  # and above
    ((0, None, 2.885), (-4.695, 2.785)), ((0, None, 3.475), (-4.672, 2.928)),  # its post
    ((None, at(1.44), 2.885), (-4.362, 2.775)), ((None, at(2.335), 2.885), (-4.262, 2.760)), ((None, at(2.335), 3.47), (-4.270, 2.900)),  # the window of the cab
    ((None, at(4.45), 3.45), (-4.125, 2.855)), ((None, at(4.45), 2.72), (-4.105, 2.700)), ((None, at(4.45), 2.11), (-4.105, 2.565)),  # the first grilles
    ((None, at(6.53), 3.45), (-4.020, 2.810)), ((None, at(6.53), 2.72), (-4.012, 2.683)),  # and the second ones
    ((1.30, "far", ROOF_EDGE), (-3.930, 2.800)), ((1.54, "far", 1.78), (-3.930, 2.512)),  # upper and lower edge of the wall
    ((1.552, "far", 1.205), (-3.930, 2.435)), ((1.552, "far", 0.895), (-3.930, 2.395)),  # the frame
]

if __name__ == "__main__":
    frame.main("class_103", build, POINTS)
