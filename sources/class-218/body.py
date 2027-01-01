"""The skin of the class 218: front, sides with the long field of windows, doors, lamps. The places are from [3] and [4] in measures.py.

Both sides look alike when the vehicle is turned round, since the driver sits on the right in both cabs. Only the lower inlets differ.
"""
import math
import numpy as np
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
SILVER, WHITE = (0.42, 0.43, 0.45, 0.5), (0.62, 0.62, 0.60)
TRIM = (0.60, 0.60, 0.60, 0.9)  # the strips of bright metal
PLATE = (0.44, 0.43, 0.41, 0.9)  # the plate around the lamps
YELLOW, RED = (0.70, 0.40, 0.01), (0.30, 0.010, 0.012)
S45 = math.sin(math.pi / 4)

# ---- The shape


def soft(t, w=0.022):
    """t where it is above 0, with a round bend."""
    return 0.5 * (t + math.sqrt(t * t + w * w))


def lean(z, crease):
    return soft(z - crease) / (EAVES - crease)


def plan(z, k):
    """The round corner at one height: its centre, its radius, the angle where the front begins and the half width of the front there."""
    a, r = WIDE + (WIDE_TOP - WIDE) * k, 0.33 - 0.08 * k
    y0 = NOSE + (NOSE_TOP - NOSE) * k + (NOSE_LOW - NOSE) * min(max((CREASE - z) / (CREASE - SOLE), 0), 1.3)
    x0 = a - r
    for _ in range(3):
        t = math.atan(2 * BOW / x0)
        x0 = a - r * (1 - math.sin(t))
    return x0 - r * math.sin(t), y0 + BOW + r * math.cos(t), r, x0, y0


def front_y(x, z):
    cx, cy, r, x0, y0 = plan(z, lean(z, CREASE))
    x = abs(x)
    return y0 + BOW * (x / x0) ** 2 if x < x0 else cy - math.sqrt(max(r * r - (x - cx) ** 2, 1e-9))


def front(x, z):
    return V(x, front_y(x, z), z)


def corner(z):
    """Where the front ends and the side begins, in the middle of the round corner: x, y."""
    cx, cy, r, *_ = plan(z, lean(z, CREASE))
    return cx + r * S45, cy - r * S45


def side_x(y, z):
    """Half of the width."""
    y = -abs(y)
    k = lean(z, BELT)
    wall = SIDE + (SIDE_TOP - SIDE) * k
    if y > -CAB:
        return wall
    b = corner(z)[1]
    k = lean(z, CREASE + (BELT - CREASE) * smooth(0, 1, (y - b) / 1.25))
    wall = SIDE + (SIDE_TOP - SIDE) * k
    cx, cy, r, *_ = plan(z, k)
    t = math.atan((wall - cx - r) / (-CAB - cy))
    for _ in range(3):
        xe, ye = cx + r * math.cos(t), cy - r * math.sin(t)
        t = math.atan((wall - xe) / (-CAB - ye))
    if y < ye:
        return cx + math.sqrt(max(r * r - (y - cy) ** 2, 1e-9))
    return xe + (y - ye) * math.tan(t)


def wall(y, z):
    return V(side_x(y, z), y, z)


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
    return side_x(y, 1.4)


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

PANE = (0.066, 0.930, 1.085, 2.935, 3.500)  # [4] inner edge, outer edge at the top and below, height
LAMPS = (1.085, 1.605, 1.962)  # [4] the plate: half of its width, lower and upper edge
GRILLE = (0.500, 0.150)  # [4] half of its width and height
LAMP_X = (0.655, 0.930)  # [4] tail light, headlight
LAMP_Z = 1.783
TOP_LAMP = (0.0, -6.985, 3.790)


def panes():
    i, t, b, z0, z1 = PANE
    a = rounded([(i, z0), (b, z0), (t, z1), (i, z1)], [0.09, 0.12, 0.12, 0.11], 6)
    return [a, [(-x, z) for x, z in a[::-1]]]


