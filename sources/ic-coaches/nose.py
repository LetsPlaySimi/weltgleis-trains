"""The nose of the driving trailer: a smooth surface through rows that go across the front, from the plough up over the windscreen to the
roof. Measured in photos [3], see measures.py."""
import math
import numpy as np
from body import DARK, BLACK, FRAME_TINT, GREY, U, offset_x, on
from measures import *
from shapes import *

# Each row begins in the middle of the front and ends where the flat side begins:
# y and z of the middle, y and z of the end, how square its corner is, half the width
ROWS = [
    (-12.41, 0.42, -11.80, 0.42, 2.6, 1.13),
    (-12.56, 0.55, -11.90, 0.55, 2.8, 1.25),
    (-12.70, 0.72, -12.05, 0.72, 3.0, 1.365),
    (-12.83, 0.90, -12.25, 0.90, 3.2, HALF),
    (-12.95, 1.20, -12.40, 1.20, 3.3, HALF),
    (-12.87, 1.45, -12.36, 1.45, 3.3, HALF),
    (-12.67, 1.75, -12.15, 1.75, 3.3, HALF),
    (-12.38, 2.10, -11.88, 2.09, 3.3, HALF),
    (-12.00, 2.57, -11.58, 2.52, 3.2, HALF),
    (-11.63, 3.03, -11.30, 2.88, 3.0, HALF),
    (-11.39, 3.36, -11.12, 3.02, 2.8, HALF),
    (-11.02, 3.635, -10.75, 3.07, 2.6, HALF),
    (-10.39, 3.87, -10.20, 3.10, 2.45, HALF),
    (-9.80, 4.00, -9.70, 3.115, 2.3, HALF),
    (SEAM, TOP, SEAM, WALL_TOP, 2.2, HALF),
]
_r = np.array(ROWS)
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_r[:, 0]), np.diff(_r[:, 1])))])  # metres along the middle
S_SOLE, S_MASK, S_TOP, S_END = _s[3], _s[10], _s[10] + 0.05, _s[-1]
_t = np.linspace(0, S_END, 600)


def _curve(k):
    """A smooth line through a column of the table without overshooting."""
    v = _r[:, k]
    h, d = np.diff(_s), np.diff(v) / np.diff(_s)
    m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), [d[-1]]])
    i = np.clip(np.searchsorted(_s, _t, side="right") - 1, 0, len(h) - 1)
    u = (_t - _s[i]) / h[i]
    return (2 * u**3 - 3 * u**2 + 1) * v[i] + (u**3 - 2 * u**2 + u) * h[i] * m[i] + (3 * u**2 - 2 * u**3) * v[i + 1] + (u**3 - u**2) * h[i] * m[i + 1]


_c = np.array([_curve(k) for k in range(6)])


def row(s):
    return [float(np.interp(s, _t, c)) for c in _c]


def around(s, phi):
    """The point of a row, phi from -90 to 90 degrees. At both ends it runs into the side."""
    y, z, ye, ze, n, w = row(s)
    a = abs(phi)
    S, C = max(math.sin(a), 0) ** (2 / n), max(math.cos(a), 0) ** (2 / n)
    return V(math.copysign(w * S, phi), y + (ye - y) * (1 - C), z + (ze - z) * (1 - C))


def around_normal(s, phi):
    """Where the surface looks to at this point."""
    e, g = 1e-3, math.copysign(1, phi)
    a = min(max(abs(phi), 2e-3), math.pi / 2 - 2e-3)
    s0, s1 = max(s - e, 0), min(s + e, S_END)
    n = np.cross(around(s, g * (a + e)) - around(s, g * (a - e)), around(s1, g * a) - around(s0, g * a))
    return unit(n * g)


def net(m, points, isl, right):
    """A grid of (s, phi) with its true normals, so that no joint can be seen between two pieces."""
    P = np.array([[around(*q) for q in r] for r in points])
    N = np.array([[around_normal(*q) for q in r] for r in points])
    # The middle line looks straight ahead
    for r, q in enumerate(points):
        for k, (s, phi) in enumerate(q):
            if abs(phi) < 1e-6:
                P[r, k, 0] = N[r, k, 0] = 0
                N[r, k] = unit(N[r, k])
    m.grid(P, "paint", isl=isl, flip=right, normals=-N if right else N)


