"""The skin of the class 111: the pointed front, the sides with grilles and windows, doors, lamps. The places are from [2] to [4] in
measures.py. All four corners of the body look the same.
"""
import math
import numpy as np
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
SILVER, WHITE = (0.42, 0.43, 0.45, 0.5), (0.62, 0.62, 0.60)
TRIM = (0.50, 0.50, 0.485, 0.35)  # the frame of the windscreens
PLATE = (0.44, 0.43, 0.41, 0.9)
YELLOW, RED = (0.70, 0.40, 0.01), (0.30, 0.010, 0.012)
S45 = math.sin(math.pi / 4)

# ---- The shape


def soft(t, w=0.022):
    """t where it is above 0, with a round bend."""
    return 0.5 * (t + math.sqrt(t * t + w * w))


def ridge(z):
    """The middle of the front."""
    return NOSE + 0.172 * soft(z - 1.85, 0.30) + 0.24 * soft(z - CREASE, 0.022) + 0.08 * max(1.30 - z, 0)


def plan(z, low=False):
    """The round corner at one height: its centre, its radius, half the width of the flat front, and where its ridge is."""
    a = float(np.interp(z, [0.8, 1.8, CREASE, EAVES], [1.435, 1.435, 1.420, 1.335])) + (LIP if low else 0.0)
    r = 0.30 if z < CREASE else 0.30 - 0.04 * (z - CREASE) / (EAVES - CREASE)
    y0 = ridge(z) - (0.006 if low else 0.0)
    x0 = a - r
    for _ in range(3):
        t = math.atan(BOW / x0)
        x0 = a - r * (1 - math.sin(t))
    return x0 - r * math.sin(t), y0 + BOW + r * math.cos(t), r, x0, y0


def front_y(x, z, low=False):
    cx, cy, r, x0, y0 = plan(z, low)
    x = abs(x)
    # Two flat halves that meet in a ridge, which is bent and not sharp
    return y0 + BOW * (math.sqrt(x * x + 0.02**2) - 0.02) / (math.sqrt(x0 * x0 + 0.02**2) - 0.02) if x < x0 else cy - math.sqrt(max(r * r - (x - cx) ** 2, 1e-9))


def front(x, z):
    return V(x, front_y(x, z), z)


def front_low(x, z):
    return V(x, front_y(x, z, True), z)


def corner(z, low=False):
    """Where the front ends and the side begins, in the middle of the round corner: x, y."""
    cx, cy, r, *_ = plan(z, low)
    return cx + r * S45, cy - r * S45


def side_x(y, z, low=False):
    """Half of the width."""
    y = -abs(y)
    wall = SIDE - 0.040 * soft(z - BELT) - 0.045 * (max(z - BEND, 0) / (EAVES - BEND)) ** 2
    if y > -CAB:
        return wall
    cx, cy, r, *_ = plan(z, low)
    t = math.atan((wall - cx - r) / (-CAB - cy))
    for _ in range(4):
        xe, ye = cx + r * math.cos(t), cy - r * math.sin(t)
        t = math.atan((wall - xe) / (-CAB - ye))
    if y < ye:
        return cx + math.sqrt(max(r * r - (y - cy) ** 2, 1e-9))
    return xe + (y - ye) * math.tan(t)


def wall(y, z):
    return V(side_x(y, z), y, z)


def skirt(y, z):
    return V(side_x(y, z, True), y, z)