def nose(m):
    zs = [SOLE] + list(np.linspace(1.70, 2.60, 7)) + [2.625, 2.645, 2.66, 2.675, 2.70] + list(np.linspace(2.78, EAVES, 9))
    right = [(corner(z)[0], z) for z in zs]
    line = [(-x, z) for x, z in right[::-1]] + right
    plate = rounded([(-LAMPS[0], LAMPS[1]), (LAMPS[0], LAMPS[1]), (LAMPS[0], LAMPS[2]), (-LAMPS[0], LAMPS[2])], 0.176, 9)
    glass = panes()
    extra = []
    for z in zs[1:-1]:
        cx, cy, r, x0, y0 = plan(z, lean(z, CREASE))
        for s in (-1, 1):
            for x in (0.13, 0.25, 0.40, 0.55, 0.70, 0.85, 1.0, x0, *(cx + r * math.sin(math.radians(a)) for a in (18, 27, 36))):
                q = (s * x, z)
                if not any(inside(q, h) or distance(q, h) < 0.03 for h in (plate, *glass)):
                    extra.append(q)
    # The crease is a net of its own, in which its light stays even; above and below it the sheets with their holes
    a, b = 2.600, 2.725
    ts = np.array([-1, -0.985, -0.965, -0.94, -0.91, -0.87, -0.80, -0.65, -0.45, -0.22, 0, 0.22, 0.45, 0.65, 0.80, 0.87, 0.91, 0.94, 0.965, 0.985, 1])
    for lo, hi, holes in ((SOLE, a, [plate]), (b, EAVES, glass)):
        row = [lo] + [z for z in zs if lo + 0.01 < z < hi - 0.01] + [hi]
        right = [(corner(z)[0], z) for z in row]
        # Where they meet both have the same points, or there would be gaps in the round corners.
        edge = lambda z: [(t * corner(z)[0], z) for t in ts[1:-1]]
        line = [(-x, z) for x, z in right[::-1]] + (edge(lo) if lo == b else []) + right + (edge(hi)[::-1] if hi == a else [])
        m.surface(front, line, "paint", holes=holes, isl="front", step=(0.14, 0.30), extra=[q for q in extra if lo + 0.02 < q[1] < hi - 0.02])
    net = [[(t * corner(z)[0], z) for z in (a, 2.620, 2.635, 2.648, 2.660, 2.672, 2.685, 2.700, b)] for t in ts]
    m.grid([[front(*q) for q in r] for r in net], "paint", isl="front", normals=np.array([[unit(offset(front, 1.0)(*q) - front(*q)) for q in r] for r in net]))
    # Below the joint the frame goes round the front as one plate.
    low = [LOW, 1.05, 1.25, 1.45, SOLE]
    right = [(corner(z)[0], z) for z in low]
    xs = [(s * x, z) for z in low[1:-1] for s in (-1, 1) for x in (0.3, 0.6, 0.9, 1.10, 1.20, 1.26, 1.31)]
    m.surface(front, [(-x, z) for x, z in right[::-1]] + right, "paint", isl="front", step=(0.25, 0.3), extra=xs)
    for p in glass:
        pane(m, front, p, 0.022)
    lamp_plate(m, plate)
    # Bars and holders [4]
    handle(m, front, (-0.62, 2.862), (0.62, 2.862), 0.060, 0.0125)
    handle(m, front, (-0.775, 2.120), (-0.580, 2.450), 0.055, 0.0125)
    for s in (-1, 1):
        handle(m, front, (s * 1.125, 1.650), (s * 1.145, 1.975), 0.105, 0.0125)
        c = front(s * 0.395, 2.545)
        m.box(c + V(-0.030, -0.045, -0.060), c + V(0.030, 0.02, 0.060), U, 0.008, tint=(0.50, 0.50, 0.48))
        m.box(c + V(-0.022, -0.056, -0.050), c + V(0.022, -0.044, 0.030), U, 0.007, tint=(0.30, 0.30, 0.30))
        # The wiper hangs from above the windscreen
        wiper(m, s)
        c = front(s * 0.70, 2.908)
        m.cyl(c, c + V(0, -0.035, 0.012), 0.011, "rubber", 8)
    top_lamp(m)