def front(x, s):
    """The same surface by x, for the part that looks ahead."""
    y, z, ye, ze, n, w = row(s)
    S = min(abs(x) / w, 1.0)
    C = (1 - S**n) ** (1 / n)
    return V(x, y + (ye - y) * (1 - C), z + (ze - z) * (1 - C))


def s_of(z, x=0.0):
    """How far up the front the height z is, beside the middle by x."""
    lo, hi = 0.0, S_END
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if front(x, m)[2] < z else (lo, m)
    return lo


def at(points):
    """An outline given in x and height, for the surface `front`."""
    return [(x, s_of(z, x)) for x, z in points]


def off(d):
    """The front, d further out."""
    e = 1e-4

    def g(x, s):
        n = np.cross(front(x + e, s) - front(x - e, s), front(x, s + e) - front(x, s - e))
        return front(x, s) + unit(n) * d

    return g


FACE = 1.20  # half the width of what is painted from the front; the rest belongs to the sides
STEPS_S = [float(v) for v in np.concatenate([np.linspace(0, S_SOLE, 5), np.linspace(S_SOLE, S_TOP, 21)[1:]])]


def fine(line, k):
    """More points on the long edges of an outline, so that it follows the surface."""
    out = []
    for a, b in zip(line, line[1:] + line[:1]):
        out += [tuple(np.array(a) + (np.array(b) - np.array(a)) * i / k) for i in range(k)]
    return out


# ---- What is cut into the front, x and height [3]. Seen from the front everything is the same left and right.
FLAP = [(-0.537, 1.145), (0.537, 1.145), (0.537, 1.790), (-0.537, 1.790)]
# The mouth and, in one piece with it, the places of the flap and of the two covers beside it
MOUTH = [(-0.76, 0.47), (0.76, 0.47), (0.80, 0.52), (0.80, 1.17), (0.732, 1.218), (0.732, 1.418), (0.549, 1.418), (0.549, 1.802),
         (-0.549, 1.802), (-0.549, 1.418), (-0.732, 1.418), (-0.732, 1.218), (-0.80, 1.17), (-0.80, 0.52)]
LAMP_EDGE = [(0.635, 1.525)] + [(0.80 + 0.30 * math.sin(a), 1.80 - 0.275 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 8)] + [(1.10, 1.81), (0.635, 1.81)]
GRILLE = [(-0.74, 1.915), (0.74, 1.915), (0.74, 2.075), (-0.74, 2.075)]
SCREEN = [(-0.965, 2.33), (0.965, 2.33), (1.155, 3.215), (0.80, 3.29), (0.40, 3.325), (0, 3.335), (-0.40, 3.325), (-0.80, 3.29), (-1.155, 3.215)]
MASK = [(1.14, 1.88), (1.33, 3.155)]  # the corners of the grey field around the windscreen, for the liveries


def skin(m):
    screen = fine(at(SCREEN), 2)
    lamps = [at(LAMP_EDGE), at([(-x, z) for x, z in LAMP_EDGE[::-1]])]
    grille, mouth = fine(at(GRILLE), 4), fine(at(MOUTH), 2)
    edge = [(FACE, s) for s in STEPS_S]
    line = [(x, 0.0) for x in np.linspace(-FACE, FACE, 13)[:-1] if abs(x) <= 1.05]
    # The lowest row is narrower than the face, so its corner is cut
    foot = [(-1.05, 0.0)] + [p for p in line if abs(p[0]) < 1.05] + [(1.05, 0.0)]
    top = [(x, S_TOP) for x in np.linspace(FACE, -FACE, 17)]
    outline = foot + edge[2:-1] + top + [(-x, s) for x, s in edge[2:-1][::-1]]
    m.surface(front, outline, "paint", holes=[screen, *lamps, grille, mouth], step=(0.16, 0.2), isl="front")
    # Between the face and the flat side: a net around the corner, on to the edge of the side
    for sg in (-1, 1):
        P = []
        for s in STEPS_S[2:]:
            y, z, ye, ze, n, w = row(s)
            p0 = math.asin(min((FACE / w) ** (n / 2), 1.0))
            P.append([(s, sg * p) for p in p0 + (math.pi / 2 - p0) * np.linspace(0, 1, 7) ** 1.25])
        net(m, P, "side", sg > 0)
        # The corner below, where the row is narrower than the face
        Q = []
        for s in STEPS_S[:3]:
            y, z, ye, ze, n, w = row(s)
            x0 = 1.05 if s < STEPS_S[2] - 1e-6 else FACE
            if s == STEPS_S[1]:
                x0 = 1.125
            p0 = math.asin(min((x0 / w) ** (n / 2), 1.0))
            Q.append([(s, sg * p) for p in p0 + (math.pi / 2 - p0) * np.linspace(0, 1, 7) ** 1.25])
        net(m, Q, "side", sg > 0)
    dome(m)
    window(m, screen)
    vent(m, grille)
    for s, l in zip((1, -1), lamps):
        lamp(m, s, l)
    flap(m)
    m.rim(front, mouth, U, 0.10, tint=BLACK)


