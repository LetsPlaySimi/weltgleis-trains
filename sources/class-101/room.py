"""The room around the desk: lining, doors, the small panels at both sides, the wall to the machine room, floor, ceiling and seats.

After [6] in measures.py, "DB AG 101 Führerstand.jpg", "DB AG 101 Seitenabfahreinrichtung.jpg" and "DB AG 101 Wisch-Wasch-Anlage innen.jpg" on
Wikimedia Commons. There is no free photo of the wall behind the driver: what is on it is known from the driver's manual of another simulator,
its measures and places are estimates, and so are the doors seen from inside, the ceiling and the second seat.
"""
import math
import numpy as np
from mathutils import Matrix
import body
from body import CROWN, EDGE, FACET, NET, RA, RB, SECTION, SPLIT, front, front_y, offset, panes, side_x
from kit import *
from measures import *

WALL, DARK = "cab_wall", "cab_dark"
_ez, _ey = [p[1] for p in EDGE], [p[0] for p in EDGE]


def wall_u(v, z):
    """Half the width of the room at a place: the sides, and in front of them the slanted cheeks."""
    y = -v
    e = float(np.interp(z, _ez, _ey))
    if y >= e:
        return side_x(y) - IN
    t = (e - y) / (e - front_y(min(z, SPLIT)) - CROWN)
    return side_x(e) + (FACET - side_x(e)) * t - IN * 1.2


front_inside = offset(front, -IN)


def cheek(right, v, z):
    """A flat place on the slanted wall, as one sees it who looks at it. `right`: that on the driver's right."""
    s = 1 if right else -1
    at = lambda a, b: P((s * wall_u(a, b), a), b)
    return Frame(at(v, z), (at(v - 0.05, z) - at(v + 0.05, z)) * s, at(v, z + 0.05) - at(v, z - 0.05))


# ---- Lining

def shell(k):
    m = k.base
    x = FACET - RA
    low = SILL - 0.030
    # Seen from inside, the outer skin has no back.
    m.surface(front_inside, [(-x, low), (x, low), (x, CEILING + 0.03), (-x, CEILING + 0.03)], WALL, holes=[inset(p, -0.004) for p in panes()], step=(0.25, 0.12), flip=True)
    t = Mesh()
    half(t)
    m.extend(t)
    m.extend(t, MIRROR_X)
    # The post between the windscreens
    zs = np.linspace(SILL - 0.02, 3.52, 9)
    line = [(-0.043, 0.0), (-0.043, 0.030), (-0.034, 0.044), (0.034, 0.044), (0.043, 0.030), (0.043, 0.0)]
    m.grid(np.array([[offset(front, -IN + 0.004 - d)(a, z) for a, d in line] for z in zs]), "cab_tube", flip=False)
    if newell(np.array(m.faces[-1][0]))[1] < 0:
        n = (len(zs) - 1) * (len(line) - 1)
        m.faces[-n:] = [(p[::-1], -q[::-1], *r) for p, q, *r in m.faces[-n:]]
    down = lambda a, b, h=0.0: V(a, b, CEILING - h)
    m.lathe([(0.050, 0), (0.050, 0.010), (0.044, 0.026), (0.026, 0.036), (0, 0.038)], "sw_white", down(0.0, -6.36), (0, 0, -1), 18, 40)
    # The floor gets narrower with the walls, or its corners would show outside.
    level(m, [(wall_u(-y, FLOOR), y) for y in (BACK, -7.0, -7.7, -8.30, -8.46)], FLOOR, "cab_floor", True, both=True)


def level(m, line, z, mat, up, both=False):
    """A level sheet from the middle (or from the other side) out to a line of points (x, y)."""
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        q = np.array([V(-x0 if both else 0, y0, z), V(x0, y0, z), V(x1, y1, z), V(-x1 if both else 0, y1, z)])
        m.add(q if (newell(q)[2] > 0) == up else q[::-1], mat)


def inner():
    """The slanted cheek and the slope of the roof, seen from inside."""
    Q = NET[:, [0, 2, 5, 6, 7, 10, 12]].copy()
    away = np.linspace(0, 1, Q.shape[1])[None, :, None]
    edge = np.array([front_inside(FACET - RA, min(p[2], CEILING + 0.03)) for p in Q[:, 0]]) - Q[:, 0]
    high = Q[:, 0, 2] > CEILING + 0.03
    edge[high] = V(-0.01, IN * 0.5, -IN)
    return Q + (1 - away) * edge[:, None] + away * V(-IN, IN * 0.6, -IN * 0.4)


INNER = inner()
LEAF = rounded(rect(DOOR[0] - 0.004, FLOOR + 0.020, DOOR[2] + 0.004, 3.250), [0.02, 0.02, 0.07, 0.07], 5)
PANE = rounded(inset(body.WINDOW_SIDE, 0.024), [0.010, 0.038, 0.055, 0.075], 4)
DEEP = 0.012