def wiper(m, s):
    g = lambda x, z, d: offset(front, d)(s * x, z)
    a, b = g(0.56, 3.548, 0.055), g(0.43, 3.235, 0.050)
    m.cyl(g(0.56, 3.548, 0.0), g(0.56, 3.548, 0.075), 0.024, "rubber", 12, bevel=0.007)
    m.cyl(a, a + (b - a) * 0.55, 0.019, "rubber", 8, r2=0.014)
    m.cyl(a + (b - a) * 0.5, b, 0.011, "rubber", 8)
    m.cyl(g(0.60, 3.530, 0.045), g(0.47, 3.23, 0.042), 0.006, "rubber", 6)
    m.tube([g(x, z, 0.018) for x, z in ((0.465, 3.43), (0.445, 3.30), (0.425, 3.17), (0.415, 3.00))], [0.006, 0.013, 0.013, 0.006], "rubber", 6)


def pane(m, f, hole, w, frame="rubber", tint=None):
    """A window in a rubber seal that bulges a little."""
    hole = ccw(dense(hole, 0.30))
    mid, inner = inset(hole, w), inset(hole, w * 1.9)
    rings = [[offset(f, h)(*q) for q in l] for h, l in ((0.0, hole), (0.012, inset(hole, w * 0.35)), (0.012, mid), (-0.006, inner))]
    m.grid(np.array(rings), frame, closed_v=True, flip=True, tint=tint)
    m.surface(offset(f, -0.006), inner, "glass", step=(0.25, 0.25))
    m.rim(offset(f, -0.006), inner, "rubber", 0.05)


def lamp_plate(m, line):
    f = offset(front, 0.016)
    small = inset(line, 0.003)
    w, h = GRILLE
    grille = rounded([(-w, LAMP_Z - h), (w, LAMP_Z - h), (w, LAMP_Z + h), (-w, LAMP_Z + h)], h * 0.98, 8)
    hole = inset(grille, 0.040)
    lamps = [circle(s * x, LAMP_Z, 0.096, 26) for s in (-1, 1) for x in LAMP_X]
    m.surface(f, small, U, holes=[hole, *lamps], step=(0.15, 0.2), tint=PLATE)
    m.rim(f, small, U, 0.03, tint=PLATE, inward=False)
    strip(m, f, grille, 0.036, 0.012, tint=PLATE)
    # Behind it wire, and two bars across
    m.rim(f, hole, "rubber", 0.05)
    g = offset(front, -0.030)
    x0, x1, z0, z1 = -w, w, LAMP_Z - h, LAMP_Z + h
    n = 10
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        m.add([g(a, z0), g(b, z0), g(b, z1), g(a, z1)], "wire", uv=[(a / 0.12, z0 / 0.12), (b / 0.12, z0 / 0.12), (b / 0.12, z1 / 0.12), (a / 0.12, z1 / 0.12)])
    for z in (LAMP_Z - 0.052, LAMP_Z + 0.060):
        m.tube([offset(front, 0.004)(x, z) for x in np.linspace(-w + 0.06, w - 0.06, 9)], 0.007, U, 6, tint=TRIM)
    for s in (-1, 1):
        for x in (0.17, 0.52, 0.85):
            for z in (LAMPS[1] + 0.022, LAMPS[2] - 0.022):
                screw(m, f, s * x, z)
        for x, glass in zip(LAMP_X, ("light_tail", "light_head")):
            c = f(s * x, LAMP_Z)
            lamp(m, c, glass, 0.096)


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


def top_lamp(m):
    """The third headlight in its housing on the edge of the roof."""
    c = V(*TOP_LAMP)
    m.lathe([(0.150, -0.55), (0.152, -0.02), (0.146, 0.020), (0.128, 0.028), (0.118, 0.010)], U, c, (0, -1, 0), 30, 40, tint=(0.07, 0.072, 0.075))
    lamp(m, c + V(0, -0.004, 0), "light_head", 0.108)


