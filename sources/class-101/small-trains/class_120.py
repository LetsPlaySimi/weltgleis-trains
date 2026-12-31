"""The class 120 in orient red with the white field on the front, as built from 1987 on: the small train in the middle of those of then.

Sources: length 19.20 m, width 2.82 m, height 3.93 m, pivots 10.20 m, axles 2.80 m apart, wheels 1.25 m are from https://de.wikipedia.org/wiki/DB-Baureihe_120.
Buffers 1.05 m high and 1.75 m apart are the usual ones. The rest is measured in two photos of Wikimedia Commons whose cameras were calculated together
from buffers, bogies and symmetry (to about 2 cm on the front and the cab, 5 cm on the roof):
"Lokomotiven-der-db-baureihe-120-im-ausbesserungswerk-freimann--1988-07-27--picture-by-ulrich-steuber--pd.jpg" and "120 159-9 (Flickr 4838460692).jpg".
The white field follows "Gera Hauptbahnhof - 1997.03.19-01.Original (52610643674).jpg", the roof "DB 120 111-0 TRS.jpg".
The pantographs stand up to 0.8 m nearer to the ends than on the real one and the front one is lower, as on the template.
Estimates: everything behind the buffer beam and between the bogies, and the thickness of all bars and tubes. The number is invented: the series ended with 160.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh
import bpy
import frame
from mathutils import Matrix, Vector

W = 1.41  # half the width
LOW, KNEE = 0.973, 1.93  # lower edge of the body, bend of the front
EAVE, RIDGE, SHOULDER = 3.213, 3.87, 0.95  # lower and upper edge of the slanting grilles, and how far out the upper one is
CAB = -6.23  # behind it the roof is grey
UPPER, LOWER = 0.375, 0.285  # how far the front leans back for a metre up or down from the bend
CUT, CUT_TOP = 1.128, 1.348  # the opening in the front for the buffer beam
UP, UNDER = Vector((0, UPPER, 1)), Vector((0, -LOWER, 1))  # "up" on both parts of the front
SLANT = (RIDGE - EAVE) / (W - SHOULDER)


# ---- Shapes

def mesh(name, points, faces, mat, smooth=35.0):
    """`smooth`: edges that bend by more degrees stay sharp; 0 for flat faces."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in points], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def grid(name, rows, mat, skip=None):
    """A surface through rows of points. `skip(row, column)` leaves holes."""
    n = len(rows[0])
    faces = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1) if not (skip and skip(i, j))]
    return mesh(name, [p for r in rows for p in r], faces, mat)


def loft(name, rings, mat, smooth=35.0):
    """Closed rings of points, one behind the other, with lids on both ends."""
    n = len(rings[0])
    faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
    faces += [tuple(range(n)), tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return mesh(name, [p for r in rings for p in r], faces, mat, smooth)


def box(name, x, y, z, mat, bevel=0.012):
    """From the smaller to the larger number on each axis."""
    o = loft(name, [[(a, b, k) for a, b in ((x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1]))] for k in z], mat, 0)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments = bevel, 2
    return o


def plate(name, outline, x, mat):
    """A piece with the outline (y, z), as thick as from x[0] to x[1]."""
    return loft(name, [[(k, a, b) for a, b in outline] for k in x], mat, 0)


def turned(name, at, way, profile, mat, steps=32):
    """A round body around `way`: (distance along it, radius) from one end to the other."""
    way = Vector(way).normalized()
    a = way.orthogonal().normalized()
    b = way.cross(a)
    turns = [2 * math.pi * k / steps for k in range(steps)]
    return loft(name, [[Vector(at) + way * d + (a * math.cos(t) + b * math.sin(t)) * max(r, 0.0005) for t in turns] for d, r in profile], mat)


def tube(name, path, radius, mat, round_off=4):
    """A bar or hose through the places of `path`, with round corners if there are more than two."""
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", radius, 3, True
    p, out = [Vector(k) for k in path], []
    for i, k in enumerate(p):
        if 0 < i < len(p) - 1 and round_off:
            a, b = k + (p[i - 1] - k) * 0.35, k + (p[i + 1] - k) * 0.35
            out += [a.lerp(k, t).lerp(k.lerp(b, t), t) for t in (j / round_off for j in range(round_off + 1))]
        else:
            out.append(k)
    s = c.splines.new("POLY")
    s.points.add(len(out) - 1)
    for q, k in zip(s.points, out):
        q.co = (*k, 1)
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    return o