def dome(m):
    """From above the windscreen to the seam, where it has the cross-section of the coach."""
    ss = np.concatenate([[S_TOP], np.linspace(S_TOP, S_END, 11)[1:]])
    phis = []
    for s in ss:
        y, z, ye, ze, n, w = row(s)
        p0 = math.asin((FACE / w) ** (n / 2))
        xs = np.linspace(0, FACE, 9)
        phis.append([math.asin(min((x / w) ** (n / 2), 1)) for x in xs] + list(p0 + (math.pi / 2 - p0) * np.linspace(0, 1, 7)[1:] ** 1.25))
    # What is higher than the pictures of the sides belongs to that of the roof.
    cut = next(k for k in range(8, len(phis[-1])) if around(ss[-1], phis[-1][k])[2] < 3.46)
    for sg in (-1, 1):
        points = [[(s, sg * max(p, 1e-9)) for p in f] for s, f in zip(ss, phis)]
        net(m, [r[:cut + 1] for r in points], "roof", sg > 0)
        net(m, [r[cut:] for r in points], "side", sg > 0)
    # Dark rubber below the seam
    import body

    for sg in (-1, 1):
        band = np.array([body.section(y, 0.004) for y in (SEAM - 0.02, SEAM + 0.02)]) * V(sg, 1, 1)
        m.grid(band, "rubber", flip=sg < 0)
        w = [V(sg * (HALF - 0.004), SEAM - 0.02, SOLE), V(sg * (HALF - 0.004), SEAM + 0.02, SOLE), V(sg * (HALF - 0.004), SEAM + 0.02, WALL_TOP), V(sg * (HALF - 0.004), SEAM - 0.02, WALL_TOP)]
        m.add(w if sg > 0 else w[::-1], "rubber")


def side(m):
    """The flat side between the rounded front and the seam, with the window of the driver and the scoop for air."""
    f = lambda y, z: V(HALF, y, z)
    line = [(row(s)[2], row(s)[3]) for s in STEPS_S[4:]] + [(row(s)[2], row(s)[3]) for s in np.linspace(S_TOP, S_END, 11)[1:]]
    line += [(SEAM, SOLE)]
    cab = rounded(CAB_WINDOW, 0.03, 2)
    scoop = [(-12.13, 1.235), (-11.62, 1.125), (-11.62, 1.345)]

    def build(a):
        a.surface(f, line, "paint", holes=[cab, scoop], isl="side", step=(99, 99))
        frame, glass = inset(cab, 0.022), inset(cab, 0.045)
        a.surface(offset_x(f, 0.006), cab, U, holes=[frame], step=(9, 9), tint=FRAME_TINT)
        a.rim(offset_x(f, 0.006), cab, U, 0.014, tint=FRAME_TINT, inward=False)
        a.surface(offset_x(f, 0.002), frame, "rubber", holes=[glass], step=(9, 9))
        a.surface(offset_x(f, -0.004), glass, "clear", step=(9, 9))
        a.rim(f, glass, "rubber", 0.05)
        # The strip above the window that leads the rain away
        a.box((HALF, -11.03, 3.058), (HALF + 0.018, -10.12, 3.074), U, tint=GREY)
        # The hollow gets deeper towards the rear and ends at a plate with a grating
        t, l, u = V(HALF, -12.13, 1.235), V(HALF - 0.11, -11.62, 1.125), V(HALF - 0.11, -11.62, 1.345)
        a.add([t, l, u], U, tint=BLACK)
        a.add([t, u, V(HALF, -11.62, 1.345)], U, tint=GREY)
        a.add([t, V(HALF, -11.62, 1.125), l], U, tint=GREY)
        a.box((HALF - 0.11, -11.62, 1.118), (HALF + 0.045, -11.545, 1.352), U, tint=FRAME_TINT)
        for z in np.linspace(1.15, 1.32, 8):
            a.box((HALF - 0.10, -11.628, z - 0.004), (HALF + 0.036, -11.618, z + 0.004), U, tint=BLACK, skip="+y")
        # The lower part goes on to the bogie with a slanted edge
        ss = STEPS_S[:5]
        P = []
        for s in ss:
            y, z, ye, ze, n, w = row(s)
            rear = -11.29 - (SOLE - ze) * 0.58
            P.append([V(w, q, ze) for q in np.linspace(ye, rear, 3)])
        a.grid(np.array(P), "paint", isl="side", flip=True)
        # Its rear edge and its inner side
        a.grid(np.array([[p[-1], p[-1] - V(0.05, 0, 0)] for p in P]), U, tint=GREY, flip=True)
        a.grid(np.array([[q - V(0.05, 0, 0) for q in p] for p in P]), U, tint=DARK)

    on(m, 1, build)
    on(m, -1, build)