# ---- The sides. All places are those of the side x > 0 with cab 1 at y < 0

SLATS = [(-3.273, -2.514), (-2.338, -1.312), (-0.509, 0.665), (0.889, 2.094)]  # [3] inlets between the windows
WINDOWS = [(-4.886, -4.099), (-3.879, -3.443), (-1.136, -0.709), (2.705, 3.497)]  # [3]
WIN_Z = 2.955, 3.510  # [3]
LOW_Z = 1.765, 2.510  # [3]
LOWER = {1: [(-4.904, -4.154), (-3.273, -2.537), (-0.463, 0.656), (0.950, 2.080), (2.785, 3.497)],  # [3]
         # The other side, from "218 834-0 Stuttgart Hbf.jpg" and "DB AG Baureihe 218 440-6 (3).jpg": good to about 15 cm
         -1: [(-4.820, -4.180), (-3.940, -3.480), (-3.160, -2.290), (-2.170, -1.300), (1.020, 1.680)]}
FUEL = (2.004, 1.400)  # [3] where the tank is filled
CAB_WINDOW = [(-6.955, 2.955), (-6.262, 2.955), (-6.262, 3.515), (-6.640, 3.515), (-6.800, 3.400)]  # [3] on the left side of a cab
CAB_WINDOW_R = [(5.378, 2.955), (6.925, 2.955), (6.680, 3.515), (5.378, 3.515)]  # [3] on the right side


def foot(y):
    """The lower edge of the side."""
    a = abs(y)
    return BOTTOM + (LOW - BOTTOM) * smooth(-DROP[1], -DROP[0], a)


def sides(m):
    for s in (1, -1):
        a = Mesh()
        side(a, s)
        m.extend(a, None if s > 0 else TURN)


def inlets_of(s):
    """Inlets with slats in the texture, with cab 1 at y < 0 also for the other side: y, z, y, z, and whether they are dark."""
    turned = lambda r: r if s > 0 else (-r[2], r[1], -r[0], r[3])
    return [(turned((a, LOW_Z[0], b, LOW_Z[1])), False) for a, b in LOWER[s]] + [(turned((a + 0.045, WIN_Z[0] + 0.040, b - 0.045, WIN_Z[1] - 0.040)), True) for a, b in SLATS]