def rounded(corners, radius, steps=8):
    """The outline of a flat shape with round corners."""
    out = []
    for i, k in enumerate(corners):
        k, a, b = Vector(k), Vector(corners[i - 1]), Vector(corners[(i + 1) % len(corners)])
        a, b = (a - k).normalized(), (b - k).normalized()
        half = a.angle(b) / 2
        middle, start = k + (a + b).normalized() * radius / math.sin(half), k + a * radius / math.tan(half)
        turn = (start - middle).angle_signed(k + b * radius / math.tan(half) - middle)
        for j in range(steps + 1):
            out.append(tuple(middle + Matrix.Rotation(-turn * j / steps, 2) @ (start - middle)))
    return out


def mirrored(before, axis):
    """The same once more on the other side: everything that came after `before`, a list of objects."""
    for o in [o for o in bpy.context.collection.objects if o not in before]:
        c = o.copy()
        c.matrix_world = Matrix.Scale(-1, 4, axis) @ o.matrix_world
        bpy.context.collection.objects.link(c)


# ---- The body

def front(x, z):
    """How far in front the flat part of the front is, a little curved from side to side."""
    return -9.10 + (UPPER * (z - KNEE) if z > KNEE else LOWER * (KNEE - z)) + 0.04 * (x / 1.1) ** 2


def on_front(x, z, off=0.0):
    n = Vector((0, -1, UPPER if z > KNEE else -LOWER)).normalized()
    return Vector((x, front(x, z), z)) + n * off


def fillet(a, b, r):
    """Where two distances to surfaces meet, the edge is round."""
    return min(-r, max(a, b)) + math.hypot(max(a + r, 0), max(b + r, 0))


def outside(x, y, z):
    """Distance to the surface of a cab, negative inside."""
    x = abs(x)
    ease = min(max((y + 8.3) / 0.5, 0), 1)
    ease = ease * ease * (3 - 2 * ease)  # behind the front the edges of the roof become sharp
    roof = (z - 3.93 - 0.16 * (y - CAB) + 0.025 * (x / SHOULDER) ** 2) / math.hypot(1, 0.16)
    slant = (z - EAVE + 0.0385 * (y - CAB) - (W - x) * SLANT) / math.hypot(1, SLANT)
    face = (front(x, z) - y) / math.hypot(1, UPPER)
    top = fillet(fillet(roof, slant, 0.16 - 0.13 * ease), face, 0.17)
    return fillet(top, x - W, 0.27 - 0.255 * ease)


def reach(at, way):
    """The place on the surface from a place inside."""
    a, b = 0.0, 4.0
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if outside(*(at + way * m)) < 0 else (a, m)
    return at + way * a


def profile(x):
    """The line over the front and the roof at x, from the lower edge to the end of the cab."""
    heights = [LOW, 1.1, 1.22, CUT_TOP, 1.5, 1.7, 1.85, KNEE] + [KNEE + (3.05 - KNEE) * k / 10 for k in range(1, 11)]
    out = [reach(Vector((x, -7.6, z)), Vector((0, -1, 0))) for z in heights]
    out += [reach(Vector((x, -7.6, 3.05)), Vector((0, -math.cos(t), math.sin(t)))) for t in (math.pi / 2 * k / 44 for k in range(1, 45))]
    return out + [reach(Vector((x, -7.6 + (CAB + 7.6) * k / 24, 3.05)), Vector((0, 0, 1))) for k in range(1, 25)]