def window(m, line):
    """The windscreen in one piece, with a black edge and the third headlamp behind its lower part."""
    n = len(m.faces)
    seal = at([(x * 0.945, z + (0.045 if z < 2.5 else -0.050)) for x, z in SCREEN])
    # The middle part of the seal leaves room for the lamp
    house = [(0.235, 2.375), (0.150, 2.60), (-0.150, 2.60), (-0.235, 2.375)]
    low = [i for i, p in enumerate(SCREEN) if p[1] < 2.5]
    glass = [seal[low[0]]] + at(house[::-1]) + [seal[low[1]]] + seal[low[1] + 1:]
    glass = fine(glass, 2)
    m.surface(off(-0.004), line, "rubber", holes=[glass], step=(0.16, 0.17))
    m.surface(off(-0.006), glass, "clear", step=(0.2, 0.2))
    m.rim(off(-0.004), glass, "rubber", 0.04)
    c = off(0.0)(0, s_of(2.48))
    d = unit(off(1.0)(0, s_of(2.48)) - c)
    m.lathe([(0.090, 0.003), (0.090, 0.008), (0.078, 0.010)], "metal", c, d, 20, 30)
    m.lathe([(0.078, 0.006), (0.04, 0.010), (0, 0.011)], "light_head", c, d, 20, 60)
    # Wipers, two arms on each side
    g = off(0.045)
    for s in (-1, 1):
        for k in (0.0, 0.06):
            a = off(0.0)(s * (0.655 - k), s_of(2.255))
            b = g(s * (0.655 - k), s_of(2.27))
            e = g(s * (0.225 - k * 0.5), s_of(2.90 + k * 0.3))
            m.cyl(a, b, 0.017, "rubber", 8)
            mid = g(s * (0.44 - k * 0.7), s_of(2.58 + k * 0.3)) + d * 0.02
            m.tube([b, mid, e], 0.0095, "rubber", 6)
        m.box(off(0)(s * 0.63, s_of(2.235)) - V(0.055, 0.03, 0.012), off(0)(s * 0.63, s_of(2.235)) + V(0.055, 0.03, 0.012), "rubber")
        m.tube([off(0.012)(s * x, s_of(z)) for x, z in ((0.055, 3.12), (0.16, 2.90), (0.31, 2.52))], [0.007, 0.013, 0.007], "rubber", 6)
        # Handles for the cleaner
        q = [off(d2)(s * 0.405, s_of(z)) for d2, z in ((0.0, 2.315), (0.05, 2.31), (0.05, 2.24), (0.0, 2.21))]
        m.tube(q, 0.008, U, 6, caps=False, tint=FRAME_TINT)