def wall(y, z, d=0.0):
    return V(side_x(y) - IN - d, y, z)


def half(h):
    """One side, that with x > 0."""
    h.grid(INNER, WALL)
    border = [(p[1], p[2]) for p in INNER[:, -1]]
    line = [(-8.40, FLOOR)] + [q for q in border if q[1] > FLOOR + 0.02 and q[0] < BACK - 0.05] + [(BACK, border[-1][1]), (BACK, FLOOR)]
    flat(h, wall, line, 0.0, WALL, [LEAF, PANE])
    leaf(h, wall, rect(-7.94, FLOOR, LEAF[0][0] - 0.03, FLOOR + 0.080), 0.008, DARK, 0.003)
    leaf(h, wall, rect(DOOR[2] + 0.03, FLOOR, BACK, FLOOR + 0.080), 0.008, DARK, 0.003)
    # Joints between the pieces of the lining, and their screws
    for y in (-7.055, -6.290):
        flat(h, wall, rect(y - 0.002, FLOOR, y + 0.002, 3.27), 0.0008, "sw_soft")
    for q in ((-7.60, 2.05), (-7.12, 2.05), (-7.12, 3.31 - 0.03), (-7.86, 2.58), (-7.12, 2.58), (-6.18, 1.80), (-6.18, 2.50), (-6.18, 3.20)):
        screw(h, wall, *q, 0.0075)
    window(h)
    door(h)
    ceiling(h)
    blind(h)
    # Heating below the window
    o = rect(-7.76, 1.74, -7.20, 1.98, 0.010, 3)
    leaf(h, wall, o, 0.030, "cab_holes", 0.006)
    for q in inset(rect(-7.76, 1.74, -7.20, 1.98), 0.020):
        screw(h, lambda a, b, d=0.0: wall(a, b, d + 0.030), *q, 0.006)


def window(h):
    """The seal of the side window, and the grip of the pane that slides."""
    band(h, wall, PANE, [(-0.024, 0.0), (-0.021, 0.006), (-0.012, 0.010), (-0.003, 0.008), (0.0, 0.0), (0.001, -IN + 0.012)], "sw_soft")
    leaf(h, lambda a, b, d=0.0: wall(a, b, d - 0.026), rect(-7.640, 2.78, -7.612, 2.96, 0.008, 3), 0.024, "sw_soft")
    # A bar to hold on to above it
    rail(h, wall(-7.42, 3.300 - 0.02), wall(-7.16, 3.300 - 0.02), (-1, 0, 0), 0.0105, "sw_black", 0.045)


def door(h):
    """The way out. It has no window; its handle turns the latch, and below it is the lock."""
    y0, y1, z1 = DOOR[0] - 0.004, DOOR[2] + 0.004, 3.250
    at = lambda y, z, d=0.0: wall(y, z, d - DEEP)
    flat(h, at, LEAF, 0.0, WALL)
    band(h, wall, LEAF, [(-0.014, 0.0), (-0.011, 0.006), (-0.002, 0.009), (0.007, 0.006), (0.011, -DEEP)], "sw_soft")
    # The plate on it, with its screws
    field = rounded([(y0 + 0.110, 1.76), (y1 - 0.060, 1.76), (y1 - 0.060, 3.14), (y0 + 0.110, 3.14)], 0.035, 5)
    band(h, at, field, [(0, 0), (0.002, 0.0040), (0.006, 0.0055), (0.012, 0.0055), (0.016, 0.0035)], WALL)
    for q in inset(rect(y0 + 0.110, 1.76, y1 - 0.060, 3.14), 0.034):
        screw(h, at, *q, 0.0075)
    handle(h, at, y0 + 0.055, 2.36)
    leaf(h, at, rect(y0 + 0.018, 2.60, y0 + 0.086, 2.69, 0.006, 2), 0.014, "sw_silver", 0.003)
    h.cyl(at(y0 + 0.052, 2.645, 0.014), at(y0 + 0.052, 2.645, 0.030), 0.011, "sw_gloss", 12)
    for z in (1.90, 2.45, 3.00):
        h.cyl(wall(y1 + 0.013, z - 0.050, 0.014), wall(y1 + 0.013, z + 0.050, 0.014), 0.011, "sw_silver", 10)
    # Bars to hold on to, on both sides of the way out
    rail(h, wall(y0 - 0.080, 1.98), wall(y0 - 0.080, 2.56), (-1, 0, 0), 0.0125, "sw_steel", 0.055)
    rail(h, wall(y1 + 0.110, 1.98), wall(y1 + 0.110, 3.02), (-1, 0, 0), 0.0125, "sw_steel", 0.055)
    floor = lambda y, x, d=0.0: V(x, y, FLOOR + d)
    q = [floor(y0, wall(y0, 0)[0] - 0.09, 0.003), floor(y1, wall(y1, 0)[0] - 0.09, 0.003), floor(y1, wall(y1, 0)[0] + DEEP, 0.003), floor(y0, wall(y0, 0)[0] + DEEP, 0.003)]
    h.add(q if newell(np.array(q))[2] > 0 else q[::-1], "cab_drops")