def body(red, wall, roof, dark, black):
    half = [0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.86, 0.92, 0.97, 1.02, 1.07, 1.1, CUT]
    half += [CUT + (W - 0.0002 - CUT) * math.sin(math.pi / 2 * k / 22) for k in range(1, 23)]
    across = [-x for x in half[:0:-1]] + half
    lines = [profile(x) for x in across]
    start = list(bpy.context.collection.objects)
    grid("cab", lines, red, lambda i, j: j < 3 and abs(across[i] + across[i + 1]) < 2 * CUT)
    for s in (-1, 1):  # the round corners of the opening
        arc = [(s * (CUT - 0.07 + 0.07 * math.sin(t)), CUT_TOP - 0.07 + 0.07 * math.cos(t)) for t in (math.pi / 2 * k / 6 for k in range(7))]
        mesh("corner", [on_front(s * CUT, CUT_TOP)] + [on_front(*p) for p in arc], [(0, k, k + 1) for k in range(1, 7)], red)
        box("cheek", sorted((s * CUT, s * (CUT + 0.01))), (-8.78, -8.0), (LOW, CUT_TOP), black, 0)
    box("above the beam", (-CUT, CUT), (-8.86, -8.0), (CUT_TOP, CUT_TOP + 0.01), black, 0)
    mirrored(start, (0, 1, 0))
    start = list(bpy.context.collection.objects)
    side = [(p.y, p.z) for p in lines[-1]]
    side += [(-y, z) for y, z in side[::-1]]
    mesh("side", [(W - 0.0002, y, z) for y, z in side], [tuple(range(len(side)))], wall, 0)
    mesh("slope", [(W, CAB, EAVE), (W, -CAB, EAVE), (SHOULDER, -CAB, RIDGE), (SHOULDER, CAB, RIDGE)], [(0, 1, 2, 3)], roof, 0)
    mirrored(start, (1, 0, 0))
    arch = [(SHOULDER * k / 8, 3.93 - 0.06 * (k / 8) ** 2) for k in range(-8, 9)]
    grid("roof", [[(x, y, z) for x, z in arch] for y in (CAB, -CAB)], dark)
    box("floor", (-W + 0.02, W - 0.02), (-8.0, 8.0), (LOW + 0.005, LOW + 0.02), black, 0)


def slope(y, t, off=0.0):
    """A place on the slanting part of the roof, t = 0 at the wall to 1 at the top."""
    n = Vector((SLANT, 0, 1)).normalized()
    return Vector((W - (W - SHOULDER) * t, y, EAVE + (RIDGE - EAVE) * t)) + n * off


def grille(y0, y1, mat, rib, spacing):
    """A panel of the slanting grilles, with upright ribs."""
    mesh("grille", [slope(y0, 0.06, 0.006), slope(y1, 0.06, 0.006), slope(y1, 0.93, 0.006), slope(y0, 0.93, 0.006)], [(0, 1, 2, 3)], mat, 0)
    n = round((y1 - y0) / spacing)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        edge = k in (0, n)
        mesh("flat rib", [slope(y + a, t, 0.014) for a, t in ((-0.012, 0.06), (0.012, 0.06), (0.012, 0.93), (-0.012, 0.93))], [(0, 1, 2, 3)], mat if edge else rib, 0)


# ---- The front

def ring(name, outline, width, off, mat):
    """A frame on the front: outline (x, z) from outside, and how wide it is."""
    outline = [(a[0] + (b[0] - a[0]) * k / 6, a[1] + (b[1] - a[1]) * k / 6) for a, b in zip(outline, outline[1:] + outline[:1]) for k in range(6)]
    c = Vector((sum(p[0] for p in outline), sum(p[1] for p in outline))) / len(outline)
    size = Vector((max(abs(p[0] - c.x) for p in outline), max(abs(p[1] - c.y) for p in outline)))
    inner = [(c.x + (x - c.x) * (1 - width / size.x), c.y + (z - c.y) * (1 - width / size.y)) for x, z in outline]
    rows = [[on_front(*p, h) for p in line + line[:1]] for line, h in ((outline, 0.0), (outline, off), (inner, off), (inner, 0.0))]
    return grid(name, rows, mat)


def field(name, x0, x1, low, high, off, mat, steps=12):
    """A painted field or pane on the front. The edges x0, x1 are given for t = 0 below to 1 above, `low` and `high` for x."""
    rows = []
    for j in range(steps + 1):
        t = j / steps
        a, b = x0(t), x1(t)
        rows.append([on_front(x, low(x) + (high(x) - low(x)) * t, off) for x in (a + (b - a) * k / 24 for k in range(25))])
    return grid(name, rows, mat)


def lamp(x, z, radius, ring_mat, light, lens):
    up = UP if z > KNEE else UNDER
    n = Vector((1, 0, 0)).cross(up).normalized()
    at = on_front(x, z)
    turned("lamp ring", at, n, [(-0.03, radius), (0.035, radius), (0.05, radius - 0.012), (0.05, radius - 0.038), (0.02, radius - 0.05)], ring_mat, 48)
    turned("lamp glass", at, n, [(0.015, radius - 0.042), (0.034, radius - 0.06), (0.042, 0.03), (0.043, 0.0)], light, 48)
    turned("flat lamp middle", at, n, [(0.044, radius * 0.36), (0.046, 0.0)], lens)


