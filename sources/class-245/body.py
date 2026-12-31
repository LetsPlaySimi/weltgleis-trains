"""The body: front, slopes at the corners, sides and the roof of the cabs. One end is built (y < 0) and turned round for the other."""
import math
import numpy as np
from measures import *
from shapes import *

GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
SILVER, WHITE, SEAL = (0.42, 0.43, 0.45, 0.5), (0.62, 0.62, 0.60), (0.55, 0.53, 0.44)
YELLOW = (0.70, 0.40, 0.01)
U = "underframe"
ROUND = 0.05  # of the edge between front and slope

# ---- The front and the roof of the cab are one surface: s runs up along the middle line, x to the side.

_mid = spline(PROFILE)
_mt = np.linspace(0, 1, 900)
_mp = np.array([_mid(t) for t in _mt])
_ml = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_mp, axis=0), axis=1))])
S_END = float(_ml[-1])


def s_of(z):
    """How far up a height on the front is."""
    return float(np.interp(z, _mp[:700, 1], _ml[:700])) if z < 3.735 else float(np.interp(-7.96, _mp[:, 0], _ml))


def s_at(y):
    """The same for a place on the roof."""
    return float(np.interp(y, _mp[:, 0], _ml))


S_CREASE, S_ROOF = s_of(CREASE), s_at(-7.96)


def middle(s):
    t = np.interp(s, _ml, _mt)
    return _mid(t)


def mask(s):
    """Half of the width of the front between the corners."""
    return float(np.interp(s, [0, S_ROOF], [MASK_LOW, MASK_HIGH]))


def face(x, s):
    y, z = middle(s)
    k = (x / 1.15) ** 2
    front = 1 - smooth(s_of(3.2), S_ROOF, s)
    return V(x, y + 0.035 * k * front, z - 0.014 * k * (1 - front))