def offset(f, d):
    """The same surface, d further out."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def both(m, build):
    a = Mesh()
    build(a)
    m.extend(a)
    m.extend(a, MIRROR_X)


def width(y):
    return side_x(y, 1.4, True)


# ---- Small things that several places have

def handle(m, f, a, b, d, r=0.0115, mat="paint", isl="front", n=8, tint=None):
    """A bent bar that stands out of a surface by d."""
    a, b = np.array(a), np.array(b)
    t = lambda k, h: offset(f, h)(*(a + (b - a) * k))
    k = min(0.25, 0.03 / max(np.linalg.norm(b - a), 1e-6))
    path = [t(0, 0), t(0, d * 0.7), t(k * 0.35, d * 0.93), t(k, d), t(0.5, d), t(1 - k, d), t(1 - k * 0.35, d * 0.93), t(1, d * 0.7), t(1, 0)]
    one = Mesh()
    one.tube(path, r, mat, n, caps=False, tint=tint)
    m.faces += [(p, w, a_, isl + "_bar" if mat == "paint" else None, c, uv) for p, w, a_, _, c, uv in one.faces]
    for q in (a, b):
        foot = Mesh()
        p = f(*q)
        foot.lathe([(r * 2.3, 0), (r * 2.3, 0.006), (r, 0.010)], mat, p, offset(f, 1.0)(*q) - p, 12, 40, tint=tint)
        m.faces += [(p, w, a_, isl + "_bar" if mat == "paint" else None, c, uv) for p, w, a_, _, c, uv in foot.faces]


def screw(m, f, a, b, r=0.009, tint=SILVER):
    p = f(a, b)
    m.lathe([(r, 0), (r * 0.8, 0.004), (0, 0.005)], U, p, offset(f, 1.0)(a, b) - p, 8, 60, tint=tint)


def strip(m, f, line, w, h, mat=U, tint=TRIM, closed=True):
    """A flat bright strip along a line on a surface: w wide to the inside, h high."""
    g = offset(f, h)
    a, b = np.array(ccw(line)), np.array(inset(line, w))
    n = len(a)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        m.add([g(*a[i]), g(*a[j]), g(*b[j]), g(*b[i])], mat, tint=tint)
        for p, q in ((a, 1), (b, -1)):
            e = [f(*p[i]), f(*p[j]), g(*p[j]), g(*p[i])]
            m.add(e if q > 0 else e[::-1], mat, tint=tint)


def dense(line, step):
    out = []
    for i in range(len(line)):
        a, b = np.array(line[i]), np.array(line[(i + 1) % len(line)])
        k = max(1, math.ceil(np.linalg.norm(b - a) / step))
        out += [tuple(a + (b - a) * t / k) for t in range(k)]
    return out


# ---- The front

PANE = (0.030, 1.055, 1.020, 2.800, 3.545)  # [4] inner edge, outer edge below and at the top, height
LAMPS = (0.880, 1.540, 0.088)  # [4] headlights: x, z, radius of the glass
TOP_LAMP = (0.0, 2.630)  # [4] the third one on the ridge, below the windscreens
NOTCH = (1.070, 1.320)  # [4] the opening for the buffers in the lower part: half of its width, upper edge
STEP = (-5.930, 1.400, -5.350, 1.715)  # [3] the hollow for the feet below a door


def panes():
    i, b, t, z0, z1 = PANE
    a = rounded([(i, z0), (b, z0), (t, z1), (i, z1)], [0.02, 0.10, 0.10, 0.02], 6)
    return [a, [(-x, z) for x, z in a[::-1]]]


def across(z, low=False):
    """Places across the front where it bends."""
    cx, cy, r, x0, y0 = plan(z, low)
    return (0.0, 0.018, 0.05, 0.16, 0.32, 0.50, 0.68, 0.86, 1.0, x0, *(cx + r * math.sin(math.radians(a)) for a in (10, 18, 27, 36)))


# Heights of the points in the round corners, the same for front and side. Where two pieces meet both need the same points, or there are gaps.
CREASES = [2.655, 2.680, 2.697, 2.710, 2.720, 2.730, 2.745]
CORNER = [SOLE, *np.linspace(1.86, 2.60, 7), *CREASES, *np.linspace(2.82, EAVES, 9)]


def nose(m):
    import roof
    zs = [z for z in CORNER if z not in CREASES[1:-1]]
    glass = panes()
    lamp_holes = [circle(s * LAMPS[0], LAMPS[1], LAMPS[2] + 0.004, 26) for s in (-1, 1)]
    a, b = 2.655, 2.745
    ts = np.array([-1, -0.985, -0.965, -0.94, -0.91, -0.87, -0.80, -0.65, -0.45, -0.22, -0.03, 0, 0.03, 0.22, 0.45, 0.65, 0.80, 0.87, 0.91, 0.94, 0.965, 0.985, 1])
    edge = lambda z, low=False: [(t * corner(z, low)[0], z) for t in ts[1:-1]]
    for lo, hi, holes in ((SOLE, a, []), (b, EAVES, glass)):
        row = [lo] + [z for z in zs if lo + 0.01 < z < hi - 0.01] + [hi]
        right = [(corner(z)[0], z) for z in row]
        above = [(roof.section(t)[0] * corner(hi)[0], hi) for t in roof.ACROSS[1:-1]] if hi == EAVES else edge(hi)
        line = [(-x, z) for x, z in right[::-1]] + edge(lo) + right + above[::-1]
        extra = [(s * x, z) for z in row[1:-1] for x in across(z) for s in ((-1, 1) if x else (1,)) if not any(inside((s * x, z), h) or distance((s * x, z), h) < 0.025 for h in holes)]
        m.surface(front, line, "paint", holes=holes, isl="front", step=(9, 9), extra=extra)
    # The crease is a net of its own, in which its light stays even.
    net = [[(t * corner(z)[0], z) for z in CREASES] for t in ts]
    m.grid([[front(*q) for q in r] for r in net], "paint", isl="front", normals=np.array([[unit(offset(front, 1.0)(*q) - front(*q)) for q in r] for r in net]))
    # The lower part with the opening for the buffers
    low = [LOW, 1.00, 1.16, 1.32, 1.45, 1.60, SOLE]
    right = [(corner(z, True)[0], z) for z in low]
    w, h = NOTCH
    notch = [(w, LOW)] + [p for p in rounded([(w, LOW - 1.0), (w, h), (-w, h), (-w, LOW - 1.0)], [0, 0.11, 0.11, 0], 6) if p[1] > LOW] + [(-w, LOW)]
    full = []
    for p, q in zip(notch, notch[1:]):
        k = max(1, math.ceil(math.dist(p, q) / 0.16))
        full += [(p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k) for i in range(k)]
    notch = full + [notch[-1]]
    line = [(-x, z) for x, z in right[::-1]] + notch[::-1] + right + edge(SOLE, True)[::-1]
    extra = []
    for z in low[1:-1]:
        for x in across(z, True):
            for s in (-1, 1) if x else (1,):
                q = (s * x, z)
                if (z > h + 0.03 or x > w + 0.03) and not any(inside(q, c) or distance(q, c) < 0.03 for c in lamp_holes):
                    extra.append(q)
    m.surface(front_low, line, "paint", holes=lamp_holes, isl="front", step=(9, 9), extra=extra)
    for p, q in zip(notch, notch[1:]):
        f = [front_low(*p), front_low(*q), front_low(*q) + V(0, 0.09, 0), front_low(*p) + V(0, 0.09, 0)]
        m.add(f if newell(np.array(f)) @ V(-(p[0] + q[0]), 0, 1.0 - (p[1] + q[1]) / 2) > 0 else f[::-1], "paint", isl="front")
    # The edge where it stands out
    top = [(t * corner(SOLE, True)[0], t * corner(SOLE)[0]) for t in ts]
    for (a0, b0), (a1, b1) in zip(top, top[1:]):
        m.add([front_low(a0, SOLE), front_low(a1, SOLE), front(b1, SOLE + 0.004), front(b0, SOLE + 0.004)], "paint", isl="front")
    for p in glass:
        pane(m, front, p, 0.014)
    frame_of_panes(m)
    for s in (-1, 1):
        headlight(m, front_low(s * LAMPS[0], LAMPS[1]))
    top_lamp(m)
    # Bars and holders [4]
    handle(m, front, (0.530, 2.510), (0.930, 2.510), 0.060, 0.0125)
    handle(m, front, (-0.500, 2.330), (-0.500, 2.600), 0.060, 0.0125)
    handle(m, front, (1.215, 1.700), (1.215, 2.050), 0.070, 0.0125)
    handle(m, front_low, (-1.000, 1.690), (-0.690, 1.690), 0.060, 0.0125)
    for x in (-0.360, 0.400):
        # Sockets for the lamps of a signal at the end of the train
        c = front(x, 2.640)
        m.box(c + V(-0.050, -0.020, -0.055), c + V(0.050, 0.03, 0.055), "paint", 0.008, isl="front_bar")
        m.box(c + V(-0.036, -0.060, -0.062), c + V(0.036, -0.018, 0.045), U, 0.010, tint=(0.46, 0.46, 0.44))
        m.box(c + V(-0.024, -0.0615, -0.020), c + V(0.024, -0.059, -0.008), U, tint=(0.45, 0.06, 0.03))
        m.tube([front(x + 0.07 * (1 if x > 0 else -1), 2.740) + V(0, -d, -h) for d, h in ((0.0, 0), (0.035, 0.01), (0.040, 0.06), (0.060, 0.085))], 0.007, U, 6, tint=(0.15, 0.03, 0.03))
    for s in (-1, 1):
        wiper(m, s)
    # The gutter above the windscreens
    at = [(-1.165, 3.500), (-1.155, 3.560), (-1.115, 3.612), (-1.04, 3.634), (-0.7, 3.648), (-0.3, 3.658), (0, 3.664)]
    at += [(-x, z) for x, z in at[-2::-1]]
    m.tube([offset(front, 0.010)(*q) for q in at], 0.011, "rubber", 7)
    # A small screw in the middle above the opening
    c = front_low(0.25, 1.360)
    m.lathe([(0.014, 0), (0.014, 0.03), (0.010, 0.04), (0, 0.04)], U, c, (0, -1, 0), 8, 40, tint=DARK)


def frame_of_panes(m):
    """Both windscreens lie in one frame of light metal with a post on the ridge."""
    i, b, t, z0, z1 = PANE
    outer = dense(rounded([(-b - 0.050, z0 - 0.044), (b + 0.050, z0 - 0.044), (t + 0.050, z1 + 0.042), (-t - 0.050, z1 + 0.042)], 0.14, 8), 0.16)
    outer = [p for p in outer if abs(p[0]) > 0.02]
    k = next(j for j in range(len(outer)) if outer[j][0] < 0 < outer[j - len(outer) + 1][0])
    outer = outer[:k + 1] + [(0.0, outer[k][1])] + outer[k + 1:]
    k = next(j for j in range(len(outer)) if outer[j][0] > 0 > outer[(j + 1) % len(outer)][0])
    outer = outer[:k + 1] + [(0.0, outer[k][1])] + outer[k + 1:]
    strip(m, front, outer, 0.044, 0.013)
    zs = np.linspace(z0 - 0.008, z1 + 0.006, 9)
    g = offset(front, 0.014)
    rows = [[front(-0.030, z), g(-0.030, z), g(0, z) + V(0, -0.004, 0), g(0.030, z), front(0.030, z)] for z in zs]
    for c in range(4):
        m.grid(np.array([r[c:c + 2] for r in rows]), U, tint=TRIM, flip=True)


def wiper(m, s):
    g = lambda x, z, d: offset(front, d)(s * x, z)
    c = g(0.850, 2.700, 0.0)
    m.box(c + V(-0.032, -0.006, -0.030), c + V(0.032, 0.02, 0.030), "paint", isl="front_bar")
    m.cyl(c, g(0.850, 2.715, 0.055), 0.017, "rubber", 10, bevel=0.0)
    a, b = g(0.850, 2.715, 0.055), g(0.975, 3.140, 0.055)
    mid = a + (b - a) * 0.42
    m.cyl(a - (b - a) * 0.06, mid, 0.017, "rubber", 8, r2=0.012)
    m.cyl(mid, b, 0.0055, "rubber", 6)
    m.cyl(g(0.885, 2.720, 0.045), g(0.985, 3.08, 0.045), 0.0045, "rubber", 5)
    m.tube([g(0.990, z, 0.022) for z in (2.860, 3.02, 3.20, 3.36, 3.500)], [0.006, 0.010, 0.012, 0.010, 0.006], "rubber", 6)
    m.cyl(b, g(0.990, 3.17, 0.03), 0.008, "rubber", 6)


def pane(m, f, hole, w, frame="rubber", tint=None):
    """A window in a rubber seal that bulges a little."""
    hole = ccw(dense(hole, 0.30))
    mid, inner = inset(hole, w), inset(hole, w * 1.9)
    rings = [[offset(f, h)(*q) for q in l] for h, l in ((0.0, hole), (0.012, inset(hole, w * 0.35)), (0.012, mid), (-0.006, inner))]
    m.grid(np.array(rings), frame, closed_v=True, flip=True, tint=tint)
    m.surface(offset(f, -0.006), inner, "glass", step=(0.25, 0.25))
    m.rim(offset(f, -0.006), inner, "rubber", 0.05)


def lamp(m, c, glass, r, axis=(0, -1, 0)):
    """A round lamp: a ring of chrome, a lens with fine grooves, and the bulb behind it."""
    ax = V(*axis)
    m.lathe([(r + 0.020, -0.002), (r + 0.019, 0.012), (r + 0.010, 0.022), (r - 0.002, 0.018), (r - 0.006, 0.004), (r - 0.006, -0.03)], "metal", c, ax, 30, 50)
    if glass == "light_tail":
        m.lathe([(r - 0.005, 0.004), (r * 0.8, 0.014), (r * 0.5, 0.022), (r * 0.25, 0.026), (0, 0.027)], glass, c, ax, 26, 60)
        return
    # A mirror, the bulb in it, and clear glass
    m.lathe([(r - 0.005, 0.0)] + [(r * k, -0.085 * (1 - k * k)) for k in (0.84, 0.64, 0.42, 0.2)] + [(0, -0.085)], "metal", c, ax, 24, 60)
    m.lathe([(0.016, -0.080), (0.016, -0.050), (0.030, -0.028), (0.030, -0.014), (0.018, 0.0), (0, 0.004)], "light_head", c, ax, 14, 60)
    m.lathe([(r - 0.005, 0.005), (r * 0.7, 0.016), (r * 0.35, 0.022), (0, 0.024)], "lamp_glass", c, ax, 24, 60)


def headlight(m, c):
    """White above, with the small red light for the end of the train inside."""
    r = LAMPS[2]
    lamp(m, c, "light_head", r)
    for a in (-0.030, 0.030):
        m.lathe([(0.020, -0.030), (0.020, -0.012), (0.012, -0.006), (0, -0.005)], "light_tail", c + V(a, 0, -0.046), (0, -1, 0), 10, 60)


def top_lamp(m):
    x, z = TOP_LAMP
    c = V(x, ridge(z) - 0.100, z)
    m.lathe([(0.122, -0.30), (0.122, -0.012), (0.116, 0.004), (0.104, 0.008)], "paint", c, (0, -1, 0), 30, 40, isl="front_bar")
    lamp(m, c + V(0, 0.002, 0), "light_head", 0.098)


# ---- The sides. All places are those of the end with y < 0; the other one is the same turned round and mirrored

GRILLES = [(-4.990, -3.770), (-3.730, -2.530), (2.530, 3.730), (3.770, 4.990)]  # [3]
GRILLE_Z = 2.790, 3.550  # [3]
WINDOWS = [(-1.740, -0.640), (-0.550, 0.550), (0.640, 1.740)]  # [3]
WIN_Z = 2.795, 3.480  # [3]
CAB_WINDOW = (-6.750, 2.875, -6.150, 3.530)  # [3] y, z, y, z


def foot(y):
    """The lower edge of the side."""
    return float(np.interp(abs(y), (-DROP[1], -DROP[0]), (BOTTOM, LOW)))


def mirrored(line):
    return [(-y, z) for y, z in line[::-1]]


def sides(m):
    both(m, side)


def inlets_of(s):
    """Inlets with slats in the texture: y, z, y, z, and whether they are dark."""
    return [((a + 0.045, GRILLE_Z[0] + 0.050, b - 0.045, GRILLE_Z[1] - 0.050), True) for a, b in GRILLES]


def side(m):
    import roof
    zs = [SOLE] + list(np.linspace(1.86, 2.60, 6)) + [2.69, BELT, 2.81] + list(np.linspace(2.95, BEND, 4)) + [3.47, 3.52, 3.57, EAVES]
    at = lambda z, k: (k * -corner(z)[1], z)
    # Along its edges it needs points where the cabs get narrower.
    edge = lambda z: [corner(z)[1] + d for d in (0.03, 0.07, 0.12, 0.17, 0.24, 0.36, 0.55, 0.80, 1.05, 1.30)] + [-CAB, 0.0]
    top, base = ([(y, z) for y in ys] + [(-y, z) for y in ys[-2::-1]] for z, ys in ((EAVES, [corner(EAVES)[1] + d for d in roof.BEHIND[1:]] + [0.0]), (SOLE, edge(SOLE))))
    line = [at(z, -1) for z in CORNER[::-1]] + base + [at(z, 1) for z in CORNER] + top[::-1]
    door = rounded(rect(*DOOR), [0.02, 0.02, 0.085, 0.085], 5)
    doors = [door, mirrored(door)]
    vents = [rect(a, GRILLE_Z[0], b, GRILLE_Z[1], 0.02, 2) for a, b in GRILLES]
    wins = [rect(a, WIN_Z[0], b, WIN_Z[1], 0.095, 5) for a, b in WINDOWS]
    cab = rounded(rect(*CAB_WINDOW), 0.100, 6)
    cabs = [cab, mirrored(cab)]
    holes = [dense(h, 0.25) for h in doors + vents + wins + cabs]
    extra = []
    free = lambda q, d: not any(inside(q, h) or distance(q, h) < d for h in holes)
    for z in zs[1:-1]:
        for k in (-1, 1):
            b = corner(z)[1]
            for d in (0.03, 0.07, 0.12, 0.17, 0.24, 0.36, 0.55, 0.80, 1.05, 1.30):
                q = (k * (b + d), z)
                if free(q, 0.03):
                    extra.append(q)
    for z in zs[6:-1]:
        extra += [(y, z) for y in np.arange(-6.0, 6.01, 0.40) if free((y, z), 0.02)]
    m.surface(wall, line, "paint", holes=holes, isl="side", step=(0.9, 0.9), extra=extra)
    lower(m)
    for h in wins:
        pane(m, wall, h, 0.022)
    for h in vents:
        vent(m, h)
    for h in cabs:
        pane(m, wall, h, 0.022)
    for d, k in zip(doors, (1, -1)):
        way_in(m, d, k)
    # Gutters above the doors
    a, b, z = GUTTER
    for k in (1, -1):
        line = [(a - 0.035, z - 0.075), (a - 0.020, z - 0.030), (a + 0.030, z), *((y, z) for y in np.linspace(a + 0.4, b, 4))]
        m.tube([offset(wall, 0.006)(k * y, h) for y, h in line], 0.010, "rubber", 6)


def lower(m):
    """The lower part, which hides the beams, with the hollows for the feet below the doors."""
    zs = [LOW, 1.00, 1.16, 1.32, 1.45, 1.60, SOLE]
    n = len(zs)
    e = [(corner(z, True)[1], z) for z in zs]
    ys = [e[0][0] + d for d in (0.06, 0.13, 0.22, 0.34)]
    low = [(y, foot(y)) for y in [*ys, DROP[0], DROP[0] * 0.5 + DROP[1] * 0.5, DROP[1]]]
    high = [e[-1][0] + d for d in (0.06, 0.13, 0.22, 0.34, 0.6, 1.0)] + [-CAB]
    line = [*e[::-1], *low, *((-y, z) for y, z in low[::-1]), *((-y, z) for y, z in e), *((-y, SOLE) for y in high), *((y, SOLE) for y in high[::-1])]
    line = [p for i, p in enumerate(line) if math.dist(p, line[i - 1]) > 1e-3]
    hollow = rect(*STEP, 0.035, 3)
    holes = [hollow, mirrored(hollow)]
    extra = [(s * (corner(z, True)[1] + d), z) for z in zs[1:-1] for s in (-1, 1) for d in (0.05, 0.11, 0.18, 0.26, 0.4, 0.8, 1.2)]
    extra = [q for q in extra if q[1] > foot(q[0]) + 0.03]
    m.surface(skirt, line, "paint", holes=holes, isl="side", step=(0.9, 0.4), extra=extra)
    # The edge where it stands out at the cabs
    b0, b1 = corner(SOLE, True)[1], corner(SOLE)[1]
    along = [0, *high]
    for s in (-1, 1):
        for i in range(len(along) - 1):
            p = [(b0, b1) if i + j == 0 else (along[i + j],) * 2 for j in (0, 1)]
            q = [skirt(s * p[0][0], SOLE), skirt(s * p[1][0], SOLE), wall(s * p[1][1], SOLE + 0.004), wall(s * p[0][1], SOLE + 0.004)]
            m.add(q if newell(np.array(q))[2] > 0 else q[::-1], "paint", isl="side")
    for h in holes:
        y0, y1 = min(p[0] for p in h), max(p[0] for p in h)
        # Its back wall comes forward towards the sill
        m.rim(skirt, h, "paint", 0.10, isl="side")
        x = SIDE - 0.098
        q = [V(x, y0, STEP[1]), V(x, y1, STEP[1]), V(x, y1, STEP[3]), V(x, y0, STEP[3])]
        m.add(q, "paint", isl="side")
        m.box((SIDE - 0.10, y0 + 0.02, STEP[1] + 0.004), (SIDE + 0.030, y1 - 0.02, STEP[1] + 0.024), U, 0.0, tint=DARK)
        m.box((SIDE + 0.028, y0 + 0.02, STEP[1] + 0.002), (SIDE + 0.034, y1 - 0.02, STEP[1] + 0.028), "metal")


def vent(m, h):
    """An inlet in its frame of sheet metal: the slats are in the texture, see textures.grilles."""
    f = offset(wall, 0.014)
    inner = inset(h, 0.042)
    m.surface(f, h, "paint", holes=[inner], isl="side", step=(9, 9))
    m.rim(f, h, "paint", 0.016, isl="side", inward=False)
    m.rim(f, inner, "rubber", 0.040)
    g = lambda y, z: wall(y, z) - V(0.024, 0, 0)
    m.surface(g, inner, "paint", isl="side", step=(9, 0.25))
    y0, y1 = h[0][0], h[2][0]
    for y in np.linspace(min(p[0] for p in h) + 0.10, max(p[0] for p in h) - 0.10, 4):
        for z in (GRILLE_Z[0] + 0.020, GRILLE_Z[1] - 0.020):
            screw(m, f, y, z, 0.007, tint=GREY)


def way_in(m, line, k):
    """A door with its handles, and the two long bars beside it."""
    m.rim(wall, line, "rubber", 0.024)
    leaf = dense(inset(line, 0.009), 0.25)
    y0, y1 = min(p[0] for p in line), max(p[0] for p in line)
    net = [((y0 + y1) / 2, z) for z in (2.0, 2.4, BELT, 3.1, BEND)]
    m.surface(offset(wall, -0.006), leaf, "paint", isl="side", step=(9, 9), extra=net)
    m.surface(offset(wall, -0.022), dense(line, 0.25), "rubber", holes=[dense(inset(line, 0.03), 0.25)], step=(9, 9))
    # The sill
    m.box((SIDE - 0.02, y0 + 0.02, DOOR[1] - 0.030), (SIDE + 0.022, y1 - 0.02, DOOR[1] - 0.006), "paint", isl="side_bar")
    # The lock is on the side towards the front.
    y = y0 + 0.050 if k > 0 else y1 - 0.050
    for z in (2.600, 1.970):
        x = side_x(y, z)
        m.prism(rounded([(y - 0.026, z - 0.145), (y + 0.026, z - 0.145), (y + 0.026, z + 0.075), (y - 0.026, z + 0.075)], 0.024, 4), "metal", (x - 0.006, 0, 0), (0, 1, 0), (0, 0, 1), 0.011, 0.0)
        m.cyl((x, y, z + 0.030), (x + 0.050, y, z + 0.030), 0.012, "metal", 10)
        m.tube([(x + 0.046, y, z + 0.030), (x + 0.052, y + k * 0.030, z + 0.030), (x + 0.052, y + k * 0.140, z + 0.028)], [0.011, 0.011, 0.009], "metal", 8)
        m.lathe([(0.014, 0), (0.013, 0.007), (0, 0.008)], "metal", (x + 0.004, y, z - 0.085), (1, 0, 0), 12, 40)
    for y in RAILS:
        y = k * y
        z0, z1 = 1.205, 3.060
        x0, x1 = side_x(y, 1.4, True), side_x(y, z1)
        x = max(x0, x1) + 0.060
        m.tube([(x0 - 0.01, y, z0), (x - 0.012, y, z0 + 0.004), (x, y, z0 + 0.030), (x, y, 2.1), (x, y, z1 - 0.020), (x, y, z1)], 0.0150, "metal", 10)
        m.box((x1 - 0.005, y - 0.022, z1 - 0.050), (x + 0.019, y + 0.022, z1 + 0.002), U, 0.006, tint=(0.34, 0.34, 0.33, 0.6))


def behind(m):
    """What is seen through the windows of the machine room: cupboards, pipes and a light wall, and the floor below it all."""
    pale, sheet = (0.30, 0.31, 0.27), (0.20, 0.21, 0.19)
    for s in (1, -1):
        a = Mesh()
        a.add([V(0.95, -5.0, 2.4), V(0.95, 5.0, 2.4), V(0.95, 5.0, 3.70), V(0.95, -5.0, 3.70)], U, tint=(0.10, 0.10, 0.09))
        a.box((0.98, -1.70, 2.4), (1.22, -0.78, 3.30), U, tint=pale)
        a.box((1.00, -0.50, 2.4), (1.12, 0.02, 3.42), U, tint=sheet)
        a.box((1.00, 0.60, 2.4), (1.30, 1.72, 3.08), U, tint=pale)
        a.add([V(1.226, -1.44, 2.92), V(1.226, -1.22, 2.92), V(1.226, -1.22, 3.20), V(1.226, -1.44, 3.20)], U, tint=(0.62, 0.62, 0.58))
        a.add([V(1.124, -0.36, 2.96), V(1.124, -0.12, 2.96), V(1.124, -0.12, 3.30), V(1.124, -0.36, 3.30)], U, tint=(0.62, 0.62, 0.58))
        ring = [V(1.16, 0.26 + 0.075 * math.cos(t), 3.02 + 0.075 * math.sin(t)) for t in np.arange(16) * math.pi / 8]
        a.tube(ring, 0.010, U, 6, closed=True, caps=False, tint=(0.40, 0.03, 0.02))
        a.cyl((0.96, 0.26, 3.02), (1.17, 0.26, 3.02), 0.016, U, 8, tint=(0.40, 0.03, 0.02))
        for y in (0.40, 0.48, -0.66):
            a.cyl((1.10, y, 2.4), (1.10, y, 3.68), 0.022, U, 8, tint=sheet)
        m.extend(a, None if s > 0 else TURN)
    z = BOTTOM + 0.05
    inner = lambda y: min(side_x(y, LOW, True), side_x(y, BOTTOM, True)) - 0.025
    m.add([V(-SIDE + 0.01, -6.1, z), V(-SIDE + 0.01, 6.1, z), V(SIDE - 0.01, 6.1, z), V(SIDE - 0.01, -6.1, z)], "rubber")
    for e in (-1, 1):
        ys = [6.1, -DROP[1], *np.linspace(6.4, -DROP[0], 4), 7.20, 7.42]
        for a, b in zip(ys, ys[1:]):
            q = [V(-inner(a), e * a, z), V(inner(a), e * a, z), V(inner(b), e * b, z), V(-inner(b), e * b, z)]
            m.add(q if e < 0 else q[::-1], "rubber")
            # The inside of the apron
            for s in (-1, 1):
                q = [V(s * inner(a), e * a, foot(a)), V(s * inner(b), e * b, foot(b)), V(s * inner(b), e * b, z), V(s * inner(a), e * a, z)]
                m.add(q if s * e > 0 else q[::-1], "rubber")


def end(m):
    nose(m)


def bulkheads(m):
    """The walls behind the cabs, which nobody can look past."""
    for e in (-1, 1):
        y = e * 5.02
        p = [V(s * (side_x(y, z) - 0.01), y, z) for s, zs in ((1, (1.2, 2.9, 3.6)), (-1, (3.6, 2.9, 1.2))) for z in zs]
        p = p[:3] + [V(0.9, y, 3.80), V(0, y, 3.85), V(-0.9, y, 3.80)] + p[3:]
        m.add(p, U, tint=(0.16, 0.17, 0.16))
        m.add([q + V(0, 0.01 * e, 0) for q in p[::-1]], U, tint=(0.16, 0.17, 0.16))