def face(m):
    white = m["white"]
    top = lambda x: 2.64
    field("flat bib", lambda t: -1.085 - 0.025 * t, lambda t: 1.085 + 0.025 * t, lambda x: 1.945 + 0.105 * abs(x) / 1.085, top, 0.003, m["bib"])
    outline = rounded([(-1.115, 2.6), (1.115, 2.6), (1.085, 3.375), (-1.085, 3.375)], 0.11)
    ring("windscreen frame", outline, 0.052, 0.016, m["frame"])
    field("panes", lambda t: -1.08 + 0.03 * t, lambda t: 1.08 - 0.03 * t, lambda x: 2.63, lambda x: 3.345, 0.006, m["glass"])
    field("flat blind", lambda t: -1.03, lambda t: 1.03, lambda x: 3.19, lambda x: 3.29, 0.008, m["sky"], 1)
    field("flat blind edge", lambda t: -1.035, lambda t: 1.035, lambda x: 3.165, lambda x: 3.195, 0.009, white, 1)
    field("post", lambda t: -0.035, lambda t: 0.035, lambda x: 2.64, lambda x: 3.34, 0.018, m["frame"], 1)
    for s in (-1, 1):
        base, knee = (0.72 if s > 0 else -0.86, 2.565), (0.985 * s, 2.86)
        turned("wiper shaft", on_front(*base), (0, -1, UPPER), [(0, 0.03), (0.05, 0.03)], m["black"], 12)
        tube("wiper arm", [on_front(*base, 0.045), on_front(*knee, 0.05)], 0.014, m["black"])
        tube("wiper blade", [on_front(1.0 * s, 2.69, 0.03), on_front(0.965 * s, 3.2, 0.03)], 0.014, m["black"])
        tube("washer", [on_front(0.52 * s, 2.6, 0.02), on_front(0.52 * s, 2.55, 0.05), on_front(0.55 * s, 2.5, 0.02)], 0.007, m["steel"])
        tube("grip", [on_front(0.45 * s, 2.43), on_front(0.45 * s, 2.43, 0.05), on_front(0.9 * s, 2.43, 0.05), on_front(0.9 * s, 2.43)], 0.014, m["steel"])
        lamp(0.872 * s, 1.646, 0.145, m["frame"], m["light"], m["lens"])
    lamp(0, 2.44, 0.13, m["frame"], m["light"], m["lens"])
    sign_at = 2.125
    outer = rounded([(-0.215, sign_at - 0.14), (0.215, sign_at - 0.14), (0.215, sign_at + 0.14), (-0.215, sign_at + 0.14)], 0.065)
    ring("flat sign frame", outer, 0.033, 0.006, m["red"])
    frame.sign(0.105, m["red"], on_front(0, sign_at, 0.004), (1, 0, 0), UP)
    frame.writing("120 163-1", 0.175, white, on_front(-0.02, 1.645, 0.002), (1, 0, 0), UNDER, bold=0.012)
    box("socket", (-0.42, -0.31), (front(0, 2.42) - 0.07, front(0, 2.42) + 0.02), (2.36, 2.48), m["steel"])


def shine(mat):
    """The light on the round corner beside the front, which the pictures of then draw as a line."""
    rows = []
    for k in range(25):
        z = KNEE + 0.04 + 1.17 * k / 24
        wide = 0.027 * math.sqrt(max(0.05, 1 - (abs(k - 12) / 12) ** 12))  # round ends
        row = []
        for x in (1.345 + wide * d for d in (-1, -0.33, 0.33, 1)):
            p = reach(Vector((x, -7.6, z)), Vector((0, -1, 0)))
            n = Vector([outside(*(p + e)) - outside(*(p - e)) for e in (Vector((0.001, 0, 0)), Vector((0, 0.001, 0)), Vector((0, 0, 0.001)))])
            row.append(p + n.normalized() * 0.006)
        rows.append(row)
    grid("flat shine", rows, mat)


# ---- Below the front

