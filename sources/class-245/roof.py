"""The roof of the machine room in three parts that can be lifted off: coolers at both ends, the silencers of the four engines in the middle.

Lengths and heights from the drawing [2], everything else from photos of 245 201 and 245 022 taken from the platform [3], see measures.py.
No photo from above was found: the covers on the ridge are partly an estimate.
"""
import math
import numpy as np
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
STEEL, ALU, SOOT = (0.40, 0.40, 0.40, 0.7), (0.46, 0.47, 0.48, 0.35), (0.030, 0.028, 0.026, 0.3)
FOOT = (1.462, 3.322)  # where the slope begins, above the flange
PARTS = [(CAB_END + 0.008, JOINTS[0] - 0.006), (JOINTS[0] + 0.006, JOINTS[1] - 0.006), (JOINTS[1] + 0.006, -CAB_END - 0.008)]
FANS = [-3.28, 2.61]  # [2]
EXHAUSTS = [-2.38, 1.72]  # [2]
VENT = 0.16


def low(y, t, d=0.0):
    a, b = V(FOOT[0], y, FOOT[1]), V(ROOF_BREAK[0], y, ROOF_BREAK[1])
    n = unit(V(b[2] - a[2], 0, a[0] - b[0]))
    return a + (b - a) * t + n * d


def high(y, t, d=0.0):
    a, b = V(ROOF_BREAK[0], y, ROOF_BREAK[1]), V(ROOF_TOP[0], y, ROOF_TOP[1])
    n = unit(V(b[2] - a[2], 0, a[0] - b[0]))
    return a + (b - a) * t + n * d


def on(f, d):
    return lambda y, t: f(y, t, d)


def rivet(m, f, y, t, r=0.009):
    p = f(y, t)
    n = unit(f(y, t, 1.0) - p)
    m.lathe([(r, 0), (r * 0.8, 0.005), (0, 0.007)], U, p, n, 6, 60, tint=STEEL)