def side(m, s):
    zs = [SOLE] + list(np.linspace(1.75, 2.60, 6)) + [2.63, 2.66, 2.69] + list(np.linspace(2.78, EAVES, 8))
    at = lambda z, k: (k * -corner(z)[1], z)
    line = [at(z, -1) for z in zs[::-1]] + [at(z, 1) for z in zs]
    doors = [rect(*DOOR, 0.02, 2), rect(-DOOR_FAR[0] - 0.522 + 0.0, DOOR_FAR[1], -DOOR_FAR[0], DOOR_FAR[3], 0.02, 2)]
    doors[1] = rect(4.231, DOOR_FAR[1], 4.753, DOOR_FAR[3], 0.02, 2)
    high = [rect(a, WIN_Z[0], b, WIN_Z[1], 0.11, 5) for a, b in SLATS]
    wins = [rect(a, WIN_Z[0], b, WIN_Z[1], 0.11, 5) for a, b in WINDOWS]
    cabs = [rounded(CAB_WINDOW, [0.07, 0.09, 0.09, 0.10, 0.06], 5), rounded(CAB_WINDOW_R, [0.09, 0.10, 0.10, 0.09], 5)]
    low = [rect(a, LOW_Z[0], b, LOW_Z[1], 0.035, 3) for a, b in LOWER[s]]
    holes = doors + high + wins + cabs + low
    extra = []
    for z in zs[1:-1]:
        for k in (-1, 1):
            b = corner(z)[1]
            for d in (0.05, 0.11, 0.18, 0.26, 0.36, 0.55, 0.80, 1.05, 1.30):
                q = (k * -(b + d) if k > 0 else b + d, z)
                if not any(inside(q, h) or distance(q, h) < 0.03 for h in holes):
                    extra.append(q)
    for z in (BELT - 0.03, BELT, BELT + 0.03):
        extra += [(y, z) for y in np.arange(-5.9, 5.91, 0.45) if not any(inside((y, z), h) or distance((y, z), h) < 0.02 for h in holes)]
    m.surface(wall, line, "paint", holes=holes, isl="side", step=(0.9, 0.9), extra=extra)
    frame(m)
    for h in wins:
        pane(m, wall, h, 0.018)
    for h in high:
        pressed(m, h, 0.030, rubber=True)
    for h in low:
        pressed(m, h, 0.016)
        for y in np.linspace(min(p[0] for p in h) + 0.08, max(p[0] for p in h) - 0.08, 3):
            for z in (LOW_Z[0] - 0.012, LOW_Z[1] + 0.012):
                c = wall(y, z)
                m.box(c + V(-0.01, -0.022, -0.008), c + V(0.011, 0.022, 0.008), "paint", isl="side_bar")
    for h, posts in zip(cabs, ((-6.66,), (6.000, 6.600))):
        pane(m, wall, h, 0.017, U, TRIM)
        for y in posts:
            z0, z1 = WIN_Z[0] + 0.045, WIN_Z[1] - 0.045
            f = offset(wall, 0.0)
            m.tube([f(y, z0), f(y, (z0 + z1) / 2), f(y, z1)], 0.014, U, 6, tint=TRIM)
    for d, r in ((doors[0], RAILS[0]), (doors[1], (4.079, 4.881))):
        door(m, d, r)
    # The bright frame around the long field of windows, with its rivets
    y0, y1, z0, z1 = BAND
    line = dense(rect(y0, z0, y1, z1, 0.09, 6), 0.5)
    strip(m, wall, line, 0.022, 0.006)
    for y in np.arange(y0 + 0.25, y1, 0.34):
        for z in (z0 + 0.011, z1 - 0.011):
            screw(m, offset(wall, 0.006), y, z, 0.006, tint=DARK)
    # Gutter below the roof
    pts = [V(*corner(EAVES), EAVES)] + [V(side_x(y, EAVES), y, EAVES) for y in [corner(EAVES)[1] + d for d in (0.06, 0.13, 0.25, 0.5, 0.8)] + [-5.9, 5.9] + [-corner(EAVES)[1] - d for d in (0.8, 0.5, 0.25, 0.13, 0.06)]] + [V(corner(EAVES)[0], -corner(EAVES)[1], EAVES)]
    m.tube(pts, 0.014, U, 6, tint=GREY)