def beam(m):
    black, dark, grey = m["black"], m["dark"], m["buffer"]
    box("beam", (-1.12, 1.12), (-9.02, -8.75), (0.85, 1.2), dark, 0.02)
    box("behind", (-1.12, 1.12), (-8.72, -8.6), (0.24, 1.0), black, 0)
    for s in (-1, 1):
        c = 0.875 * s
        turned("buffer", (c, -9.0, 1.05), (0, -1, 0), [(0, 0.16), (0.03, 0.16), (0.03, 0.125), (0.3, 0.125), (0.31, 0.1), (0.57, 0.1)], dark)
        edge = rounded([(c - 0.23, 0.885), (c + 0.23, 0.885), (c + 0.23, 1.215), (c - 0.23, 1.215)], 0.055)
        bulge = lambda x, z, y, k: (c + (x - c) * k, y, 1.05 + (z - 1.05) * k)
        loft("buffer plate", [[bulge(x, z, y, k) for x, z in edge] for y, k in ((-9.55, 0.97), (-9.555, 1), (-9.58, 1), (-9.592, 0.96), (-9.597, 0.7), (-9.6, 0.1))], grey, 50)
        box("tread", sorted((0.42 * s, 1.03 * s)), (-9.22, -8.86), (1.28, 1.3), dark, 0)
        for x, y in ((0.44, -9.15), (0.6, -9.12)):  # air pipes with their cocks
            tube("hose", [(x * s, -9.03, 0.86), (x * s, y - 0.05, 0.78), (x * s, y - 0.16, 0.45), (x * s * 1.03, y + 0.02, 0.34), (x * s * 1.05, y + 0.16, 0.5)],
                0.024, m["hose"], 8)
            turned("cock", (x * s, -9.05, 0.86), (0, 0, -1), [(0, 0.035), (0.09, 0.035)], grey, 12)
            tube("cock handle", [(x * s - 0.04, -9.09, 0.84), (x * s - 0.05, -9.1, 0.95)], 0.009, m["red"])
        # the shunter's step
        for x in (1.03, 1.21):
            tube("step", [(x * s, -8.8, 0.9), (x * s, -8.93, 0.72), (x * s, -8.93, 0.47)], 0.016, grey, 3)
        box("step", sorted((1.02 * s, 1.22 * s)), (-9.0, -8.88), (0.46, 0.48), grey, 0)
        # the plough, turned outwards
        rows = [[((0.1 + 1.06 * k / 8) * s, -8.98 + 0.16 * (k / 8) ** 2 - 0.13 * (1 - t) ** 2, 0.24 + 0.28 * t) for k in range(9)] for t in (0, 0.2, 0.4, 0.7, 1)]
        grid("plough", rows, m["plough"])
    box("plough holder", (-0.95, 0.95), (-8.95, -8.4), (0.5, 0.56), black)
    box("coupling plate", (-0.27, 0.27), (-9.1, -9.0), (0.87, 1.235), dark, 0.015)
    for x in (-0.235, 0.235):
        for z in (0.91, 1.0, 1.1, 1.195):
            turned("bolt", (x, -9.1, z), (0, -1, 0), [(0, 0.016), (0.014, 0.016)], grey, 8)
    hook = [(-9.1, 1.0), (-9.1, 1.12), (-9.3, 1.12), (-9.42, 1.16), (-9.46, 1.1), (-9.4, 1.07), (-9.37, 1.03), (-9.42, 0.98), (-9.36, 0.94), (-9.24, 0.97)]
    plate("hook", hook, (-0.03, 0.03), grey)
    for s in (-1, 1):
        tube("shackle", [(0.045 * s, -9.33, 1.04), (0.07 * s, -9.4, 0.85), (0.05 * s, -9.38, 0.68)], 0.02, grey)
        tube("shackle", [(0.04 * s, -9.38, 0.66), (0.06 * s, -9.4, 0.5), (0.0, -9.4, 0.42)], 0.018, grey)
    turned("spindle", (0, -9.38, 0.72), (0, 0, -1), [(0, 0.03), (0.1, 0.03), (0.1, 0.02), (0.22, 0.02)], grey, 12)


# ---- The side, made once for +X

def outline_line(name, corners, width, mat, x=W + 0.003):
    """A joint on the side: a thin line along (y, z)."""
    n = len(corners)
    c = Vector((sum(p[0] for p in corners), sum(p[1] for p in corners))) / n
    grow = [Vector(p) + (Vector(p) - c).normalized() * width for p in corners]
    mesh(name, [(x, *p) for p in corners] + [(x, *p) for p in grow], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], mat, 0)