def half(m):
    """x > 0"""
    for i, (a, b) in enumerate(PARTS):
        slots, vents, fans = [], [], []
        if i == 1:
            slots = [rect(0.70, 0.90, 1.34, 0.985, 0.0), rect(-1.12, 0.90, -0.42, 0.985, 0.0)]
            vents = [rect(0.72, 0.28, 1.36, 0.66, 0.0)]
        else:
            c = FANS[i // 2]
            fans = [rounded([(c - 0.40, 0.36), (c + 0.40, 0.36), (c + 0.40, 0.985), (c - 0.40, 0.985)], [0.30, 0.10, 0.01, 0.01] if i == 0 else [0.10, 0.30, 0.01, 0.01], 6)]
        m.surface(low, [(a, 0), (b, 0), (b, 1), (a, 1)], "paint", holes=slots + vents, isl="side", step=(9, 9))
        upper = [rect(0.74, 0.10, 1.34, 0.34)] if i == 1 else []
        m.surface(high, [(a, 0), (b, 0), (b, 1), (a, 1)], "paint", holes=fans + upper, isl="roof", step=(9, 9))
        for s in slots:
            dark_hole(m, low, s, 0.05)
        for v in vents:
            blades(m, low, v, 8, "side")
        for v in upper:
            blades(m, high, v, 8, "roof")
        for h in fans:
            fan(m, h, FANS[i // 2])
        # Flange with bolts and gussets above the side wall
        g = [(SIDE - 0.004, CANT), (SIDE - 0.004, CANT + 0.004), (FOOT[0] + 0.004, CANT + 0.006), (FOOT[0], FOOT[1])]
        for p, r in zip(g, g[1:]):
            m.add([V(p[0], a, p[1]), V(p[0], b, p[1]), V(r[0], b, r[1]), V(r[0], a, r[1])], "paint", isl="side")
        k = round((b - a) / 0.31)
        for j in range(k):
            y = a + (b - a) * (j + 0.5) / k
            p = low(y, 0.05)
            m.prism([(FOOT[0] - 0.002, FOOT[1] - 0.016), (SIDE - 0.006, CANT + 0.005), (p[0], p[2])], U, (0, y - 0.022, 0), (1, 0, 0), (0, 0, 1), 0.006, tint=GREY)
            m.lathe([(0.013, 0), (0.013, 0.012), (0.007, 0.013), (0.007, 0.024), (0, 0.024)], U, (SIDE - 0.018, y, CANT + 0.004), (0, 0, 1), 6, 60, tint=STEEL)
        # Top
        n = 3
        xs = np.linspace(0, ROOF_TOP[0], n + 1)
        crown = lambda x: ROOF_TOP[1] + 0.012 * (1 - (x / ROOF_TOP[0]) ** 2)
        for x0, x1 in zip(xs, xs[1:]):
            m.add([V(x0, a, crown(x0)), V(x1, a, crown(x1)), V(x1, b, crown(x1)), V(x0, b, crown(x0))], "paint", isl="roof")
        # Dark strip in the joints
        line = [V(FOOT[0], 0, FOOT[1]), V(ROOF_BREAK[0], 0, ROOF_BREAK[1]), V(ROOF_TOP[0], 0, ROOF_TOP[1]), V(0, 0, crown(0)), V(0, 0, 3.25), V(FOOT[0], 0, 3.25)]
        for y, s in ((a, -1), (b, 1)):
            last = (i == 0 and s < 0) or (i == 2 and s > 0)
            p = [q + V(0, y, 0) for q in line]
            m.add(p if s < 0 else p[::-1], "paint" if last else "rubber", isl="gable" if last else None)
        if i != 1:
            c = FANS[i // 2]
            # The frame of the cooler that can be lifted out: a seam, and what stands up at the ridge
            seam(m, high, [(c - 0.53, 0.03), (c + 0.53, 0.03), (c + 0.53, 1.0), (c - 0.53, 1.0)])
            for t in (0.12, 0.88):
                for y in (c - 0.49, c + 0.49):
                    rivet(m, high, y, t)
    middle(m)


def dark_hole(m, f, h, deep):
    n = len(h)
    P = [f(*q) for q in ccw(h)]
    Q = [f(q[0], q[1], -deep) for q in ccw(h)]
    c = np.mean(Q, 0)
    for i in range(n):
        j = (i + 1) % n
        p = np.array([P[i], P[j], Q[j], Q[i]])
        if newell(p) @ (c - p.mean(0)) < 0:
            p = p[::-1]
        m.add(p, "rubber")
    q = np.array(Q)
    m.add(q if newell(q) @ (f(h[0][0], h[0][1], 1.0) - f(*h[0])) > 0 else q[::-1], "rubber")


def blades(m, f, h, n, isl):
    """An inlet with lamellas lengthwise."""
    dark_hole(m, f, h, 0.045)
    (y0, t0), (y1, t1) = np.min(h, 0), np.max(h, 0)
    d = (t1 - t0) / n
    for i in range(n):
        t = t0 + d * i
        P = [[f(y, t + d * 1.0, -0.030) for y in (y0, y1)], [f(y, t + d * 0.45, 0.004) for y in (y0, y1)], [f(y, t + d * 0.25, 0.004) for y in (y0, y1)], [f(y, t + d * 0.20, -0.008) for y in (y0, y1)]]
        m.grid(P, "paint", isl=isl, flip=False)


def seam(m, f, line, w=0.004):
    """A closed dark line that lies on a slope."""
    n = len(line)
    for i in range(n):
        a, b = np.array(line[i]), np.array(line[(i + 1) % n])
        if abs(a[1] - 1) < 1e-6 and abs(b[1] - 1) < 1e-6:
            continue
        d = unit((b - a) * V(1, 0.82)[:2])
        o = np.array([-d[1] * w, d[0] * w / 0.82])
        p = np.array([f(*(a - o), 0.0012), f(*(b - o), 0.0012), f(*(b + o), 0.0012), f(*(a + o), 0.0012)])
        if newell(p) @ (f(0, 0.5, 1) - f(0, 0.5)) < 0:
            p = p[::-1]
        m.add(p, "rubber")


def fan(m, h, c):
    """The opening above a cooling fan, with wire mesh over it. The fan lies flat below."""
    line = ccw(h)
    P, Q = [high(*q) for q in line], [high(q[0], q[1], -0.02) for q in line]
    n = len(line)
    mid = np.mean(Q, 0)
    for i in range(n):
        j = (i + 1) % n
        p = np.array([P[i], P[j], Q[j], Q[i]])
        if newell(p) @ (mid - p.mean(0)) < 0:
            p = p[::-1]
        m.add(p, U, tint=DARK)
    pts, tris = triangulate(line)
    L = 0.825
    for t in tris:
        p = np.array([high(*pts[i], -0.015) for i in t])
        uv = [(pts[i][0] / 0.12, pts[i][1] * L / 0.12) for i in t]
        if newell(p) @ (high(0, 0.5, 1) - high(0, 0.5)) < 0:
            p, uv = p[::-1], uv[::-1]
        m.add(p, "wire", uv=uv)
    # A light edge around it
    o = [tuple(q) for q in inset(line, -0.016)]
    o = [(q[0], min(q[1], 0.995)) for q in o]
    for i in range(n):
        j = (i + 1) % n
        p = np.array([high(*o[i], 0.004), high(*o[j], 0.004), high(*line[j], 0.004), high(*line[i], 0.004)])
        if newell(p) @ (high(0, 0.5, 1) - high(0, 0.5)) < 0:
            p = p[::-1]
        m.add(p, U, tint=GREY)
    # The bracket of its motor at the ridge
    m.box((0.20, c - 0.36, ROOF_TOP[1] - 0.005), (ROOF_TOP[0] + 0.015, c + 0.30, ROOF_TOP[1] + 0.018), U, 0.007, tint=DARK)
    for k in (-0.26, 0.0, 0.20):
        m.box((0.24, c + k - 0.045, ROOF_TOP[1] + 0.015), (ROOF_TOP[0] + 0.005, c + k + 0.045, ROOF_TOP[1] + 0.032), U, 0.010, tint=DARK)


def middle(m):
    """Bolted sheets over the silencers, x > 0."""
    a, b = PARTS[1]
    for y in np.arange(a + 0.10, b - 0.05, 0.22):
        for t in (0.93, 0.06):
            if not (t < 0.5 and 0.60 < y < 1.45):
                rivet(m, high, y, t)
    for y in (a + 0.10, a + 0.30, -0.42, 0.20, b - 0.52, b - 0.10):
        for t in (0.25, 0.42, 0.58, 0.76):
            if not (t < 0.40 and 0.60 < y < 1.45):
                rivet(m, high, y, t)
    # A lid and a small bracket
    lid = [(-1.12, 0.50), (-0.52, 0.50), (-0.52, 0.90), (-1.12, 0.90)]
    seam(m, high, lid, 0.003)
    seam(m, high, [(-0.40, 0.02), (0.18, 0.02), (0.18, 0.98), (-0.40, 0.98)], 0.0025)
    c = high(0.55, 0.42)
    m.box(c + V(-0.02, -0.04, -0.01), c + V(0.03, 0.04, 0.045), U, 0.007, tint=ALU)
    # Seams of the lower sheets
    for y in (-1.20, -0.34, 0.62, 1.44):
        p = [low(y - 0.002, 0.03, 0.0012), low(y + 0.002, 0.03, 0.0012), low(y + 0.002, 0.88, 0.0012), low(y - 0.002, 0.88, 0.0012)]
        m.add(p, "rubber")
    for y in np.arange(-1.14, 1.40, 0.21):
        rivet(m, low, y, 0.80, 0.007)
    # The exhausts of two engines: a flat cap over an oval end of a pipe [2]
    for y in EXHAUSTS:
        z = ROOF_TOP[1]
        m.box((0.03, y - 0.17, z), (0.40, y + 0.17, z + 0.020), U, 0.008, tint=GREY)
        m.lathe([(0.105, 0), (0.105, 0.045), (0.092, 0.048), (0.088, 0.030), (0.080, -0.02), (0.0, -0.02)], U, (0.20, y, z + 0.018), (0, 0, 1), 20, 40, tint=SOOT)
        for sx in (0.055, 0.375):
            for sy in (-0.14, 0.14):
                m.lathe([(0.009, 0), (0.009, 0.007), (0, 0.009)], U, (sx, y + sy, z + 0.020), (0, 0, 1), 6, 60, tint=STEEL)


def eyes(m):
    """Lugs for lifting, at the ends of the roof."""
    for y, s in ((CAB_END + 0.06, 1), (-CAB_END - 0.06, -1)):
        for x in (-0.29, 0.29):
            z = ROOF_TOP[1] - 0.002
            line = rounded([(x - 0.070, z), (x + 0.070, z), (x + 0.036, z + 0.066), (x - 0.036, z + 0.066)], [0, 0, 0.04, 0.04], 4)
            m.prism(line, U, (0, y + 0.007, 0), (1, 0, 0), (0, 0, 1), 0.014, holes=[circle(x, z + 0.036, 0.016, 10)], tint=GREY)


def trumpet(m, x, y, z, s, l, r):
    """A horn that sounds towards s * y."""
    m.lathe([(0.012, 0), (0.014, l * 0.5), (0.022, l * 0.72), (r * 0.62, l * 0.92), (r, l), (r * 0.93, l), (0.020, l * 0.70), (0, l * 0.68)], U, (x, y, z), (0, s, 0), 18, 60, tint=(0.40, 0.40, 0.39, 0.7))
    m.cyl((x, y - s * 0.055, z), (x, y + s * 0.02, z), 0.036, U, 12, tint=DARK, bevel=0.007)


def cab_top(m):
    """Horns, antennas and the lid on the roof of a cab, y < 0. [3]"""
    from body import face, s_at
    f = lambda x, y: face(x, s_at(y))[2]
    for x in (-0.80, 0.80):
        y = -7.42
        z = f(x, y)
        m.box((x - 0.05, y - 0.055, z - 0.01), (x + 0.05, y + 0.055, z + 0.010), U, 0.0, tint=GREY)
        m.box((x - 0.018, y - 0.020, z), (x + 0.018, y + 0.020, z + 0.055), U, 0.0, tint=GREY)
        trumpet(m, x, y + 0.05, z + 0.080, -1, 0.30, 0.074)
        trumpet(m, x + math.copysign(0.105, x), y + 0.10, z + 0.060, -1, 0.21, 0.050)
    for x, y, h, r, c in ((0.0, -7.55, 0.150, 0.026, (0.60, 0.60, 0.58)), (0.17, -6.55, 0.085, 0.017, DARK), (-0.42, -6.50, 0.085, 0.017, DARK)):
        z = f(x, y)
        m.box((x - 0.045, y - 0.045, z - 0.01), (x + 0.045, y + 0.045, z + 0.012), U, 0.0, tint=GREY)
        m.lathe([(r, 0), (r, h * 0.86), (r * 0.7, h * 0.97), (0, h)], U, (x, y, z + 0.010), (0, 0, 1), 12, 60, tint=c)
    # Flat dome
    z = f(-0.25, -7.35)
    m.lathe([(0.075, 0), (0.070, 0.025), (0.045, 0.045), (0, 0.052)], U, (-0.25, -7.35, z - 0.004), (0, 0, 1), 18, 60, tint=DARK)


def build(m):
    a = Mesh()
    half(a)
    m.extend(a)
    m.extend(a, MIRROR_X)
    eyes(m)
