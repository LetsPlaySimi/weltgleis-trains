"""The roof of the machine room in three parts that can be lifted off: coolers at both ends, the silencers of the four engines in the middle.

Lengths and heights from the drawing [2], everything else from photos taken from the platform [3] and one from a bridge [4], see measures.py.
What lies on the ridge is seen there from a low angle: its lengths are good to 10 or 20 cm only.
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
EXHAUSTS = [-2.42, 1.70]  # [2]
FAN_X, FAN_R = 0.42, 0.43  # [2] [4] the round openings go over the edge of the ridge
crown = lambda x: ROOF_TOP[1] + 0.012 * (1 - (x / ROOF_TOP[0]) ** 2)
STRIP = (0.036, 0.034, 0.032)  # against slipping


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
            slots = [rect(-2.02, 0.585, 1.33, 0.655)]  # [4]
            vents = [rect(0.32, 0.875, 1.29, 0.985), rect(0.26, 0.16, 1.27, 0.47)]  # [4]
        else:
            c = FANS[i // 2]
            to = lambda x: (ROOF_BREAK[0] - x) / (ROOF_BREAK[0] - ROOF_TOP[0])
            e = math.acos((0.472 - FAN_X) / FAN_R)
            fans = [[(c + FAN_R * math.sin(q), to(FAN_X + FAN_R * math.cos(q))) for q in np.linspace(-e, e, 21)]]
        m.surface(low, [(a, 0), (b, 0), (b, 1), (a, 1)], "paint", holes=slots + vents, isl="side", step=(9, 9))
        m.surface(high, [(a, 0), (b, 0), (b, 1), (a, 1)], "paint", holes=fans, isl="roof", step=(9, 9))
        for s in slots:
            dark_hole(m, low, s, 0.05)
        for v in vents:
            blades(m, low, v, 6 if v[0][1] > 0.8 else 9, "side")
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
            seam(m, high, [(c - 0.53, 0.31), (c + 0.53, 0.31), (c + 0.53, 1.0), (c - 0.53, 1.0)], 0.007)
            for t in (0.40, 0.90):
                for y in (c - 0.49, c + 0.49):
                    rivet(m, high, y, t)
    middle(m)
    for y in np.arange(0.20, 2.05, 0.26):
        for s in (-1, 1):
            strip(m, s * (-CAB_END - y), 0.40)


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
        uv = [(pts[i][0] / 0.27, pts[i][1] * L / 0.27) for i in t]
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
    # The rest of the opening is in the ridge.
    e = math.acos((ROOF_TOP[0] - FAN_X) / FAN_R)
    arc = [(FAN_X + FAN_R * math.cos(q), c + FAN_R * math.sin(q)) for q in np.linspace(e, 2 * math.pi - e, 21)]
    pts, tris = triangulate(ccw(arc))
    for d, mat in ((0.003, "rubber"), (0.007, "wire")):
        for t in tris:
            p = np.array([V(pts[i][0], pts[i][1], crown(max(pts[i][0], 0)) + d) for i in t])
            uv = [(pts[i][1] / 0.27, pts[i][0] / 0.27) for i in t]
            if newell(p)[2] < 0:
                p, uv = p[::-1], uv[::-1]
            m.add(p, mat, uv=uv if mat == "wire" else None)
    for (x0, y0), (x1, y1) in zip(arc, arc[1:]):
        r = lambda x, y, k: V(FAN_X + (x - FAN_X) * k, c + (y - c) * k, crown(max(x, 0)) + 0.010)
        p = np.array([r(x0, y0, 1), r(x1, y1, 1), r(x1, y1, 1.045), r(x0, y0, 1.045)])
        m.add(p if newell(p)[2] > 0 else p[::-1], U, tint=GREY)


def line_on(m, f, a, b, w=0.0025):
    """A dark joint between two sheets from a to b, along or across the slope."""
    (y0, t0), (y1, t1) = a, b
    d = (0, w / 0.65) if abs(t0 - t1) < 1e-6 else (w, 0)
    p = np.array([f(y0 - d[0], t0 - d[1], 0.0012), f(y1 + d[0] * 0 - d[0], t1 - d[1], 0.0012), f(y1 + d[0], t1 + d[1], 0.0012), f(y0 + d[0], t0 + d[1], 0.0012)])
    m.add(p if newell(p) @ (f(0, 0.5, 1) - f(0, 0.5)) > 0 else p[::-1], "rubber")


def strip(m, y, x, w=0.05):
    """Something rough across the ridge to walk on, x > 0."""
    xs = [0] + [q for q in (ROOF_TOP[0] / 3, ROOF_TOP[0] * 2 / 3) if q < x] + [x]
    for x0, x1 in zip(xs, xs[1:]):
        h = lambda q: float(np.interp(q, np.linspace(0, ROOF_TOP[0], 4), [crown(k) for k in np.linspace(0, ROOF_TOP[0], 4)])) + 0.002
        m.add([V(x0, y - w / 2, h(x0)), V(x1, y - w / 2, h(x1)), V(x1, y + w / 2, h(x1)), V(x0, y + w / 2, h(x0))], U, tint=STRIP)


def middle(m):
    """Bolted sheets over the silencers, x > 0. All places from [4]."""
    a, b = PARTS[1]
    for y in (-2.0, -1.24, 0.34):
        line_on(m, high, (y, 0.02), (y, 0.985))
        for t in (0.10, 0.27, 0.44, 0.61, 0.78, 0.93):
            rivet(m, high, y - 0.035, t)
    line_on(m, high, (1.50, 0.02), (1.50, 0.42))
    for y in np.arange(a + 0.12, b - 0.05, 0.30):
        rivet(m, high, y, 0.955)
    c = high(-0.53, 0.38)
    m.box(c + V(-0.02, -0.04, -0.01), c + V(0.03, 0.04, 0.045), U, 0.007, tint=ALU)
    # The sheets below: a plain one at each end with a gap above it, between them the ones around the long slot
    for y in (-2.05, 1.36):
        line_on(m, low, (y, 0.03), (y, 0.985))
    for y0, y1 in ((a + 0.01, -2.05), (1.36, b - 0.01)):
        line_on(m, low, (y0, 0.980), (y1, 0.980), 0.006)
    for y, t0, t1 in ((-1.27, 0.67, 0.985), (0.28, 0.67, 0.985), (0.20, 0.05, 0.57)):
        line_on(m, low, (y, t0), (y, t1))
    line_on(m, low, (0.32, 0.745), (1.30, 0.745), 0.005)
    for y in np.arange(0.27, 1.28, 0.125):
        line_on(m, low, (y, 0.085), (y + 0.075, 0.085), 0.004)
    for y in np.arange(-1.80, 1.30, 0.25):
        rivet(m, low, y, 0.815, 0.007)
    for y, t in ((-2.42, 0.33), (-1.80, 0.95), (-0.75, 0.34), (1.70, 0.40)):
        rivet(m, low, y, t, 0.007)
    # A raised plate over the exhausts of two engines each
    z = ROOF_TOP[1]
    for y in EXHAUSTS:
        m.box((0, y - 0.26, z + 0.030), (0.44, y + 0.26, z + 0.062), U, 0.0, tint=GREY, skip="-x")
        for q in (-0.21, 0.21):
            m.box((0.36, y + q - 0.03, z - 0.004), (0.42, y + q + 0.03, z + 0.031), U, 0.0, tint=DARK)
        m.lathe([(0.125, 0), (0.125, 0.012), (0.105, 0.014), (0.100, 0.0), (0.0, 0.0)], U, (0.20, y, z + 0.0625), (0, 0, 1), 20, 40, tint=SOOT)
    # Behind the front one a grating
    for y in np.arange(-2.08, -1.50, 0.055):
        m.box((0, y, z + 0.012), (0.42, y + 0.012, z + 0.034), U, 0.0, tint=SOOT, skip="-x")
    m.box((0.41, -2.09, z - 0.002), (0.425, -1.50, z + 0.036), U, 0.0, tint=SOOT)
    for y in np.arange(-1.30, 1.40, 0.27):
        strip(m, y, 0.42)


def eyes(m):
    """Lugs for lifting, at the ends of the roof."""
    for y, e in ((CAB_END + 0.06, 0.29), (-CAB_END - 0.06, 0.29), (JOINTS[0] - 0.012, 0.40), (JOINTS[1] + 0.012, 0.40)):
        for x in (-e, e):
            z = ROOF_TOP[1] - 0.002
            line = rounded([(x - 0.070, z), (x + 0.070, z), (x + 0.036, z + 0.066), (x - 0.036, z + 0.066)], [0, 0, 0.04, 0.04], 4)
            m.prism(line, U, (0, y + 0.007, 0), (1, 0, 0), (0, 0, 1), 0.014, holes=[circle(x, z + 0.036, 0.016, 10)], tint=GREY)


def trumpet(m, x, y, z, s, l, r):
    """A horn that sounds towards s * y."""
    m.lathe([(0.012, 0), (0.014, l * 0.5), (0.022, l * 0.72), (r * 0.62, l * 0.92), (r, l), (r * 0.93, l), (0.020, l * 0.70), (0, l * 0.68)], U, (x, y, z), (0, s, 0), 18, 60, tint=(0.40, 0.40, 0.39, 0.7))
    m.cyl((x, y - s * 0.055, z), (x, y + s * 0.02, z), 0.036, U, 12, tint=DARK, bevel=0.007)


def cab_top(m):
    """What stands on the roof of a cab, y < 0. [3] [4]"""
    from body import face, handle, roof_at as f, s_at
    for s in (-1, 1):
        x, y = s * 0.86, -7.36
        z = f(x, y)
        m.box((x - 0.05, y - 0.065, z - 0.02), (x + 0.05, y + 0.065, z + 0.010), U, 0.0, tint=GREY)
        m.box((x - 0.018, y - 0.020, z), (x + 0.018, y + 0.020, z + 0.065), U, 0.0, tint=GREY)
        # The long horn sounds to the front, the short one to the rear.
        trumpet(m, x, y + 0.03, z + 0.090, -1, 0.31, 0.074)
        trumpet(m, x - s * 0.07, y - 0.02, z + 0.075, 1, 0.21, 0.052)
        # Three strips to walk on along the vehicle on each side, and in the middle five across
        for q in (0.34, 0.49, 0.64):
            for y0, y1 in ((-7.66, -7.60), (-7.60, -7.40), (-7.40, -7.20)):
                k = [(s * q + d, w) for d, w in ((-0.025, y0), (0.025, y0), (0.025, y1), (-0.025, y1))]
                m.add([V(p, w, f(p, w) + 0.003) for p, w in k], U, tint=STRIP)
    for y in (-7.04, -6.90, -6.74, -6.57, -6.40):
        m.add([V(p, w, f(p, w) + 0.003) for p, w in ((-0.25, y - 0.025), (0.25, y - 0.025), (0.25, y + 0.025), (-0.25, y + 0.025))], U, tint=STRIP)
    # A white antenna on a plate, and a loop for lifting in the colour of the roof
    y = -7.29
    z = f(0, y)
    m.box((-0.085, y - 0.085, z - 0.01), (0.085, y + 0.085, z + 0.022), "paint", isl="roof_bar")
    m.lathe([(0.040, 0), (0.040, 0.012), (0.033, 0.020), (0.030, 0.140), (0.022, 0.152), (0, 0.155)], U, (0, y, z + 0.021), (0, 0, 1), 18, 45, tint=(0.70, 0.70, 0.66))
    handle(m, face, (-0.032, s_at(-7.60)), (0.032, s_at(-7.60)), 0.085, 0.009, isl="roof")


def build(m):
    a = Mesh()
    half(a)
    m.extend(a)
    m.extend(a, MIRROR_X)
    eyes(m)