def cab_side(m):
    """Window, door, rails: for the front end, the other one is its mirror image."""
    window = rounded([(-8.15, 2.6), (-7.57, 2.6), (-7.57, 3.19), (-7.985, 3.19)], 0.075)
    outline_line("window rubber", window, 0.03, m["black"], W + 0.006)
    mesh("side pane", [(W + 0.004, y, z) for y, z in window], [tuple(range(len(window)))], m["side glass"], 0)
    outline_line("flat door joint", rounded([(-7.352, 1.6), (-6.72, 1.6), (-6.72, 3.17), (-7.352, 3.17)], 0.06), 0.018, m["joint"])
    for y in (-7.44, -6.655):
        tube("flat rail", [(W, y, 2.805), (W + 0.06, y, 2.805), (W + 0.06, y, 1.19), (W, y, 1.19)], 0.019, m["steel"])
    tube("door handle", [(W, -7.27, 2.38), (W + 0.045, -7.27, 2.38), (W + 0.045, -7.13, 2.38)], 0.013, m["steel"])
    mesh("flat step hole", [(W + 0.003, y, z) for y, z in ((-7.26, 1.2), (-6.81, 1.2), (-6.81, 1.39), (-7.26, 1.39))], [(0, 1, 2, 3)], m["black"], 0)
    box("sill", (W, W + 0.05), (-7.3, -6.78), (1.175, 1.2), m["steel"], 0)
    turned("filler", (W - 0.01, -7.834, 1.36), (1, 0, 0), [(0, 0.1), (0.014, 0.1), (0.018, 0.09), (0.018, 0.075), (0.006, 0.07)], m["joint"])
    # Below the door: the ladder, and the box for sand before the wheels
    for y in (-7.24, -6.64):
        tube("ladder", [(1.28, y, LOW), (1.28, y, 0.42)], 0.018, m["bogie"])
    for z in (0.78, 0.43):
        box("ladder step", (1.12, 1.3), (-7.24, -6.64), (z, z + 0.025), m["buffer"], 0)
    plate("sand", [(-7.52, LOW), (-8.36, LOW), (-7.95, 0.58), (-7.52, 0.55)], (1.0, 1.32), m["bogie"])


def bogie(m, at):
    frame_mat, light = m["bogie"], m["buffer"]
    for y in (at - 1.4, at + 1.4):
        turned("wheel", (0.68, y, 0.625), (1, 0, 0), [(0, 0.655), (0.03, 0.625), (0.13, 0.62), (0.13, 0.54), (0.09, 0.52), (0.09, 0.2), (0.14, 0.17), (0.2, 0.17)], m["wheel"], 48)
        turned("axle box", (0.9, y, 0.625), (1, 0, 0), [(0, 0.17), (0.24, 0.17), (0.27, 0.14), (0.28, 0.0)], frame_mat, 24)
        for k in (-0.3, 0.3):
            turned("axle spring", (1.05, y + k, 0.6), (0, 0, 1), [(0, 0.075), (0.22, 0.075)], light, 16)
        plate("axle guide", [(y - 0.4, 0.6), (y + 0.4, 0.6), (y + 0.2, 0.42), (y - 0.2, 0.42)], (0.98, 1.1), frame_mat)
    longways = [(-1.85, 0.82), (1.85, 0.82), (1.85, 0.7), (0.95, 0.7), (0.65, 0.47), (-0.65, 0.47), (-0.95, 0.7), (-1.85, 0.7)]
    plate("bogie frame", [(at + y, z) for y, z in longways], (0.95, 1.09), frame_mat)
    for k in (-0.24, 0, 0.24):  # the three coil springs that carry the body
        turns = [(0.47 + 0.045 * i + d, r) for i in range(9) for d, r in ((0, 0.075), (0.008, 0.095), (0.024, 0.095), (0.032, 0.075))]
        turned("coil spring", (1.2, at + k, 0.0), (0, 0, 1), turns, light, 20)
    box("spring seat", (1.08, 1.32), (at - 0.38, at + 0.38), (0.4, 0.47), frame_mat)
    tube("damper", [(1.2, at + 0.45, 0.8), (1.2, at + 1.1, 0.8)], 0.045, light)


def side(m):
    start = list(bpy.context.collection.objects)
    cab_side(m)
    mirrored(start, (0, 1, 0))
    for y in (-2.8, 2.7):
        turned("filler", (W - 0.01, y, 1.345), (1, 0, 0), [(0, 0.1), (0.014, 0.1), (0.018, 0.09), (0.018, 0.075), (0.006, 0.07)], m["joint"])
    for name, z0, z1, mat in (("flat joint", 1.535, 1.553, "joint"), ("flat ledge", 1.083, 1.1, "light red")):
        mesh(name, [(W + 0.002, y, z) for y, z in ((-8.57, z0), (8.57, z0), (8.57, z1), (-8.57, z1))], [(0, 1, 2, 3)], m[mat], 0)
    for a, b in ((-6.13, -5.0), (-4.97, -3.86), (2.45, 3.62), (3.65, 4.84), (4.87, 6.1)):
        grille(a, b, m["grille"], m["rib"], 0.09)
    grille(-3.8, -2.48, m["grid"], m["grille"], 0.13)
    for t in (0.2, 0.34, 0.48, 0.62, 0.76):
        mesh("flat bar", [slope(y, t + d, 0.012) for y, d in ((-3.8, 0), (-2.48, 0), (-2.48, 0.05), (-3.8, 0.05))], [(0, 1, 2, 3)], m["grille"], 0)
    for y in (-5.1, 5.1):
        bogie(m, y)
    box("tank", (0, 1.05), (-2.0, 2.0), (0.34, LOW), m["bogie"], 0.04)
    for a, b in ((-2.95, -2.15), (2.15, 2.95)):
        box("locker", (0.7, 1.3), (a, b), (0.45, LOW), m["bogie"], 0.02)