def ceiling_edge(z):
    """Where the lining is as high as the ceiling, from the rear to the front: points (x, y)."""
    out = []
    for row in INNER[::-1]:
        for p, q in zip(row, row[1:]):
            if p[2] > z >= q[2]:
                t = (p[2] - z) / (p[2] - q[2])
                out.append((p + (q - p) * t)[:2])
                break
    # The corner at the front is where the edge of the cheek gets that high.
    edge = INNER[:, 0]
    corner = next(p + (q - p) * (z - p[2]) / (q[2] - p[2]) for p, q in zip(edge, edge[1:]) if p[2] <= z < q[2])
    out = [p for p in out if corner[1] + 0.004 < p[1] < BACK - 0.02 and p[0] > corner[0]]
    return [(out[0][0], BACK), *out, tuple(corner[:2])]


def ceiling(h):
    level(h, ceiling_edge(CEILING), CEILING, WALL, False)
    # What faces away from the sun casts no shadow, so there is something above it that does.
    level(h, ceiling_edge(CEILING + 0.02), CEILING + 0.02, DARK, True)
    down = lambda a, b, d=0.0: V(a, b, CEILING - d)
    # Air comes through sheets with small holes; beside them is a lamp.
    for y0, y1 in ((-7.80, -7.12), (-7.08, -6.52)):
        o = rect(0.012, y0, 0.300, y1, 0.012, 3)
        leaf(h, down, o, 0.006, "cab_holes", 0.003)
        for q in inset(rect(0.012, y0, 0.300, y1), 0.020):
            screw(h, lambda a, b, d=0.0: down(a, b, d + 0.006), *q, 0.006)
    o = rect(0.42, -7.36, 0.62, -6.70, 0.02, 4)
    band(h, down, o, [(0, 0), (0, 0.012), (0.004, 0.016), (0.022, 0.016), (0.026, 0.010)], "sw_silver")
    flat(h, down, inset(o, 0.025), 0.0105, "sw_white")


def blind(h):
    """Of grey cloth, rolled up above the windscreen, with a bar and a hook at its lower end."""
    inn = lambda d: offset(front, -IN - d)
    a, b = inn(0.030)(0.060, 3.500), inn(0.030)(0.985, 3.500)
    h.cyl(a, b, 0.026, "sw_blind", 12)
    for c in (a, b):
        h.lathe([(0.032, -0.007), (0.032, 0.007), (0, 0.007)], "sw_soft", c, b - a, 12)
    p = [inn(0.050)(0.066, 3.490), inn(0.050)(0.979, 3.490), inn(0.036)(0.979, 3.425), inn(0.036)(0.066, 3.425)]
    h.add(p, "sw_blind")
    h.add(p[::-1], "sw_blind")
    h.cyl(p[3], p[2], 0.007, "sw_blind", 8)
    c = (p[2] + p[3]) / 2
    h.box(c - V(0.030, 0.012, 0.012), c + V(0.030, 0.012, 0.006), "sw_steel")
    for s in (-0.014, 0.014):
        h.tube([c + V(s, 0.012, -0.010), c + V(s, 0.014, -0.030), c + V(s, 0.024, -0.036), c + V(s, 0.030, -0.028)], 0.0022, "sw_steel", 6)


# ---- At the slanted walls