def offset(f, d):
    """The same surface, d further out."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def width(y):
    """Half of the width of the body."""
    return SIDE - TAPER * max(0.0, abs(y) + CAB_END)


def wall(y, z):
    return V(width(y), y, z)


def out(d):
    return lambda y, z: V(width(y) + d, y, z)


# The line where slope and side meet, and which places on it and on the front belong together, both as lengths [2]
_eg = spline(EDGE)
_ep = np.array([_eg(t) for t in np.linspace(0, 1, 700)])
_el = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_ep, axis=0), axis=1))])


def _edge_at(y):
    return float(np.interp(y, _ep[:, 0], _el))


_pairs = [(0.0, 0.0), (S_CREASE, _edge_at(-8.511)), (s_of(2.517), _edge_at(-8.299)), (s_of(3.55), _edge_at(-7.880)), (S_ROOF, _edge_at(-7.745)), (S_END, _el[-1])]


def edge(s):
    e = np.interp(s, *zip(*_pairs))
    y, z = np.interp(e, _el, _ep[:, 0]), np.interp(e, _el, _ep[:, 1])
    return V(width(y), y, z)


_dense = lambda a, b, n: list(np.linspace(a, b, n + 1)[:-1])
ALONG = _dense(0, s_of(1.75), 2) + _dense(s_of(1.75), s_of(2.05), 5) + _dense(s_of(2.05), s_of(3.3), 8) + _dense(s_of(3.3), s_at(-7.7), 14) + _dense(s_at(-7.7), S_END, 2) + [S_END]


def across(s):
    """The slope at one place, from the front to the side: round, then flat."""
    m = mask(s)
    a, c, b = face(m - ROUND, s), face(m, s), edge(s)
    d = unit(b - c)
    e = c + d * ROUND * 1.1
    pts = [(1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * e for t in np.linspace(0, 1, 7)]
    return pts + [e + (b - e) * 0.5, b]


SLOPE = np.array([across(s) for s in ALONG])


def on_slope(s, k, d=0.0):
    """A place on the slope: k from 0 at the front to 1 at the side, d in front of it."""
    m = mask(s)
    f = lambda q, w: face(mask(q), q) + (edge(q) - face(mask(q), q)) * w
    e = 1e-3
    n = unit(np.cross(f(s, k + e) - f(s, k - e), f(s + e, k) - f(s - e, k)))
    return f(s, k) + n * d


def both(m, build):
    """What `build` makes for the side x > 0, and the same mirrored."""
    a = Mesh()
    build(a)
    m.extend(a)
    m.extend(a, MIRROR_X)


# ---- What is cut into the front, x and height. All from photos taken straight from the front [3]

LAMP = (0.555, 1.396, 1.120, 1.737)  # the plate with the lamps
FLAP = (1.120, 1.748, 2.212)  # half its width, lower and upper edge; in the middle it goes down between the lamps
GAP = 0.009
THIRD = (0.165, 2.265, 2.525)
BAND = (2.625, 3.665)  # the black glass
PANE = (0.040, 1.012, 2.672, 3.375)
SHOW = (0.555, 3.425, 3.590)  # where the train says where it goes
# The lights in it, from "BR 245 2219.jpg", which was taken straight from the front: half the width, lower and upper edge.
# Measured against the windscreen; along the glass that is 1.10 m x 0.14 m.
LIGHTS = (0.552, 3.461, 3.575)


def q(x, z):
    return x, s_of(z)


def outline(s0, s1, d=0.0, step=0.12):
    """The outline of the whole front between two heights."""
    n = max(1, math.ceil((s1 - s0) / step))
    ss = np.linspace(s0, s1, n + 1)
    w = lambda s: mask(s) - ROUND - d
    return [(-w(s0), s0)] + [(w(s), s) for s in ss] + [(-w(s), s) for s in ss[::-1]][:-1]


def front(m):
    lamps = [rounded([q(s * LAMP[0], LAMP[1]), q(s * LAMP[2], LAMP[1]), q(s * LAMP[2], LAMP[3]), q(s * LAMP[0], LAMP[3])], 0.012, 2) for s in (-1, 1)]
    x, z0, z1 = FLAP
    xi, zb = LAMP[0] - 0.022, 1.402
    flap = [q(-x, z0), q(-xi, z0), q(-xi, zb), q(xi, zb), q(xi, z0), q(x, z0), q(x, z1), q(-x, z1)]
    flap = rounded(flap, 0.010, 2)
    m.surface(face, outline(0, s_of(2.235)), "paint", holes=[flap, *lamps], step=(0.14, 0.06), isl="front")
    leaf = inset(flap, GAP)
    m.surface(face, leaf, "paint", step=(0.14, 0.06), isl="front")
    m.rim(face, leaf, "paint", 0.02, isl="front_edge")
    m.rim(face, flap, "rubber", 0.02, inward=True)
    # Dark ground of the gap
    m.surface(offset(face, -0.018), flap, "rubber", holes=[inset(flap, 0.03)], step=(0.3, 0.3))
    for s in (-1, 1):
        for zz in (1.985, 2.180, 1.78, 1.43):
            xx = {1.985: 1.090, 2.180: 0.70, 1.78: 0.65, 1.43: 0.40}[zz]
            screw(m, face, s * xx, s_of(zz))
        handle(m, face, q(s * 0.57, 1.775), q(s * 0.57, 1.920), 0.045)
        lamp_plate(m, s)
    upper_front(m)


def screw(m, f, x, s, r=0.0085, tint=SILVER):
    p, n = f(x, s), unit(offset(f, 1.0)(x, s) - f(x, s))
    m.lathe([(r, 0), (r * 0.9, 0.003), (r * 0.4, 0.003), (0, 0.0015)], U, p, n, 8, 60, tint=tint)


def handle(m, f, a, b, d, r=0.0095, mat="paint", isl="front", n=7):
    """A bent bar that stands out of a surface by d."""
    a, b = np.array(a), np.array(b)
    t = lambda k, h: offset(f, h)(*(a + (b - a) * k)) if h else f(*(a + (b - a) * k))
    k = min(0.25, 0.02 / max(np.linalg.norm(b - a), 1e-6))
    path = [t(0, 0), t(0, d * 0.7), t(k * 0.35, d * 0.93), t(k, d), t(0.5, d), t(1 - k, d), t(1 - k * 0.35, d * 0.93), t(1, d * 0.7), t(1, 0)]
    one = Mesh()
    one.tube(path, r, mat, n, caps=False)
    m.faces += [(p, w, a_, isl + "_bar" if mat == "paint" else None, c, uv) for p, w, a_, _, c, uv in one.faces]


def lamp_plate(m, s):
    """The two lamps of one side behind one glass, in a plate with screws. The front is upright here."""
    x0, z0, x1, z1 = LAMP
    f = offset(face, 0.006)
    edge_ = rounded([q(s * x0, z0), q(s * x1, z0), q(s * x1, z1), q(s * x0, z1)], 0.012, 2)
    plate = inset(edge_, 0.004)
    hole = rounded([q(s * (x0 + 0.045), z0 + 0.038), q(s * (x1 - 0.045), z0 + 0.038), q(s * (x1 - 0.045), z1 - 0.038), q(s * (x0 + 0.045), z1 - 0.038)], 0.022, 3)
    m.surface(f, plate, "paint", holes=[hole], step=(0.3, 0.3), isl="front")
    m.rim(f, plate, "paint", 0.02, isl="front_edge", inward=False)
    m.rim(face, edge_, "rubber", 0.02)
    for i in range(3):
        for zz in (z0 + 0.018, z1 - 0.018):
            screw(m, f, s * (x0 + 0.05 + (x1 - x0 - 0.10) * i / 2), s_of(zz))
    for xx in (x0 + 0.02, x1 - 0.02):
        for zz in (z0 + 0.12, z1 - 0.12):
            screw(m, f, s * xx, s_of(zz))
    # The black edge of the glass, the glass and the bowl
    inner = inset(hole, 0.010)
    m.rim(f, hole, "rubber", 0.008)
    m.surface(offset(face, 0.0), hole, "rubber", holes=[inner], step=(0.3, 0.3))
    m.surface(offset(face, 0.0), inner, "lamp_glass", step=(0.3, 0.3))
    yb = face(1.0, 0.1)[1] + 0.055
    ring = [face(*p) for p in ccw(inner)]
    foot = [V(p[0], yb, p[2]) for p in ring]
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        m.add([ring[j], ring[i], foot[i], foot[j]], U, tint=BLACK)
    fix_inward(m, n, V(s * (x0 + x1) / 2, yb - 0.03, (z0 + z1) / 2))
    zc = (z0 + z1) / 2
    a, b = s * 0.948, s * 0.722
    holes = [circle(a, zc, 0.098, 28), circle(b, zc, 0.098, 28)]
    pts, tris = triangulate([(p[0], p[2]) for p in foot], holes)
    for t in tris:
        m.add([V(pts[i][0], yb, pts[i][1]) for i in t], U, tint=GREY)
    frosted(m, V(a, yb, zc), 0.098)
    reflector(m, V(b, yb, zc), 0.098)


def fix_inward(m, n, middle_):
    """Turns the last n faces so that they look at a point."""
    for k in range(len(m.faces) - n, len(m.faces)):
        p, w, *rest = m.faces[k]
        if w[0] @ (middle_ - p.mean(0)) < 0:
            m.faces[k] = (p[::-1], -w[::-1], *rest)


def reflector(m, c, r):
    """The lamp for the full beam: a deep mirror with facets and a small bulb."""
    ax, h = V(0, -1, 0), 0.012
    m.lathe([(r + 0.007, 0), (r + 0.007, h), (r, h), (r - 0.003, h - 0.006)], "metal", c, ax, 28, 30)
    prof = [(r - 0.003, h - 0.006)] + [(r * k, -0.075 * (1 - k * k)) for k in (0.86, 0.68, 0.48, 0.26)]
    m.lathe(prof, "metal", c, ax, 18, 10)
    m.lathe([(r * 0.26, -0.070), (0.015, -0.055), (0.014, -0.020), (0.0, -0.014)], "light_head", c, ax, 12, 50)
    m.lathe([(0.021, -0.022), (0.021, -0.012), (0, -0.010)], U, c, ax, 12, 50, tint=SILVER)


def frosted(m, c, r):
    """The lamp for head and tail light: a lens like ice in front of a mirror, in a ring of chrome [3]"""
    ax, h = V(0, -1, 0), 0.014
    m.lathe([(r + 0.007, 0), (r + 0.007, h), (r, h), (r - 0.002, h - 0.008)], "metal", c, ax, 32, 30)
    # Small facets press the light apart.
    rings, n = 6, 22
    P = []
    for i in range(rings + 1):
        k = (1 - i / rings) * (r - 0.002)
        d = 0.006 + 0.020 * (1 - (k / r) ** 2)
        P.append([c + V(k * math.cos(t), -d - (0.0035 if (i + j) % 2 and 0 < i < rings else 0), k * math.sin(t)) for j, t in enumerate(np.arange(n) * 2 * math.pi / n)])
    for i in range(rings):
        for j in range(n):
            t = [P[i][j], P[i][(j + 1) % n], P[i + 1][(j + 1) % n], P[i + 1][j]]
            t = t[:3] if i == rings - 1 else t
            m.add(t if newell(np.array(t))[1] < 0 else t[::-1], "light_head")


def upper_front(m):
    """From the flap to the roof: third lamp, handles, windscreens."""
    a = s_of(2.235)
    w, z0, z1 = THIRD
    lamp = rounded([q(-w, z0), q(w, z0), q(w, z1), q(-w, z1)], 0.012, 2)
    b0, b1 = s_of(BAND[0]), s_of(BAND[1])
    e = lambda s: mask(s) - ROUND - 0.005
    ss = np.linspace(b0, b1, 9)
    band = [(-e(b0), b0)] + [(e(s), s) for s in ss] + [(-e(s), s) for s in ss[::-1]][:-1]
    band = rounded(band, [0.03 if i in (0, 1, 9, 10) else 0 for i in range(len(band))], 3)
    m.surface(face, outline(a, S_ROOF, step=0.07), "paint", holes=[lamp, band], step=(0.16, 0.07), isl="front")
    # The glass lies a little deeper than the paint
    g = offset(face, -0.004)
    panes_ = panes()
    show = rounded([q(-SHOW[0], SHOW[1]), q(SHOW[0], SHOW[1]), q(SHOW[0], SHOW[2]), q(-SHOW[0], SHOW[2])], 0.006, 1)
    m.surface(g, band, "screen_edge", holes=[*panes_, show], step=(0.2, 0.09))
    m.rim(face, band, "rubber", 0.005)
    for p in panes_:
        m.surface(offset(face, -0.006), p, "glass", step=(0.25, 0.10))
        m.rim(g, p, "rubber", 0.035)
    # A little larger than its frame, or light would come through between them. The sign covers the edge of the hole.
    d = 0.004
    behind = [q(-SHOW[0] - d, SHOW[1] - d), q(SHOW[0] + d, SHOW[1] - d), q(SHOW[0] + d, SHOW[2] + d), q(-SHOW[0] - d, SHOW[2] + d)]
    x, z0, z1 = LIGHTS[0] - 0.004, LIGHTS[1] + 0.004, LIGHTS[2] - 0.004
    m.surface(offset(face, -0.007), behind, "display", holes=[[q(-x, z0), q(x, z0), q(x, z1), q(-x, z1)]], step=(0.6, 0.3))
    # Light seals along the upright edges of the glass
    for s in (-1, 1):
        for x in (PANE[0] - 0.012, PANE[1] + 0.010):
            for k0, k1 in zip(np.linspace(PANE[2], PANE[3], 6), np.linspace(PANE[2], PANE[3], 6)[1:]):
                f = offset(face, -0.0025)
                lean = lambda z: x + (0.018 if x > 0.5 else 0) * (z - PANE[2]) / 0.7
                p = [f(s * lean(k0) - 0.006, s_of(k0)), f(s * lean(k0) + 0.006, s_of(k0)), f(s * lean(k1) + 0.006, s_of(k1)), f(s * lean(k1) - 0.006, s_of(k1))]
                m.add(p, U, tint=SEAL)
        # Warning signs in the upper corners
        c = s * 0.985
        f = offset(face, -0.0015)
        z = lambda h: s_of(3.485) + h
        m.add([f(c - 0.050, z(-0.030)), f(c + 0.050, z(-0.030)), f(c, z(0.055))], U, tint=BLACK)
        f = offset(face, 0.0)
        m.add([f(c - 0.044, z(-0.0265)), f(c + 0.044, z(-0.0265)), f(c, z(0.047))], U, tint=YELLOW)
        f = offset(face, 0.0012)
        m.add([f(c - 0.004, z(-0.018)), f(c + 0.008, z(0.000)), f(c + 0.001, z(0.002)), f(c + 0.006, z(0.026)), f(c - 0.008, z(0.004)), f(c, z(0.002))], U, tint=BLACK)
        # Bars below the windscreens
        handle(m, face, q(s * 0.72, 2.575), q(s * 0.98, 2.575), 0.055, 0.0105)
        handle(m, on_front_edge, (s, 2.09), (s, 2.355), 0.05, 0.0105)
    handle(m, face, q(-0.30, 2.590), q(0.30, 2.590), 0.055, 0.0105)
    third_lamp(m, lamp)
    both(m, front_details)


def sign(m):
    """The lights that say where the train goes. The picture comes from the game and covers all of it."""
    w, s0, s1 = LIGHTS[0], s_of(LIGHTS[1]), s_of(LIGHTS[2])
    f, e = offset(face, -0.0055), 1e-4
    normal = lambda x, s: unit(np.cross(face(x + e, s) - face(x - e, s), face(x, s + e) - face(x, s - e)))
    across_, up = 4, 3
    for i in range(across_):
        for j in range(up):
            uv = [(i / across_, j / up), ((i + 1) / across_, j / up), ((i + 1) / across_, (j + 1) / up), (i / across_, (j + 1) / up)]
            at = [((2 * u - 1) * w, s0 + (s1 - s0) * v) for u, v in uv]
            m.add([f(*a) for a in at], "sign", [normal(*a) for a in at], uv=uv)


def on_front_edge(s, z):
    """The round edge beside the flap, where the short handles are."""
    k = 1 if s > 0 else -1
    p = face(mask(s_of(z)) - ROUND * 0.75, s_of(z)) + V((s - k) * 0.01, 0, 0)
    return V(k * p[0], p[1], p[2])


def third_lamp(m, lamp):
    f = offset(face, 0.006)
    plate = inset(lamp, 0.004)
    hole = inset(lamp, 0.034)
    m.surface(f, plate, "paint", holes=[hole], step=(0.3, 0.3), isl="front")
    m.rim(f, plate, "paint", 0.02, isl="front_edge", inward=False)
    m.rim(face, lamp, "rubber", 0.02)
    for x in (-0.147, 0.147):
        for z in (THIRD[1] + 0.018, THIRD[2] - 0.018):
            screw(m, f, x, s_of(z))
    m.surface(f, hole, "lamp_glass", step=(0.3, 0.3))
    ring = [f(*p) for p in ccw(hole)]
    z0, z1 = min(p[2] for p in ring), max(p[2] for p in ring)
    yb = max(p[1] for p in ring) + 0.012
    foot = [V(p[0], yb, p[2]) for p in ring]
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        m.add([ring[i], ring[j], foot[j], foot[i]], U, tint=BLACK)
    c = V(0, yb, (z0 + z1) / 2)
    fix_inward(m, n, c + V(0, -0.02, 0))
    pts, tris = triangulate([(p[0], p[2]) for p in foot], [circle(0, c[2], 0.088, 28)])
    for t in tris:
        m.add([V(pts[i][0], yb, pts[i][1]) for i in t], U, tint=GREY)
    frosted(m, c, 0.088)


def panes():
    x0, x1, z0, z1 = PANE
    a = rounded([q(x0, z0), q(x1, z0), q(x1 + 0.018, z1), q(x0, z1)], 0.02, 2)
    return [a, [(-x, s) for x, s in a[::-1]]]


def front_details(m):
    """x > 0: holder of the tail signal, wiper."""
    f = lambda x, z, d=0.0: offset(face, d)(x, s_of(z))
    p = f(0.285, 2.425)
    n = unit(f(0.285, 2.425, 1.0) - p)
    m.box(p + V(-0.034, -0.052, -0.052), p + V(0.034, 0.03, 0.058), U, 0.010, tint=(0.50, 0.50, 0.48))
    m.box(p + V(-0.024, -0.062, -0.040), p + V(0.024, -0.050, 0.030), U, 0.008, tint=(0.35, 0.35, 0.34))
    m.cyl(p + V(-0.036, -0.03, 0.055), p + V(0.036, -0.03, 0.055), 0.010, U, 8, tint=SILVER)
    # Plate below the wiper with its screws, and the nozzle
    line = [q(0.40, 2.36), q(0.86, 2.36), q(0.86, 2.535), q(0.40, 2.535)]
    for x, z in ((0.42, 2.375), (0.84, 2.375), (0.84, 2.52), (0.63, 2.375)):
        screw(m, face, x, s_of(z), 0.007)
    m.cyl(f(0.74, 2.50), f(0.74, 2.50, 0.05), 0.010, "rubber", 8)
    # Wiper: two arms side by side from the pivots to the blade that stands upright beside the middle post
    ends = []
    for d in (0.0, 0.075):
        a = f(0.535 + d, 2.495)
        m.cyl(a, f(0.535 + d, 2.495, 0.040), 0.022, "rubber", 10, bevel=0.007)
        a = f(0.535 + d, 2.495, 0.045)
        b = f(0.115 + d * 0.45, 3.02 + d * 0.3, 0.055)
        k = a + (b - a) * 0.22
        m.cyl(a, k, 0.013, "rubber", 7)
        m.cyl(k, b, 0.0075, "rubber", 6)
        ends.append(b)
    m.tube([ends[0], ends[1]], 0.011, "rubber", 6)
    m.cyl(ends[0], f(0.115, 3.0, 0.02), 0.010, "rubber", 6)
    blade = [f(0.112 + 0.02 * (3.3 - z), z, 0.022) for z in (2.70, 2.86, 3.02, 3.18, 3.34)]
    m.tube(blade, [0.006, 0.010, 0.014, 0.010, 0.006], "rubber", 6)


# ---- The slope at the corner and the side of the cab

def slope(m):
    m.grid(SLOPE, "paint", isl="side", flip=True)
    # The long handrail on it
    s = [s_of(z) for z in (1.42, 1.46, 1.75, 1.95, 2.15, 2.35, 2.52, 2.56)]
    k = 0.52
    path = [on_slope(s[0], k, 0.0), on_slope(s[0], k, 0.045), on_slope(s[1], k, 0.062)] + [on_slope(q_, k, 0.064) for q_ in s[2:6]] + [on_slope(s[6], k, 0.062), on_slope(s[7], k, 0.045), on_slope(s[7], k, 0.0)]
    one = Mesh()
    one.tube(path, 0.012, "paint", 8, caps=False)
    m.faces += [(p, w, a, "side_bar", c, uv) for p, w, a, _, c, uv in one.faces]


WINDOW = rounded([(-7.875, 2.600), (-7.297, 2.600), (-7.297, 3.246), (-7.665, 3.246), (-7.875, 2.930)], [0.10, 0.07, 0.07, 0.10, 0.14], 5)  # [2]
STEP = rect(-7.008, 1.068, -6.480, 1.290, 0.050, 4)  # [2]
LIFT = rect(-8.284, 1.090, -7.954, 1.306, 0.020, 3)  # [2]


def cab_side(m):
    """The side of the cab, x > 0, y < 0."""
    g = 0.006
    top = [tuple(p) for p in _ep[::14]]
    line = [(-8.828, 1.10), (-8.828, 0.813), (-7.80, 0.813), (-7.40, BOTTOM), (CAB_END - g, BOTTOM), (CAB_END - g, CANT)]
    line = rounded(line, [0, 0.05, 0.40, 0.40, 0, 0], 6)[1:]
    # Back along the line where the slope begins, down to the deck
    edges = [edge(s) for s in ALONG]
    # and below it round the corner to the front
    line += [(p[1], p[2]) for p in edges[::-1] if p[1] < CAB_END - 0.02] + [(-9.020, 1.362)]
    line += rounded([(-9.020, 1.362), (-9.020, 1.225), (-8.828, 1.225), (-8.828, 0.813)], [0, 0.008, 0.055, 0], 4)[1:-1]
    door = rect(*DOOR, 0.075, 5)
    hollows = [rect(y - 0.045, 1.235, y + 0.045, CANT - 0.012, 0.012, 2) for y in RAILS]
    m.surface(wall, line, "paint", holes=[door, WINDOW, STEP, LIFT, *hollows], isl="side", step=(0.45, 9))
    the_door(m, door)
    window(m)
    for y, h in zip(RAILS, hollows):
        hollow(m, h, 0.030)
        x = width(y) - 0.006
        m.tube([(x, y, 3.235), (x, y, 1.330), (x - 0.004, y, 1.300)], 0.0165, "metal", 10)
        for z in (3.215, 1.290):
            m.box((x - 0.030, y - 0.026, z - 0.040), (x + 0.012, y + 0.026, z + 0.040), "metal", 0.007)
            for d in (-0.022, 0.022):
                m.lathe([(0.008, 0), (0.008, 0.005), (0, 0.006)], "metal", (x + 0.012, y, z + d), (1, 0, 0), 6)
    # The step in the frame, with teeth, and the hole for lifting with its bolt
    from ends import grating
    w = width(-6.74)
    m.rim(wall, STEP, U, 0.19, tint=DARK)
    m.prism(STEP, U, (w - 0.195, 0, 0), (0, 1, 0), (0, 0, 1), 0.01, tint=BLACK, back=False)
    m.box((w - 0.18, -6.985, 1.078), (w + 0.018, -6.503, 1.092), U, 0.0, tint=GREY)
    grating(m, (w - 0.18, -6.985), (w + 0.018, -6.503), 1.0935, [(w - 0.15, -6.965, w + 0.004, -6.523)], [((w + 0.0175, -6.985), (w + 0.0175, -6.503))], pitch=(0.044, 0.048))
    m.box((w + 0.0175, -6.985, 1.070), (w + 0.0195, -6.503, 1.092), "metal")
    lifting(m, LIFT, 0.13)
    # Small post at the rear edge, the camera [2]
    m.box((SIDE - 0.02, -6.170, 2.945), (SIDE + 0.030, -6.110, 3.035), "paint", 0.010, isl="side")
    m.lathe([(0.030, 0), (0.030, 0.030), (0.022, 0.036), (0, 0.036)], "paint", (SIDE + 0.010, -6.215, 2.99), (0, -1, 0), 12, isl="side")


def hollow(m, line, deep, mat="paint"):
    """Presses a flat shape into the side."""
    m.rim(wall, line, mat, deep, isl="side")
    m.surface(out(-deep), line, mat, isl="side", step=(9, 9))


def lifting(m, h, deep, y=None):
    m.rim(wall, h, "paint", deep, isl="side")
    x = width(np.mean([p[0] for p in h]))
    m.prism(h, U, (x - deep - 0.01, 0, 0), (0, 1, 0), (0, 0, 1), 0.01, tint=BLACK, back=False)
    c = np.mean(h, 0)
    m.lathe([(0.066, 0), (0.066, deep * 0.55), (0.055, deep * 0.62), (0.030, deep * 0.62), (0.030, deep * 0.40), (0, deep * 0.40)], U, (x - deep, c[0], c[1]), (1, 0, 0), 18, tint=GREY)
    m.box((x - deep, c[0] - 0.115, c[1] - 0.012), (x - deep * 0.45, c[0] + 0.115, c[1] + 0.012), U, 0.0, tint=DARK)


def the_door(m, line):
    leaf = inset(line, 0.012)
    d = out(-0.010)
    m.rim(wall, line, "rubber", 0.03)
    m.surface(out(-0.024), line, "rubber", holes=[inset(line, 0.03)], step=(9, 9))
    m.surface(d, leaf, "paint", isl="side", step=(0.45, 9))
    m.rim(d, leaf, "rubber", 0.014, inward=False)
    # Two handles, one for somebody on the ground [2]
    for z in (2.330, 1.735):
        y = -7.030
        x = width(y) - 0.010
        m.prism(rounded([(y - 0.021, z - 0.150), (y + 0.021, z - 0.150), (y + 0.021, z + 0.070), (y - 0.021, z + 0.070)], 0.020, 4), "metal", (x, 0, 0), (0, 1, 0), (0, 0, 1), 0.008, 0.0)
        m.cyl((x, y, z), (x + 0.050, y, z), 0.013, "metal", 10)
        m.tube([(x + 0.048, y - 0.006, z), (x + 0.050, y + 0.03, z), (x + 0.050, y + 0.140, z)], 0.0105, "metal", 8)
        m.cyl((x + 0.006, y, z - 0.105), (x + 0.013, y, z - 0.105), 0.012, "metal", 10)
    # Bar to hold on to, below
    x = width(-6.8)
    m.tube([(x - 0.010, -6.455, 1.660), (x + 0.045, -6.455, 1.655), (x + 0.058, -6.480, 1.640), (x + 0.058, -6.95, 1.640), (x + 0.045, -6.975, 1.655), (x - 0.010, -6.975, 1.660)], 0.011, "metal", 8)
    m.box((x - 0.012, -7.03, 1.575), (x + 0.010, -6.46, 1.583), "metal")


def window(m):
    """The side window with its rubber, [3]."""
    seal, pane = inset(WINDOW, 0.020), inset(WINDOW, 0.045)
    n = len(WINDOW)
    A, B, C = [np.array([out(h)(*p) for p in l]) for h, l in ((0.0, ccw(WINDOW)), (0.010, seal), (-0.004, pane))]
    m.grid(np.array([A, B, C]), "rubber", closed_v=True, flip=True)
    m.surface(out(-0.006), pane, "glass", step=(9, 9))
    m.rim(out(-0.004), pane, "rubber", 0.04)
    y = -7.47
    x = width(y) - 0.012
    m.box((x - 0.012, y - 0.014, 2.645), (x + 0.002, y + 0.014, 3.20), "rubber")


# ---- Beside the machine room. The order from the front to the rear is the same on both sides; one grille is only on the right [2] [3]

LOUVRES = [(-3.797, -2.760), (2.074, 3.106)]
LOUVRE_Z = 1.630, 3.050
MOTORS = [(-5.760, -4.750), (4.750, 5.760)]  # plates with the air inlets for the traction motors
ENGINES = [(-2.600, -1.110), (0.450, 1.930)]
LIFTS = [-2.541, 2.541]
STOP = rect(-0.172, 1.250, 0.172, 1.475, 0.040, 3)  # here the engines can be stopped from outside


def sides(m):
    for s in (1, -1):
        a = Mesh()
        machine_side(a, s)
        m.extend(a, None if s > 0 else MIRROR_X)


def inlets_of(s):
    """The inlets with a mesh on one side: those of the traction motors, and the darker ones of the engines, as y, z, y, z."""
    motors = [(a + 0.105, 1.640, b - 0.105, 2.290) for a, b in MOTORS]
    inlets = []
    for i, (a, b) in enumerate(ENGINES):
        cut = [(a + 0.045, a + 0.545), (a + 0.665, b - 0.045)] if i == 0 else [(b - 0.545, b - 0.045), (a + 0.045, b - 0.665)]
        inlets += [(p, 2.735, r, 3.035) for p, r in cut]
    extra = [(3.340, lo, 3.860, hi) for lo, hi in ((2.545, 2.760), (2.815, 3.030))] if s < 0 else []
    return motors, inlets, extra


def machine_side(m, s):
    f = lambda y, z: V(SIDE, y, z)
    o = lambda d: (lambda y, z: V(SIDE + d, y, z))
    e = -CAB_END - 0.006
    holes, z0, z1 = [], *LOUVRE_Z
    slats = [rect(a, z0, b, z1, 0.085, 5) for a, b in LOUVRES]
    lifts = [rect(y - 0.170, 1.120, y + 0.170, 1.340, 0.045, 3) for y in LIFTS]
    motors, inlets, extra = [[rect(*q_, 0.012, 2) for q_ in group] for group in inlets_of(s)]
    # Below a sheet that is screwed on there is no wall, so that no place in the texture belongs to two things.
    sheets = [rect(a, 1.562, b, 2.407) for a, b in MOTORS] + [rect(a, 1.575, b, 3.110) for a, b in ENGINES]
    sheets += [rounded(frame_of(a, b), 0.10, 5) for a, b in LOUVRES] + ([rect(3.285, 2.485, 3.915, 3.085)] if s < 0 else [])
    holes = lifts + sheets + [STOP]
    m.surface(f, [(-e, BOTTOM), (e, BOTTOM), (e, CANT), (-e, CANT)], "paint", holes=holes, isl="side", step=(1.6, 9))
    for h in motors + inlets + extra:
        mesh_panel(m, h)
    for h, (a, b) in zip(slats, LOUVRES):
        louvre(m, h, a, b)
    for h in lifts:
        lifting(m, h, 0.12)
    m.rim(f, STOP, "paint", 0.10, isl="side")
    m.prism(STOP, U, (SIDE - 0.11, 0, 0), (0, 1, 0), (0, 0, 1), 0.01, tint=DARK, back=False)
    m.cyl((SIDE - 0.10, 0.06, 1.36), (SIDE - 0.045, 0.06, 1.36), 0.040, U, 16, bevel=0.010, tint=(0.60, 0.02, 0.015))
    m.box((SIDE - 0.10, -0.13, 1.315), (SIDE - 0.094, -0.02, 1.405), U, tint=YELLOW)
    # Plates with bolts: around the inlets of the motors, the engines and beside the louvres
    for a, b in MOTORS:
        plate(m, a, 1.562, b, 2.395, [(a + 0.105, 1.640, b - 0.105, 2.290)], 5, 4)
        m.box((SIDE - 0.001, a, 2.396), (SIDE + 0.011, b, 2.407), "paint", isl="side", skip="-x")
    for i, (a, b) in enumerate(ENGINES):
        openings = [(min(q_[0] for q_ in h), 2.735, max(q_[0] for q_ in h), 3.035) for h in inlets[2 * i:2 * i + 2]]
        plate(m, a, 2.652, b, 3.110, openings, 8, 2)
        plate(m, a, 1.575, b, 2.646, [], 6, 5)
    if s < 0:
        plate(m, 3.285, 2.485, 3.915, 3.085, [(3.340, 2.545, 3.860, 2.760), (3.340, 2.815, 3.860, 3.030)], 3, 4)


def plate(m, y0, z0, y1, z1, openings, nx, nz, corner=0.02, t=0.007):
    """A sheet that is screwed on, with a row of bolts along its edge."""
    line = rounded([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], corner, 2)
    m.prism(line, "paint", (SIDE - 0.001, 0, 0), (0, 1, 0), (0, 0, 1), t, holes=[rect(*o, 0.012, 2) for o in openings], isl="side", back=False)
    d = 0.022
    ys, zs = np.linspace(y0 + d + corner * 0.3, y1 - d - corner * 0.3, nx), np.linspace(z0 + d + corner * 0.3, z1 - d - corner * 0.3, nz)
    for y, z in [(y, z) for y in ys for z in (z0 + d, z1 - d)] + [(y, z) for y in (y0 + d, y1 - d) for z in zs[1:-1]]:
        m.lathe([(0.0095, 0), (0.0095, 0.004), (0.006, 0.007), (0, 0.007)], U, (SIDE + t - 0.001, y, z), (1, 0, 0), 6, 60, tint=(0.40, 0.40, 0.40, 0.7))


def mesh_panel(m, h):
    """The mesh of an opening. Its bars are in the texture, see textures.grilles."""
    a, b = np.min(h, 0), np.max(h, 0)
    m.rim(lambda y, z: V(SIDE, y, z), h, "paint", 0.022, isl="side")
    p = [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]
    m.add([V(SIDE - 0.018, *c) for c in p], "paint", isl="side")


def frame_of(a, b):
    return rect(a - 0.052, LOUVRE_Z[0] - 0.045, b + 0.052, LOUVRE_Z[1] + 0.045)


def louvre(m, h, a, b):
    """The large inlet of a cooler: slats that lean outwards at their lower edge, in a frame."""
    f = lambda y, z: V(SIDE, y, z)
    m.rim(f, h, "paint", 0.09, isl="side")
    m.prism(h, "rubber", (SIDE - 0.095, 0, 0), (0, 1, 0), (0, 0, 1), 0.005, back=False)
    frame = rounded(frame_of(a, b), 0.10, 5)
    m.prism(frame, "paint", (SIDE - 0.001, 0, 0), (0, 1, 0), (0, 0, 1), 0.010, holes=[h], isl="side", back=False)
    for y in (a - 0.030, b + 0.030):
        for z in np.linspace(LOUVRE_Z[0] + 0.10, LOUVRE_Z[1] - 0.10, 7):
            m.lathe([(0.0095, 0), (0.0095, 0.004), (0, 0.007)], U, (SIDE + 0.009, y, z), (1, 0, 0), 6, 60, tint=(0.40, 0.40, 0.40, 0.7))
    n, z0, z1 = 17, *LOUVRE_Z
    d = (z1 - z0) / n
    for i in range(n):
        z = z0 + d * i
        # Cross-section: down from the inside, a round lip at the edge
        sec = [(-0.060, z + d * 0.84), (-0.006, z + d * 0.44), (0.004, z + d * 0.33), (0.004, z + d * 0.18), (-0.006, z + d * 0.11), (-0.016, z + d * 0.17)]
        c = 0.085 if i in (0, n - 1) else 0.0
        y0, y1 = a + 0.004 + c * 0.45, b - 0.004 - c * 0.45
        P = [[V(SIDE + p[0], y, p[1]) for y in (y0, y1)] for p in sec]
        m.grid(P, "paint", isl="side")


# ---- The roof of the cab

def roof_line(s):
    """Across the roof of a cab, from the middle to x > 0: flat, up to the edge at the side, and the edge. [4]"""
    w = mask(s) - ROUND
    down = V(0, 0, SUNK * float(np.clip((middle(s)[0] - SUNK_FROM) / (CAB_END - SUNK_FROM), 0, 1)))
    return [face(k * (w - 0.075), s) - down for k in (0, 0.34, 0.67, 1)] + [face(w - 0.012, s), face(w, s)]


def roof_at(x, y):
    """Height of the roof of a cab."""
    line = roof_line(s_at(y))
    return float(np.interp(abs(x), [p[0] for p in line], [p[2] for p in line]))


def cab_roof(m):
    ss = [S_ROOF, s_at(-7.8), s_at(SUNK_FROM), s_at(-7.1), s_at(-6.6), S_END - 0.006]
    L = [roof_line(s) for s in ss]
    mirror = V(-1, 1, 1)
    whole = [[p * mirror for p in l[3:0:-1]] + l[:4] for l in L]
    m.grid(np.array(whole).transpose(1, 0, 2), "paint", isl="roof")
    a = Mesh()
    for i, j in ((3, 4), (4, 5)):
        # Upright at the edge, and at the front as flat as the rest
        a.grid(np.array([[l[i] for l in L], [l[j] for l in L]]), "paint", isl="roof")
    m.extend(a)
    m.extend(a, MIRROR_X)
    # The edge towards the machine room
    line = roof_line(S_END)
    end = [V(p[0], CAB_END - 0.006, p[2]) for p in line] + [V(p[0], CAB_END - 0.006, p[2]) for p in SLOPE[-1]]
    whole = [V(-p[0], p[1], p[2]) for p in end[:0:-1]] + end
    low = V(0, CAB_END - 0.006, 3.2)
    for p, r in zip(whole, whole[1:]):
        if np.linalg.norm(p - r) > 1e-6:
            m.add([p, r, low][::-1], "rubber")


def under_nose(m):
    """The strip of the frame below the deck that goes round the corner, and the floor of the nose."""
    w = width(-8.828)
    for s in (1, -1):
        # What is behind the edges of that sheet
        a = Mesh()
        a.box((w - 0.05, -8.8275, 0.813), (w - 0.001, -8.822, NOSE_BOTTOM), "rubber")
        a.box((w - 0.05, -9.0185, 1.227), (width(-9.02) - 0.002, -8.822, 1.360), "rubber")
        m.extend(a, None if s > 0 else MIRROR_X)
    line = [face(x, 0) for x in np.linspace(-MASK_LOW + ROUND, MASK_LOW - ROUND, 9)]
    line = [V(-p[0], p[1], p[2]) for p in SLOPE[0][::-1]] + line + list(SLOPE[0])
    c = V(0, -8.5, NOSE_BOTTOM)
    for p, r in zip(line, line[1:]):
        if np.linalg.norm(p - r) > 1e-6:
            m.add([p, c, r], U, tint=DARK)


def end(m):
    """One end of the vehicle, the one towards -Y, up to the machine room."""
    front(m)
    both(m, slope)
    both(m, cab_side)
    cab_roof(m)
    under_nose(m)
    both(m, joint)


def joint(m):
    """The dark ground of the gap between cab and machine room, x > 0."""
    a, b = CAB_END - 0.03, CAB_END + 0.03
    line = [V(SIDE - 0.012, 0, BOTTOM + 0.002), V(SIDE - 0.012, 0, CANT)] + [V(p[0] - 0.008, 0, p[2] - 0.009) for p in SLOPE[-1][::-1]]
    line += [V(p[0], 0, p[2] - 0.010) for p in roof_line(S_END)[::-1]]
    for p, r in zip(line, line[1:]):
        if np.linalg.norm(p - r) > 1e-6:
            m.add([p + V(0, a, 0), p + V(0, b, 0), r + V(0, b, 0), r + V(0, a, 0)], "rubber")