# ---- The roof

def insulator(x, y, z, mat, high=0.26):
    rings = [(high * (i + d) / 4, r) for i in range(4) for d, r in ((0.1, 0.035), (0.2, 0.085), (0.45, 0.085), (0.6, 0.035))]
    turned("insulator", (x, y, z), (0, 0, 1), [(0, 0.06), (0.02, 0.06), *rings, (high, 0.03)], mat, 16)


def pantograph(m, at, s, base, knee, head):
    """`s`: -1 if its knee points to the front. The arm is hinged at `at`, on a frame `base` high; `knee` and `head` are the distance from there and the height."""
    mat = m["arm"]
    y = lambda d: at + s * d
    knee, head = (y(knee[0]), knee[1]), (y(head[0]), head[1])
    for x in (-0.55, 0.55):
        box("panto frame", (x - 0.035, x + 0.035), sorted((y(-1.0), y(1.5))), (base - 0.08, base), mat)
        for d in (-0.85, 1.35):
            foot = 3.9 + 0.16 * min(0, abs(CAB) - abs(y(d)))
            insulator(x, y(d), foot, m["insulator"], base - 0.08 - foot)
    for d in (-0.95, 0.0, 1.45):
        box("panto cross", (-0.58, 0.58), sorted((y(d - 0.04), y(d + 0.04))), (base - 0.08, base), mat)
    turned("panto shaft", (-0.3, y(0.0), base + 0.05), (1, 0, 0), [(0, 0.07), (0.6, 0.07)], mat, 16)
    tube("lower arm", [(0, y(0.0), base + 0.05), (0, *knee)], 0.05, mat)
    tube("guide", [(0.13, y(0.35), base), (0.1, knee[0] + s * 0.12, knee[1] - 0.05)], 0.018, mat)
    turned("knee", (-0.16, *knee), (1, 0, 0), [(0, 0.045), (0.32, 0.045)], mat, 16)
    for x in (-1, 1):
        tube("upper arm", [(0.12 * x, *knee), (0.42 * x, head[0], head[1] - 0.06)], 0.024, mat)
    turned("head shaft", (-0.5, head[0], head[1] - 0.06), (1, 0, 0), [(0, 0.02), (1.0, 0.02)], mat, 12)
    for d in (-0.17, 0.17):
        a = head[0] + d
        bow = [(-0.97, -0.34), (-0.9, -0.14), (-0.62, 0), (0.62, 0), (0.9, -0.14), (0.97, -0.34)]
        tube("strip", [(x, a, head[1] + z) for x, z in bow], 0.022, mat, 6)
        for x in (-0.42, 0.42):
            tube("head spring", [(x, head[0], head[1] - 0.06), (x, a, head[1])], 0.014, mat)


def roof_parts(m):
    pantograph(m, -6.05, -1, 4.02, (1.6, 4.08), (1.0, 4.2))
    pantograph(m, 5.6, 1, 4.2, (1.75, 5.02), (0.7, 6.15))
    for y in (-3.4, -2.3, -1.2, 0.0, 1.2, 2.3, 3.4):
        insulator(0.3, y, 3.92, m["insulator"], 0.22)
        insulator(-0.3, y, 3.92, m["insulator"], 0.22)
    for x in (-0.3, 0.3):
        tube("roof line", [(x, -3.9, 4.15), (x, 3.9, 4.15)], 0.016, m["arm"])
    box("breaker", (-0.22, 0.22), (-0.6, 0.6), (3.92, 4.08), m["arm"], 0.03)
    for s in (-1, 1):
        box("roof edge", sorted((s * (SHOULDER - 0.05), s * (SHOULDER + 0.012))), (CAB, -CAB), (RIDGE, RIDGE + 0.03), m["dark"], 0)