def side_panel(k, name, right):
    """For driving while one looks out of the window. The same at both sides."""
    f = cheek(right, 8.010, 2.880)
    m = k.base
    s = 1 if right else -1
    at = lambda a, b, h=0.0: f(a, b, h)
    # The moulded box, thicker towards the windscreen
    o = rounded(rect(-0.072, -0.172, 0.072, 0.172), 0.012, 4)
    rows = [inset(o, d) for d in (-0.010, 0.0, 0.002, 0.007)]
    height = lambda a, h: h * (1.0 - 0.30 * s * a / 0.072)
    P_ = np.array([[at(*row[i], height(row[i][0], h)) for row, h in zip(rows, (0.0, 0.020, 0.026, 0.028))] for i in range(len(o))])
    m.grid(P_, WALL, closed_u=True, flip=np.cross(P_[1][1] - P_[0][1], P_[0][2] - P_[0][1]) @ (at(*o[0]) - at(0, 0)) < 0)
    c = [at(a, 0, height(a, 0.028)) for a in (-0.06, 0.06)]
    top = Frame((c[0] + c[1]) / 2, c[1] - c[0], f.up)
    flat(m, lambda a, b, h=0.0: top(a, b, h), rows[-1], 0.0, WALL)
    g = Frame(top.o, top.right, top.up, k.region(0.076, 0.276, -0.038, -0.138, 1.6, 1.5))
    k.slab(m, g, rect(-0.0375, -0.1375, 0.0375, 0.1375), 0.0, 0.003, "plate", layer=0)
    for a in (-1, 1):
        for b in (-1, 0, 1):
            screw(m, lambda x, y, h=0.0: top(x, y, h), a * 0.0485, b * 0.150 if b else 0.0, 0.0066)
    g = Frame(g(0, 0, 0.003), g.right, g.up, g.view)
    q = g.view
    for a in (-1, 1):
        for b in (-1, 0, 1):
            q.screw(a * 0.030, b * 0.128)
    # A ball that is pressed down: watchful; to the other side: order
    q.box(-0.020, 0.092, 0.0150, 0.0400, (0.45, 0.43, 0.38))
    q.box(-0.020, 0.092, 0.0125, 0.0375, (0.02, 0.02, 0.02))
    p = k.part(f"switch_watchful_{name}", g.stand(-0.020, 0.092))
    p.tube([g(-0.020, 0.092, 0.0005), g(-0.020, 0.092, 0.012), g(-0.012, 0.092, 0.020), g(0.004, 0.092, 0.024)], 0.0040, "sw_black", 8, caps=False)
    ball(p, g(0.014, 0.092, 0.026), 0.0145, g.right, "sw_gloss", 14)
    for u, words in ((-0.0185, ("LZB/Indusi", "Wachsam")), (0.0185, ("LZB/Indusi", "Befehl"))):
        for j, word in enumerate(words):
            q.text(word, u, 0.0560 - 0.0080 * j, 0.0060)
    q.text("Frei", 0, 0.0205, 0.0070)
    m.lathe([(0.0175, 0), (0.0170, 0.004), (0.0130, 0.0045), (0.0125, 0.001)], "sw_gloss", g(0, -0.004), g.out, 18, 40)
    k.part(f"button_free_{name}", g.stand(0, -0.004)).lathe([(0.0120, 0.0005), (0.0120, 0.0045), (0.0105, 0.0055), (0, 0.0058)], "sw_soft", g(0, -0.004), g.out, 16, 45)
    # The lever for driving: its foot points at the signs
    u, v = 0.0, -0.077
    m.lathe([(0.0220, 0), (0.0220, 0.0012), (0.0195, 0.0014), (0.0, 0.0014)], "sw_ring", g(u, v), g.out, 22, 30)
    p = k.part(f"lever_shunt_{name}", g.stand(u, v))
    p.lathe([(0.0190, 0.0014), (0.0190, 0.0130), (0.0170, 0.0160), (0.0, 0.0165)], "sw_gloss", g(u, v), g.out, 18, 45)
    screw(p, lambda a, b, h=0.0: g(u + a, v + b, h + 0.0165), 0, -0.004, 0.0042)
    p.tube([g(u, v, 0.012), g(u, v + 0.018, 0.020), g(u, v + 0.040, 0.030), g(u, v + 0.050, 0.034)], [0.0115, 0.0085, 0.0068, 0.0065], "sw_gloss", 10, caps=False)
    ball(p, g(u, v + 0.058, 0.038), 0.0135, g.up, "sw_gloss", 14)
    q.text("Fahrschalter", 0.0, -0.0385, 0.0052)
    q.text("SB", 0.0290, -0.0560, 0.0066)
    q.disc(0.0215, -0.0580, 0.0014)
    for a, word, dy in ((-28, "Auf", 0.0), (0, "Fahrt", -0.003), (28, "Ab", 0.0)):
        t = math.radians(a)
        q.disc(u + 0.0265 * math.sin(t), v - 0.0265 * math.cos(t), 0.0014)
        q.text(word, u + 0.0400 * math.sin(t) * 1.15, v - 0.0400 * math.cos(t) + dy, 0.0064)


def reading_lamp(k, right):
    """A small lamp on a bent neck."""
    f = cheek(right, 8.300, 2.830)
    s = -1 if right else 1  # towards the windscreen
    m = k.base
    at = lambda a, b, h=0.0: f(a, b, h)
    m.lathe([(0.032, 0), (0.032, 0.006), (0.028, 0.009), (0.016, 0.010), (0.014, 0.022), (0, 0.022)], "sw_soft", f(0, 0), f.out, 18, 40)
    for a in (90, 210, 330):
        screw(m, lambda x, y, h=0.0: at(x, y, h + 0.009), 0.024 * math.cos(math.radians(a)), 0.024 * math.sin(math.radians(a)), 0.0035)
    path = spline([at(0, 0, 0.018), at(s * 0.030, 0.000, 0.042), at(s * 0.090, 0.024, 0.066), at(s * 0.118, 0.090, 0.075), at(s * 0.092, 0.150, 0.068), at(s * 0.035, 0.162, 0.056), at(-s * 0.010, 0.135, 0.050)])
    pts = [path(t) for t in np.linspace(0, 1, 34)]
    m.tube(pts, [0.0068 if i % 2 else 0.0060 for i in range(34)], "sw_soft", 8, caps=False)
    a, b = at(-s * 0.010, 0.135, 0.050), at(-s * 0.085, 0.020, 0.050)
    m.cyl(a, b, 0.0135, "sw_soft", 14)
    e = unit(b - a)
    name = "right" if right else "left"
    c = a + e * 0.112 + f.out * 0.0125
    matrix = Frame._matrix(-f.right, -f.up, f.out, c)
    k.part(f"button_reading_{name}", matrix).lathe([(0.0060, 0), (0.0058, 0.004), (0, 0.005)], "sw_red", c, f.out, 12, 45)