def frame(m):
    """The lower part, which hides the beams: with the steps below the doors and the filler for the fuel."""
    zs = list(np.linspace(LOW, SOLE, 5))
    top = [(-corner(SOLE)[1], SOLE), (corner(SOLE)[1], SOLE)]
    e = [(corner(z)[1], z) for z in zs[:-1]]
    ys = [-corner(LOW)[1] - d for d in (0.04, 0.09, 0.15, 0.22, 0.30)] + list(np.linspace(-DROP[0], -DROP[1], 12))
    low = [(y, foot(y)) for y in ys]
    line = [*e[::-1], *[(-y, z) for y, z in low], *low[::-1], *[(-y, z) for y, z in e], top[0], top[1]]
    line = [p for i, p in enumerate(line) if math.dist(p, line[i - 1]) > 1e-3]
    steps = [rect(a + 0.02, 1.300, b - 0.02, 1.530, 0.045, 3) for a, b in ((-5.985, -5.500), (4.290, 4.753))]
    fuel = circle(*FUEL, 0.100, 20)
    extra = [(s * (corner(z)[1] + d), z) for z in zs[1:-1] for s in (-1, 1) for d in (0.05, 0.11, 0.18, 0.26, 0.4, 0.8)]
    m.surface(wall, line, "paint", holes=[*steps, fuel], isl="side", step=(0.9, 0.3), extra=extra)
    # A small lip over the joint
    along = [*np.linspace(-7.36, -6.8, 8), -6.4, -CAB]
    along += [-y for y in along[::-1]]
    for y0, y1 in zip(along, along[1:]):
        a, b = wall(y0, SOLE), wall(y1, SOLE)
        m.add([a + V(0.008, 0, -0.006), b + V(0.008, 0, -0.006), b + V(0, 0, 0.006), a + V(0, 0, 0.006)], "paint", isl="side")
    for h in steps:
        m.rim(wall, h, "paint", 0.16, isl="side")
        y0, y1 = min(p[0] for p in h), max(p[0] for p in h)
        x = side_x((y0 + y1) / 2, 1.4)
        m.add([V(x - 0.158, y0, 1.28), V(x - 0.158, y1, 1.28), V(x - 0.158, y1, 1.55), V(x - 0.158, y0, 1.55)], U, tint=BLACK)
        m.box((x - 0.15, y0 + 0.01, 1.325), (x + 0.008, y1 - 0.01, 1.345), U, 0.0, tint=DARK)
    m.rim(wall, fuel, "rubber", 0.10)
    x = SIDE - 0.09
    m.lathe([(0.10, 0), (0.0, 0.001)], U, (x, *FUEL), (1, 0, 0), 16, tint=BLACK)
    m.lathe([(0.055, 0), (0.055, 0.05), (0.045, 0.06), (0, 0.06)], U, (x, *FUEL), (1, 0, 0), 14, 40, tint=(0.35, 0.02, 0.02))


def pressed(m, h, d, rubber=False):
    """An inlet: its slats are in the texture, see textures.grilles."""
    if rubber:
        seal = inset(h, 0.045)
        rings = [[offset(wall, e)(*q) for q in l] for e, l in ((0.0, h), (0.012, inset(h, 0.008)), (0.012, inset(h, 0.022)), (-0.004, inset(h, 0.034)))]
        m.grid(np.array(rings), "rubber", closed_v=True, flip=True)
        h = inset(h, 0.034)
    m.rim(wall, h, "rubber" if rubber else "paint", d, isl="side")
    g = lambda y, z: wall(y, z) - V(d, 0, 0)
    m.surface(g, h, "paint", isl="side", step=(9, 0.25))


def door(m, line, rails):
    """A door with its handles and the two bars beside it, which stand in hollows."""
    m.rim(wall, line, "rubber", 0.022)
    leaf = dense(inset(line, 0.008), 0.25)
    m.surface(offset(wall, -0.005), leaf, "paint", isl="side", step=(9, 0.3), extra=[((line[0][0] + line[-1][0]) / 2, z) for z in (BELT - 0.03, BELT, BELT + 0.03)])
    m.surface(offset(wall, -0.021), dense(line, 0.25), "rubber", holes=[dense(inset(line, 0.03), 0.25)], step=(9, 9))
    ys = [p[0] for p in line]
    y0, y1 = min(ys), max(ys)
    # The lock is on the side towards the cab.
    y = y0 + 0.030 if abs(y0) > abs(y1) else y1 - 0.030
    k = 1 if y == y0 + 0.030 else -1
    for z in (2.62, 2.00) if k > 0 else (2.62,):
        f = lambda a, b: wall(a, b)
        x = side_x(y, z)
        m.prism(rounded([(y - 0.024, z - 0.15), (y + 0.024, z - 0.15), (y + 0.024, z + 0.09), (y - 0.024, z + 0.09)], 0.022, 4), "metal", (x - 0.005, 0, 0), (0, 1, 0), (0, 0, 1), 0.010, 0.0)
        m.cyl((x, y, z + 0.05), (x + 0.055, y, z + 0.05), 0.013, "metal", 10)
        m.tube([(x + 0.050, y, z + 0.055), (x + 0.056, y, z + 0.02), (x + 0.056, y + k * 0.008, z - 0.05), (x + 0.048, y + k * 0.010, z - 0.10)], 0.011, "metal", 8)
    for y in rails:
        for z0, z1 in ((1.650, 2.880), (1.225, 1.560)):
            x0, x1 = side_x(y, z0), side_x(y, z1)
            mat, tint = ("metal", None) if z0 > 1.6 else (U, TRIM)
            m.tube([(x0 - 0.01, y, z0), (x0 + 0.040, y, z0 + 0.015), (x0 + 0.050, y, z0 + 0.05), (x1 + 0.050, y, z1 - 0.05), (x1 + 0.040, y, z1 - 0.015), (x1 - 0.01, y, z1)], 0.0145, mat, 10, tint=tint)
        for d in (-0.035, 0.035):
            for lo, hi in ((1.24, SOLE - 0.02), (SOLE + 0.02, 2.88)):
                a, b = wall(y + d, lo), wall(y + d, hi)
                m.add([a + V(0.002, -0.004, 0), a + V(0.002, 0.004, 0), b + V(0.002, 0.004, 0), b + V(0.002, -0.004, 0)], "paint", isl="side_bar")