def build():
    c = frame.material
    m = {
        "red": c("orient red", "#b5282e", 0.3), "side": c("orient red side", "#9d2026", 0.7), "light red": c("light red", "#cf5c5e", 0.4), "joint": c("joint", "#5e1a1e", 0.6),
        "shine": c("shine", "#e8a6a5", 0.4),
        "white": c("white", "#eef2f4", 0.35), "bib": c("white field", "#d3dbe0", 0.45), "frame": c("window frame", "#c3c9ce", 0.35), "roof": c("roof", "#98a1ac", 0.5),
        "roof top": c("roof top", "#565b62", 0.6),
        "grille": c("grille", "#50555e", 0.6), "rib": c("rib", "#636973", 0.6), "grid": c("grid", "#23262b", 0.7), "steel": c("steel", "#b9bfc4", 0.3),
        "arm": c("arm", "#5d5e66", 0.5),
        "insulator": c("insulator", "#6b5a55", 0.4), "black": c("black", "#15181a", 0.6), "dark": c("dark", "#22262a", 0.5), "buffer": c("buffer", "#4d525c", 0.45),
        "hose": c("hose", "#2c3034", 0.6), "plough": c("plough", "#23272b", 0.5), "bogie": c("bogie", "#30363c", 0.6), "wheel": c("wheel", "#3a3d42", 0.5),
        "light": c("light", "#d3e2e2", 0.15, glow=0.25), "lens": c("lens", "#ffffff", 0.15, glow=0.5), "sky": c("sky", "#8b97a3", 0.2),
        "glass": frame.glass("panes", "#5b676d", "#3c454f", 2.65, 3.2), "side glass": frame.glass("side panes", "#7f8c98", "#66717c", 2.6, 3.2),
    }
    body(m["red"], m["side"], m["roof"], m["roof top"], m["black"])
    start = list(bpy.context.collection.objects)
    side(m)
    shine(m["shine"])
    mirrored(start, (1, 0, 0))
    face(m)
    beam(m)
    roof_parts(m)
    for s in (-1, 1):  # sign and number in the middle of the side
        frame.sign(0.2, m["white"], (s * W, 0, 2.25), (0, s, 0), (0, 0, 1))
        frame.writing("120 163-1", 0.17, m["white"], (s * W, 0, 1.72), (0, s, 0), (0, 0, 1))
        frame.writing("1", 0.17, m["white"], (s * W, -7.58, 1.42), (0, s, 0), (0, 0, 1))  # the number of the cab


# Places on the locomotive and where they are on the wall
POINTS = [
    ((-0.872, -9.06, 1.646), (-3.848, 2.460)), ((0.872, -9.06, 1.646), (-3.408, 2.442)), ((0, -9.0, 2.44), (-3.634, 2.666)),  # lamps
    ((0, None, 1.95), (-3.633, 2.538)), ((-1.08, None, 2.05), (-3.897, 2.564)), ((1.08, None, 2.05), (-3.340, 2.556)),  # lower edge of the white field
    ((-1.115, None, 2.61), (-3.856, 2.711)), ((1.115, None, 2.61), (-3.330, 2.710)), ((1.085, None, 3.36), (-3.281, 2.917)),  # corners of the windscreens
    ((-1.128, -8.93, 1.348), (-3.883, 2.383)), ((1.128, -8.93, 1.348), (-3.322, 2.351)), ((1.128, -8.80, 0.973), (-3.314, 2.255)),  # the opening for the buffer beam
    ((-0.875, None, 1.05), (-3.925, 2.289)), ((0.875, None, 1.05), (-3.478, 2.261)),  # buffers
    ((1.41, -8.15, 2.60), (-3.170, 2.706)), ((1.41, -7.57, 2.60), (-3.128, 2.706)), ((1.41, -7.57, 3.19), (-3.122, 2.844)),  # side window
    ((1.41, -7.44, 2.805), (-3.103, 2.742)), ((0.95, -6.23, 3.87), (-3.108, 2.945)), ((1.41, -6.23, 3.213), (-3.050, 2.828)),  # rail, end of the red roof
    ((1.41, -2.48, 3.25), (-2.897, 2.751)),  # end of the dark grille
    ((1.41, "far", 0.973), (-2.846, 2.424)), ((1.41, "far", 1.54), (-2.846, 2.485)), ((1.41, "far", 3.213), (-2.846, 2.731)),  # lower edge, joint, upper edge
]

if __name__ == "__main__":
    frame.main("class_120", build, POINTS)