# ---- The wall behind the driver

def rear(k):
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    arch = [(p[0] + 0.01, p[2] + 0.01) for p in INNER[-1]]
    cut = sorted((z, x) for x, z in arch)
    right = [(x, z) for x, z in arch if z < CEILING] + [(float(np.interp(CEILING + 0.01, [q[0] for q in cut], [q[1] for q in cut])), CEILING + 0.01)]
    line = [(-1.44, FLOOR), (1.44, FLOOR)] + sorted([(x, z) for x, z in right], key=lambda q: q[1])
    line += [(-x, z) for x, z in line[2:]][::-1]
    flat(m, at, line, 0.0, WALL)
    for x0, x1 in ((-1.42, -0.37), (0.37, 1.42)):
        leaf(m, at, rect(x0, FLOOR, x1, FLOOR + 0.080), 0.008, DARK, 0.003)
    machine_door(k, at)
    for box_ in ((-1.33, -0.42, 1.74, 2.02), (-1.33, -0.42, 2.98, 3.30), (0.42, 0.875, 1.74, 3.30), (0.905, 1.33, 2.36, 3.30)):
        cupboard(m, at, *box_, slots=box_[0] == 0.42)
    extinguisher(m, 1.13, BACK - 0.095)
    for x in (0.98, 1.13, 1.28):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 2.98, 0.014), (0, -1, 0), 12)
        m.tube([at(x, 2.98, 0.016), at(x, 2.975, 0.043), at(x, 2.980, 0.060), at(x, 3.005, 0.068)], 0.006, "sw_steel", 8)
    service_panel(k)