def behind(m):
    """Dark walls behind the windows of the machine room, so that nobody looks through an empty body, and the floor below it."""
    for s in (1, -1):
        for y0, y1 in ((-5.0, 5.0),):
            x = SIDE_TOP - 0.16
            p = [V(x, y0, 2.6), V(x, y1, 2.6), V(x - 0.03, y1, 3.56), V(x - 0.03, y0, 3.56)]
            a = Mesh()
            a.add(p, U, tint=(0.045, 0.045, 0.042))
            m.extend(a, None if s > 0 else MIRROR_X)
    z = BOTTOM + 0.05
    inner = lambda y: min(side_x(y, LOW), side_x(y, BOTTOM)) - 0.025
    m.add([V(-SIDE + 0.01, -6.0, z), V(-SIDE + 0.01, 6.0, z), V(SIDE - 0.01, 6.0, z), V(SIDE - 0.01, -6.0, z)], "rubber")
    for e in (-1, 1):
        ys = [6.0, *np.linspace(6.25, 7.02, 7), 7.30]
        for a, b in zip(ys, ys[1:]):
            q = [V(-inner(a), e * a, z), V(inner(a), e * a, z), V(inner(b), e * b, z), V(-inner(b), e * b, z)]
            m.add(q if e < 0 else q[::-1], "rubber")
            # The inside of the apron
            for s in (-1, 1):
                q = [V(s * inner(a), e * a, foot(a)), V(s * inner(b), e * b, foot(b)), V(s * inner(b), e * b, z), V(s * inner(a), e * a, z)]
                m.add(q if s * e > 0 else q[::-1], "rubber")
        q = [V(-1.30, e * 7.34, LOW), V(1.30, e * 7.34, LOW), V(1.30, e * 7.34, z), V(-1.30, e * 7.34, z)]
        m.add(q if e > 0 else q[::-1], "rubber")
        q = [V(-1.30, e * 7.62, LOW + 0.002), V(1.30, e * 7.62, LOW + 0.002), V(1.30, e * 7.34, LOW + 0.002), V(-1.30, e * 7.34, LOW + 0.002)]
        m.add(q if e > 0 else q[::-1], "rubber")


def end(m):
    nose(m)


def bulkheads(m):
    """The walls behind the cabs, which nobody can look past."""
    for e in (-1, 1):
        y = e * 5.18
        p = [V(s * (side_x(y, z) - 0.01), y, z) for s, zs in ((1, (1.2, 2.9, 3.56)), (-1, (3.56, 2.9, 1.2))) for z in zs]
        p = p[:3] + [V(0.8, y, 3.90), V(0, y, 4.10), V(-0.8, y, 3.90)] + p[3:]
        m.add(p, U, tint=(0.16, 0.17, 0.16))
        m.add([q + V(0, 0.01 * e, 0) for q in p[::-1]], U, tint=(0.16, 0.17, 0.16))