def vent(m, line):
    """The dark opening below the windscreen with its bars, and a lamp at each end."""
    m.rim(front, line, U, 0.07, tint=BLACK)
    m.surface(off(-0.065), line, U, step=(0.4, 0.2), tint=BLACK)
    plate = [(-0.62, 1.920), (0.62, 1.920), (0.62, 2.070), (-0.62, 2.070)]
    slots = [[(x0, z), (x1, z), (x1, z + 0.020), (x0, z + 0.020)] for z in (1.942, 1.976, 2.010, 2.043) for x0, x1 in ((-0.55, -0.19), (-0.17, 0.17), (0.19, 0.55))]
    m.surface(off(0.004), at(plate), U, holes=[at(q) for q in slots], step=(0.4, 0.2), tint=GREY)
    m.rim(off(0.004), at(plate), U, 0.03, tint=GREY, inward=False)
    for s in (-1, 1):
        p = off(-0.03)(s * 0.68, s_of(1.995))
        m.box(p - V(0.030, 0.02, 0.055), p + V(0.030, 0.03, 0.055), U, 0.008, tint=(0.35, 0.35, 0.34))


def lamp(m, s, line):
    """Head and tail lamps behind one piece of glass."""
    glass = inset(line, 0.014)
    m.surface(off(0.002), line, U, holes=[glass], step=(0.12, 0.12), tint=FRAME_TINT)
    m.surface(off(-0.003), glass, "lamp_glass", step=(0.12, 0.12))
    m.rim(off(0.002), glass, U, 0.11, tint=BLACK)
    bowl = off(-0.10)
    m.surface(bowl, line, U, step=(0.12, 0.12), tint=(0.10, 0.105, 0.11))
    for x, r, kind in ((0.875, 0.076, "light_head"), (0.728, 0.062, "light_tail")):
        c = bowl(s * x, s_of(1.690, x))
        ax = V(0, -1, 0)
        m.lathe([(r + 0.012, 0.0), (r + 0.012, 0.050), (r, 0.052), (r * 0.75, 0.024), (r * 0.35, 0.010)], "metal", c, ax, 20, 40)
        m.lathe([(r, 0.046), (r * 0.6, 0.056), (0, 0.060)], "lamp_glass", c, ax, 20, 70)
        m.lathe([(r * 0.45, 0.012), (r * 0.3, 0.030), (0, 0.036)], kind, c, ax, 12, 70)


def flap(m):
    """The flap in front of the coupling stands out a little, with a gap around it; below its ends two smaller covers."""
    f = off(0.012)
    back = fine(at([(-0.75, 1.13), (0.75, 1.13), (0.75, 1.43), (0.56, 1.43), (0.56, 1.815), (-0.56, 1.815), (-0.56, 1.43), (-0.75, 1.43)]), 2)
    m.surface(off(-0.03), back, "rubber", step=(0.4, 0.2))
    line = fine(at(FLAP), 3)
    m.surface(f, line, "paint", step=(0.27, 0.17), isl="front")
    m.rim(f, line, U, 0.05, tint=DARK)
    for s in (-1, 1):
        q = at([(s * 0.560, 1.225), (s * 0.722, 1.225), (s * 0.722, 1.41), (s * 0.560, 1.41)])
        m.surface(off(0.002), q, "paint", step=(0.2, 0.2), isl="front")
        m.rim(off(0.002), q, U, 0.03, tint=DARK)


def bulkhead(m):
    """Behind the front, so that nobody looks through the mouth into the body: the wall of the beam that carries buffers and coupling."""
    m.box((-0.92, -12.30, 0.46), (0.92, -12.10, 1.50), U, tint=(0.05, 0.051, 0.053))
    m.add([V(-0.95, -12.30, 0.44), V(-1.10, -11.60, 0.44), V(1.10, -11.60, 0.44), V(0.95, -12.30, 0.44)][::1], U, tint=DARK)


def plough(m):
    """The plate above the rails below the nose."""
    n = 11
    xs = np.linspace(-1.05, 1.05, n)
    y = lambda x: -12.42 + 0.62 * (abs(x) / 1.05) ** 2.4
    top, low = [V(x, y(x), 0.43) for x in xs], [V(x, y(x) + 0.06, 0.185) for x in xs]
    m.grid(np.array([low, top]), U, tint=(0.11, 0.108, 0.104), flip=True)
    m.grid(np.array([[p + V(0, 0.03, 0) for p in low], [p + V(0, 0.03, 0) for p in top]]), U, tint=DARK)
    m.grid(np.array([[p + V(0, 0.03, 0) for p in low], low]), U, tint=DARK, flip=True)


def build(m):
    skin(m)
    side(m)
    bulkhead(m)
    plough(m)