def cupboard(m, at, x0, x1, z0, z1, slots=False):
    o = rect(x0, z0, x1, z1, 0.010, 3)
    band(m, at, inset(o, -0.005), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
    leaf(m, at, o, 0.014, WALL, 0.005)
    top = lambda x, z, d=0.0: at(x, z, d + 0.014)
    for q in inset(rect(x0, z0, x1, z1), 0.026):
        screw(m, top, *q, 0.0070)
    for z in (z0 + (z1 - z0) * 0.25, z0 + (z1 - z0) * 0.75):
        # Closed with a square key
        m.lathe([(0.0145, 0), (0.0140, 0.003), (0.0095, 0.0035), (0.0095, 0.001), (0, 0.001)], "sw_steel", top(x0 + 0.034, z), (0, -1, 0), 14, 40)
        block(m, lambda a, b, d: top(x0 + 0.034 + a, z + b, 0.001 + d), (-0.0035, -0.0035, 0), (0.0035, 0.0035, 0.004), "sw_steel")
    if slots:
        for i in range(16):
            a, b, z = x0 + 0.075, x1 - 0.075, z0 + 0.10 + 0.020 * i
            flat(m, top, [(a, z), (b, z), (b, z + 0.008), (a, z + 0.008)], 0.0008, "sw_dark")
            q = [top(a, z + 0.0140, 0.0002), top(a, z + 0.0060, 0.006), top(b, z + 0.0060, 0.006), top(b, z + 0.0140, 0.0002)]
            m.add(q if newell(np.array(q))[1] < 0 else q[::-1], WALL)


def machine_door(k, at):
    """In the middle, because the way through the machine room is there. It has a hole to look through."""
    m = k.base
    o = rounded(rect(-0.315, FLOOR + 0.050, 0.315, 3.48), 0.07, 6)
    band(m, at, inset(o, -0.022), [(0, 0), (0.002, 0.008), (0.011, 0.012), (0.020, 0.008), (0.026, 0.001)], "sw_soft")
    leaf(m, at, inset(o, 0.003), 0.018, WALL, 0.006)
    top = lambda x, z, d=0.0: at(x, z, d + 0.018)
    for z in (1.78, 2.20, 2.62, 3.04, 3.40):
        for x in (-0.272, 0.272):
            screw(m, top, x, z, 0.0075)
    m.lathe([(0.026, 0), (0.025, 0.006), (0.018, 0.008), (0.016, 0.003), (0, 0.003)], "sw_steel", top(0, 3.02), (0, -1, 0), 18, 40)
    m.lathe([(0.0155, 0.0035), (0, 0.0040)], "sw_gloss", top(0, 3.02), (0, -1, 0), 16)
    handle(m, lambda a, b, h=0.0: top(-0.265 + 0.055 - a, b, h), 0.0, 2.45)
    for z in (1.95, 2.55, 3.20):
        m.cyl(at(0.338, z - 0.06, 0.016), at(0.338, z + 0.06, 0.016), 0.012, "sw_silver", 12)
    # High voltage behind it, and that it is a way out
    r = k.region(0.20, 0.30, 0, 0, 0.7, 1.7)
    f = Frame(top(-0.10, 2.66), (1, 0, 0), (0, 0, 1), r)
    ink = COLOURS["dark"]
    for size, colour in ((0.076, ink), (0.062, (0.98, 0.76, 0.02))):
        r.fill([(0.10 + size * math.cos(t), 0.215 + size * math.sin(t)) for t in np.radians((90, 210, 330))], colour)
    r.fill([(0.104, 0.252), (0.088, 0.212), (0.099, 0.212)], ink)
    r.fill([(0.099, 0.218), (0.112, 0.218), (0.096, 0.188)], ink)
    k.plate(m, f, rounded([(0.10 + 0.076 * math.cos(t), 0.215 + 0.076 * math.sin(t)) for t in np.radians((90, 210, 330))], 0.006, 3), 0.0010)
    green = (0.02, 0.45, 0.25)
    r.box(0.10, 0.075, 0.19, 0.10, green)
    r.box(0.045, 0.075, 0.040, 0.078)
    r.box(0.053, 0.072, 0.026, 0.066, green)
    r.arrow(0.128, 0.075, 180, 0.080, 0.012, WHITE, 0.028)
    k.plate(m, f, rect(0.008, 0.028, 0.192, 0.122, 0.004, 2), 0.0010)


def extinguisher(m, x, y):
    z = FLOOR + 0.06
    m.lathe([(0.0, 0.0), (0.060, 0.0), (0.070, 0.012), (0.071, 0.02), (0.071, 0.40), (0.066, 0.435), (0.048, 0.465), (0.022, 0.480), (0.022, 0.500), (0.0, 0.500)], "sw_red", (x, y, z), (0, 0, 1), 20, 50)
    m.lathe([(0.0715, 0.14), (0.0718, 0.145), (0.0718, 0.30), (0.0715, 0.305)], "sw_white", (x, y, z), (0, 0, 1), 20)
    m.box((x - 0.016, y - 0.016, z + 0.495), (x + 0.016, y + 0.016, z + 0.535), "sw_steel")
    m.box((x - 0.011, y - 0.10, z + 0.535), (x + 0.011, y + 0.02, z + 0.545), "sw_black")
    m.tube([(x, y - 0.012, z + 0.520), (x + 0.05, y - 0.03, z + 0.52), (x + 0.088, y - 0.03, z + 0.45), (x + 0.086, y - 0.03, z + 0.30), (x + 0.082, y - 0.03, z + 0.18)], 0.009, "sw_soft", 8)
    for h in (0.10, 0.36):
        m.lathe([(0.0735, h), (0.0745, h + 0.002), (0.0745, h + 0.023), (0.0735, h + 0.025)], "sw_soft", (x, y, z), (0, 0, 1), 20)
        m.box((x - 0.03, y + 0.06, z + h), (x + 0.03, y + 0.095, z + h + 0.025), "sw_soft")


# Name of the part, its signs from the left to the right, and what is written below it
SERVICE = [[("switch_multiple", ("ZWS", "n", "ZMS", "ZDS"), "Zugsteuerung"), ("switch_door_control", ("0", "TAV", "TB0"), "Türsteuerung"), ("switch_signal_lamps", ("aus", "Zs", "Sl"), "Signallicht")],
           [("switch_lzb", ("aus", "ein"), "LZB"), ("switch_battery", ("aus", "ein", "Schl."), "Batterie"), ("switch_pantograph_choice", ("1", "Auto", "2", "1+2"), "Stromabn."), ("switch_brake_mode", ("G", "P", "R"), "Bremsart")]]


def service_panel(k):
    """The black panel in a hollow of the wall behind the driver: battery, train protection, kind of brake, parking brake."""
    m = k.base
    w, h = 0.60, 0.72
    f = Frame((-1.01, BACK, 2.50), (1, 0, 0), (0, 0, 1), k.region(w, h, -w / 2, -h / 2, 0.72, 1.7))
    q = f.view
    at = lambda a, b, d=0.0: f(a, b, d)
    outline = rounded(rect(-w / 2, -h / 2, w / 2, h / 2), 0.012, 3)
    k.slab(m, f, outline, 0.0, 0.004, "plate", layer=0)
    band(m, at, inset(outline, -0.030), [(0, 0), (0.002, 0.018), (0.010, 0.022), (0.022, 0.022), (0.030, 0.0045)], WALL)
    f = Frame(f(0, 0, 0.004), f.right, f.up, q)
    for a in (-1, 1):
        for b in (-1, 0, 1):
            screw(m, lambda x, y, d=0.0: f(x, y, d), a * (w / 2 - 0.016), b * (h / 2 - 0.016), 0.0060)
    # The battery
    from cab import CREAM, dial, mark, needle, polar
    c = dial(k, f, -0.215, 0.255, 0.048)
    for i in range(0, 151, 10):
        a = -45 + 90 * i / 150
        c.stroke([polar(0.030 if i % 50 else 0.027, a), polar(0.0345, a)], 0.0009, CREAM)
    for i in (0, 50, 100, 150):
        c.text(str(i), *polar(0.0195, -45 + 90 * i / 150), 0.0066, CREAM)
    c.text("V", 0, -0.012, 0.0100, CREAM)
    needle(k, f, -0.215, 0.255, "needle_battery", 0.0330, "ring", 0.0045, 0.0014)
    q.text("Batterie", -0.215, 0.190, 0.0100)
    for row, line in enumerate(SERVICE):
        v = 0.255 - 0.160 * row
        for i, (name, signs, title) in enumerate(line):
            u = (-0.075 if row == 0 else -0.215) + 0.143 * i
            cam_(k, f, u, v, name)
            for j, s in enumerate(signs):
                a = (j - (len(signs) - 1) / 2) * 45
                p = polar(0.0460, a)
                q.text(s, u + p[0], v + p[1] - 0.003, 0.0085)
            q.text(title, u, v - 0.050, 0.0100)
    # Buttons: the brake of the springs, and tests
    q.stroke([(-0.27, 0.010), (0.27, 0.010)], 0.0010)
    buttons = [("button_parking_on", "yellow", "Federspeicher|anlegen", "lamp_parking"), ("button_parking_off", "green", "Federspeicher|lösen", None), ("button_battery_test", "white", "Batterie|prüfen", None), ("button_lamp_test_rear", "white", "Lampen|prüfen", None)]
    for i, (name, colour, title, lamp) in enumerate(buttons):
        u, v = -0.215 + 0.143 * i, -0.055
        button(k, f, u, v, name, colour, r=0.0145, lamp=lamp)
        for j, word in enumerate(title.split("|")):
            q.text(word, u, v - 0.036 - 0.0125 * j, 0.0095)
    for i, (name, signs, title) in enumerate((("switch_ep_brake", ("aus", "ein"), "NBÜ / ep"), ("switch_el_pn", ("el", "pn"), "el / pn"), ("switch_computer", ("1", "2"), "ZSG"), ("switch_machine_light", ("aus", "ein"), "Licht Masch."))):
        u, v = -0.215 + 0.143 * i, -0.205
        cam_(k, f, u, v, name)
        for j, s in enumerate(signs):
            p = polar(0.0440, (j - 0.5) * 60)
            q.text(s, u + p[0], v + p[1] - 0.003, 0.0085)
        q.text(title, u, v - 0.050, 0.0100)
    # Which circuit the wipers use, with its lamps
    q.stroke([(-0.27, -0.275), (0.27, -0.275)], 0.0010)
    cam_(k, f, -0.215, -0.315, "switch_wiper_circuit")
    q.text("Wischer", -0.140, -0.319, 0.0100)
    for i in range(6):
        m.lathe([(0.0075, 0), (0.0070, 0.004), (0.0045, 0.006), (0, 0.0065)], "sw_grey", f(-0.050 + 0.040 * i, -0.312), f.out, 10, 45)
        q.text(str(i + 1), -0.050 + 0.040 * i, -0.334, 0.0085)


def cam_(k, f, u, v, name):
    from cab import cam
    cam(k, f, u, v, name, 0.046)


# ---- Seats

def seat(m, x, y, turn=0.0):
    """On a sprung foot, looking towards -Y: blue cloth in a black shell, with black rests for head and arms."""
    s = Mesh()
    up = lambda a, b, h: V(a, b, h)
    leaf(s, up, rect(-0.17, -0.17, 0.17, 0.17, 0.01, 2), 0.012, "sw_black", 0.003)
    for a in (-0.135, 0.135):
        for b in (-0.135, 0.135):
            bolt(s, lambda u, v, h=0.0: V(u, v, 0.012 + h), a, b, 0.012)
    s.cyl((0, 0, 0.012), (0, 0, 0.18), 0.055, "sw_silver", 18, caps=False)
    s.lathe([(0.085, 0.012), (0.080, 0.030), (0.056, 0.040)], "sw_black", (0, 0, 0), (0, 0, 1), 18, 40)
    folds, profile = 5, [(0.0, 0.175)]
    for i in range(folds):
        z = 0.175 + 0.022 * i
        profile += [(0.028, z + 0.002), (0.0, z + 0.011), (0.028, z + 0.020)]
    o = rounded(rect(-0.20, -0.20, 0.20, 0.20), 0.05, 3)
    rows = [inset(o, d) for d, _ in profile]
    s.grid(np.array([[up(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(o))]), "sw_soft", closed_u=True)
    flat(s, lambda a, b, h=0.0: V(a, b, -h), o, -0.175, "sw_black")
    s.box((-0.205, -0.215, 0.285), (0.205, 0.205, 0.330), "sw_black", 0.012)
    for a, b in ((-1, -0.10), (1, 0.02)):
        s.tube([(a * 0.19, b, 0.30), (a * 0.25, b, 0.30), (a * 0.265, b - 0.02, 0.295), (a * 0.265, b - 0.10, 0.285)], 0.007, "sw_black", 8)
    cushion = rounded([(-0.250, -0.27), (0.250, -0.27), (0.235, 0.22), (-0.235, 0.22)], [0.10, 0.10, 0.05, 0.05], 6)
    # Its front bends down, and its sides are higher than the middle.
    dish = lambda a, b, h: V(a, b, 0.330 + h + (0.020 * smooth(0.08, 0.22, abs(a)) - 0.022 * smooth(-0.13, -0.27, b)) * smooth(0.05, 0.12, h))
    pillow(s, dish, cushion, soft(0.120))
    lean = unit(V(0, 0.20, 1))
    side = np.cross(V(1, 0, 0), lean)
    o = V(0, 0.275, 0.415)
    back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b + side * (h + (0.026 * smooth(0.09, 0.21, abs(a)) + 0.016 * smooth(0.30, 0.05, b)) * smooth(0.05, 0.10, h))
    spine = rounded([(-0.205, 0.0), (0.205, 0.0), (0.240, 0.30), (0.215, 0.56), (0.13, 0.62), (-0.13, 0.62), (-0.215, 0.56), (-0.240, 0.30)], [0.06, 0.06, 0.12, 0.08, 0.05, 0.05, 0.08, 0.12], 4)
    pillow(s, back, spine, soft(0.095))
    shell_back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b - side * h
    pillow(s, shell_back, inset(spine, -0.010), [(0.90, -0.034), (0.985, -0.035), (1.0, -0.028), (1.0, 0.010), (0.96, 0.026), (0.85, 0.036), (0.4, 0.040)], "sw_black")
    # The head rest is a thick black roll on two rods.
    head = rounded(rect(-0.150, 0.0, 0.150, 0.170), 0.065, 6)
    top = o + lean * 0.715 + side * 0.030
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b + side * (h - 0.05 * (a / 0.15) ** 2 * -0.4), head, [(0.86, -0.045), (0.97, -0.030), (1.0, -0.005), (1.0, 0.020), (0.96, 0.040), (0.84, 0.052), (0.4, 0.056)], "sw_black")
    flat(s, lambda a, b, h=0.0: top + V(1, 0, 0) * a + lean * b - side * (0.045 + h), [tuple(np.array((0, 0.085)) + (np.array(q) - (0, 0.085)) * 0.86) for q in head], 0.0, "sw_black")
    for a in (-0.06, 0.06):
        s.cyl(o + V(a, 0, 0) + lean * 0.57 + side * 0.020, o + V(a, 0, 0) + lean * 0.74 + side * 0.020, 0.007, "sw_steel", 8, caps=False)
    for a in (-1, 1):
        arm = rounded(rect(-0.036, -0.20, 0.036, 0.16), 0.022, 4)
        pillow(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.030 + q, 0.590 + h - 0.06 * (q + 0.1)), arm, [(0.90, 0.0), (0.99, 0.006), (1.0, 0.040), (0.97, 0.058), (0.86, 0.066), (0.5, 0.068)], "sw_soft")
        flat(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.030 + q, 0.590 - h - 0.06 * (q + 0.1)), inset(arm, 0.003), 0.0, "sw_black")
        s.tube([(a * 0.225, 0.30, 0.52), (a * 0.275, 0.27, 0.53), (a * 0.290, 0.21, 0.56), (a * 0.292, 0.16, 0.583)], 0.013, "sw_black", 8)
        s.lathe([(0.026, 0), (0.026, 0.012), (0.020, 0.018), (0, 0.018)], "sw_black", (a * 0.245, 0.275, 0.52), (a, 0, 0), 12, 40)
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build(k):
    shell(k)
    rear(k)
    for name, right in (("right", True), ("left", False)):
        side_panel(k, name, right)
        reading_lamp(k, right)
    seat(k.base, EYE[0], -7.08)
    seat(k.base, 0.74, -7.02, 8)
