"""The room around the desk: lining, shelf, windows from inside, the emergency brake beside the windscreen, the wall behind, ceiling and seat.

The white lining, the pad with the red button and the slate grey below the desk are on the photo [a] of cab.py; the photo from the front
[3] shows the blind and the upper half of the wall behind the driver. What the desk hides there, the ceiling and the seat are estimates.
"""
import math
import numpy as np
from mathutils import Matrix
import cab
import nose
from measures import *
from scene import TILED
from shapes import *
from shell import offset, s_of, section
from sheet import COLOURS, WHITE

IN = 0.070  # the lining inside the skin
PLINTH = 0.09  # below the seat
inner = offset(nose.hood, -IN)


def around(z):
    """The lining at one height, from the back wall on the right around the front to the left: to the right of the middle, and forwards."""
    s = s_of(z)
    end = nose.a_side(BACK, z)
    side = np.linspace(end, 1.0, 5)[:-1]
    a = np.concatenate([-side, -np.linspace(1.0, 0.0, 22)[:-1], np.linspace(0.0, 1.0, 22), side[::-1]])
    return [(-float(p[0]), -float(p[1])) for p in (inner(t, s) for t in a)]


# ---- Small things

def band(m, at, line, profile, mat):
    """A ridge, a frame or a seal along a closed line. The profile has pairs: how far inside the line, and how high."""
    rows = [inset(line, d) for d, _ in profile]
    P = np.array([[at(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(rows[0]))])
    j = int(np.argmax([abs(b[0] - a[0]) for a, b in zip(profile, profile[1:])]))
    out = at(0, 0, 1) - at(0, 0, 0)
    m.grid(P, mat, closed_u=True, flip=np.cross(P[1][j] - P[0][j], P[0][j + 1] - P[0][j]) @ out < 0)


def flat(m, at, outline, h, mat, holes=()):
    pts, tris = triangulate(outline, holes)
    out = at(0, 0, 1) - at(0, 0, 0)
    for t in tris:
        q = np.array([at(*pts[i], h) for i in t])
        m.add(q if newell(q) @ out > 0 else q[::-1], mat)


def leaf(m, at, outline, h, mat, edge=0.004):
    """A flat piece with a round edge."""
    flat(m, at, inset(outline, edge), h, mat)
    band(m, at, outline, [(0, 0), (0, h - edge), (edge * 0.3, h - edge * 0.3), (edge, h)], mat)


def screw(m, at, u, v, r=0.0085, mat="sw_steel"):
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r, 0), (r * 0.85, r * 0.25), (r * 0.40, r * 0.36), (0, r * 0.05)], mat, o, out, 7, 60)


def rail(m, a, b, out, r=0.0125, mat="sw_steel", far=0.055):
    """A bar to hold on to, with round feet."""
    a, b, out = V(*a), V(*b), V(*out)
    e = unit(b - a)
    path = [a, a + out * far * 0.7, a + out * far * 0.93 + e * 0.012, a + out * far + e * 0.035, b + out * far - e * 0.035, b + out * far * 0.93 - e * 0.012, b + out * far * 0.7, b]
    m.tube(path, r, mat, 8, caps=False)
    for p in (a, b):
        m.lathe([(0.026, 0), (0.025, 0.004), (0.014, 0.006)], mat, p, out, 10, 50)


def bolt(m, at, u, v, r):
    """With a washer and six sides."""
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r * 1.35, 0), (r * 1.3, r * 0.2), (r * 0.9, r * 0.22)], "sw_steel", o, out, 8)
    m.lathe([(r, r * 0.2), (r, r * 0.75), (r * 0.8, r * 0.9), (0, r * 0.9)], "sw_steel", o, out, 6)


def handle(m, at, y, z):
    """A lever of steel on a long plate with the lock below it."""
    out = at(0, 0, 1) - at(0, 0, 0)
    plate = rounded(rect(y - 0.026, z - 0.115, y + 0.026, z + 0.095), 0.024, 6)
    leaf(m, at, plate, 0.0085, "sw_silver", 0.003)
    top = lambda a, b, d=0.0: at(a, b, d + 0.0085)
    for b in (-0.095, 0.075):
        screw(m, top, y, z + b, 0.0065, "sw_dark")
    c = z + 0.030
    m.lathe([(0.0175, 0), (0.0175, 0.004), (0.0125, 0.007), (0.0115, 0.020)], "sw_steel", top(y, c), out, 16, 50)
    # From the axle around the corner and along the door, thinner and rounded at its end
    path = [top(y, c, 0.018), top(y, c, 0.034), top(y + 0.004, c, 0.044), top(y + 0.014, c, 0.051), top(y + 0.030, c, 0.053), top(y + 0.075, c - 0.001, 0.052), top(y + 0.118, c - 0.004, 0.050), top(y + 0.130, c - 0.005, 0.0485), top(y + 0.1345, c - 0.005, 0.048)]
    m.tube(path, [0.0110, 0.0110, 0.0112, 0.0112, 0.0108, 0.0100, 0.0098, 0.0075, 0.0030], "sw_steel", 12)
    m.lathe([(0.0135, 0), (0.0130, 0.003), (0.0100, 0.0035), (0.0100, 0.002), (0, 0.002)], "sw_steel", top(y, z - 0.052), out, 16, 40)
    flat(m, top, rect(y - 0.0013, z - 0.059, y + 0.0013, z - 0.045), 0.0028, "sw_dark")


def cupboard(m, at, x0, x1, z0, z1, slots=None, columns=1):
    o = rect(x0, z0, x1, z1, 0.012, 3)
    band(m, at, inset(o, -0.005), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
    leaf(m, at, o, 0.016, "cab_lining", 0.005)
    top = lambda x, z, d=0.0: at(x, z, d + 0.016)
    for q in inset(rect(x0, z0, x1, z1), 0.028):
        screw(m, top, *q, 0.0075)
    for z in (z0 + (z1 - z0) * 0.2, z0 + (z1 - z0) * 0.8):
        # Turned by a quarter they open
        m.lathe([(0.019, 0), (0.019, 0.010), (0.016, 0.017), (0.0, 0.018)], "sw_black", top(x0 + 0.040, z), (0, -1, 0), 10, 40)
        cab.block(m, lambda a, b, d: top(x0 + 0.040 + a, z + b, 0.017 + d), (-0.0035, -0.015, 0), (0.0035, 0.015, 0.008), "sw_black")
    if slots:
        wide = (x1 - x0 - 0.16) / columns
        for c in range(columns):
            for i in range(int((slots[1] - slots[0]) / 0.018)):
                a, z = x0 + 0.08 + wide * c + 0.012, slots[0] + 0.018 * i
                # A slot, and the lip above it
                flat(m, top, [(a, z), (a + wide - 0.024, z), (a + wide - 0.024, z + 0.007), (a, z + 0.007)], 0.0008, "sw_dark")
                q = [top(a, z + 0.0125, 0.0002), top(a, z + 0.0055, 0.005), top(a + wide - 0.024, z + 0.0055, 0.005), top(a + wide - 0.024, z + 0.0125, 0.0002)]
                m.add(q if newell(np.array(q))[1] < 0 else q[::-1], "cab_lining")


def extinguisher(m, x, y):
    z = FLOOR + 0.06
    m.lathe([(0.0, 0.0), (0.060, 0.0), (0.070, 0.012), (0.071, 0.02), (0.071, 0.40), (0.066, 0.435), (0.048, 0.465), (0.022, 0.480), (0.022, 0.500), (0.0, 0.500)], "sw_red", (x, y, z), (0, 0, 1), 16, 50)
    m.lathe([(0.0715, 0.14), (0.0718, 0.145), (0.0718, 0.30), (0.0715, 0.305)], "sw_white", (x, y, z), (0, 0, 1), 16)
    m.box((x - 0.016, y - 0.016, z + 0.495), (x + 0.016, y + 0.016, z + 0.535), "sw_steel")
    m.box((x - 0.011, y - 0.10, z + 0.535), (x + 0.011, y + 0.02, z + 0.545), "sw_black")
    m.tube([(x, y - 0.012, z + 0.520), (x + 0.05, y - 0.03, z + 0.52), (x + 0.088, y - 0.03, z + 0.45), (x + 0.086, y - 0.03, z + 0.30), (x + 0.082, y - 0.03, z + 0.18)], 0.009, "sw_soft", 8)
    for h in (0.10, 0.36):
        m.lathe([(0.0735, h), (0.0745, h + 0.002), (0.0745, h + 0.023), (0.0735, h + 0.025)], "sw_soft", (x, y, z), (0, 0, 1), 16)
        m.box((x - 0.03, y + 0.06, z + h), (x + 0.03, y + 0.095, z + h + 0.025), "sw_soft")


# ---- Lining

def finer(line, step):
    """The outline with the points that `surface` adds to it, so that the edge of a hole follows the same curve."""
    out = []
    for a, b in zip(line, line[1:] + line[:1]):
        k = max(1, math.ceil(max(abs(b[i] - a[i]) / step[i] for i in (0, 1)) - 1e-6))
        out += [(a[0] + (b[0] - a[0]) * t / k, a[1] + (b[1] - a[1]) * t / k) for t in range(k)]
    return out


def screen_line(d):
    """The edge of the windscreen, d further in."""
    return nose.on_front(nose.dense(inset(ccw(nose.both_sides(nose._glass)), d)))


def lining(k):
    m = k.base
    top = s_of(CEILING + 0.03)
    step = (0.14, 0.16)
    for s in (-1, 1):
        zs = np.linspace(FLOOR, CEILING + 0.03, 12)
        # The corner at the height where the middle piece begins gives both the same points along their joint.
        line = [(s * nose.CUT, SHELF - 0.05), (s * nose.CUT, FLOOR)] + [(s * nose.a_side(BACK - 0.0, z), s_of(z)) for z in zs] + [(s * nose.CUT, top)]
        # The two panes beside the driver, each in its own opening with a dark strip around it
        panes = [[(s * a, b) for a, b in nose.on_side(g)] for g in (nose.FRONT_GLASS, nose.REAR_GLASS)]
        m.surface(inner, line, "cab_lining", holes=panes, step=step, flip=True)
        for g in panes:
            m.rim(offset(nose.hood, -0.048), g, "sw_grey", IN - 0.048 + 0.005)
            out = inset(ccw(g), -0.007)
            m.surface(offset(nose.hood, -IN - 0.004), out, "sw_grey", holes=[g], step=step, flip=True)
            m.rim(offset(nose.hood, -IN + 0.002), out, "sw_grey", 0.006, inward=False)
    c = nose.CUT
    glass, hole, seal = (screen_line(d) for d in (0.0, 0.004, 0.018))
    hole = finer(hole, step)
    m.surface(inner, [(-c, SHELF - 0.05), (c, SHELF - 0.05), (c, top), (-c, top)], "cab_lining", holes=[hole], step=step, flip=True)
    m.rim(offset(nose.hood, -0.016), hole, "cab_lining", IN - 0.016)
    m.surface(offset(nose.hood, -0.016), glass, "sw_soft", holes=[seal], step=step, flip=True)


def side_covers(k):
    """On both walls behind the driver's windows a flat cover with screws, and the outlet of the heating at the floor. Estimates."""
    m = k.base
    for s in (-1, 1):
        at = lambda y, z, d=0.0: V(s * (SIDE - IN - 0.001 - d), y, z)
        leaf(m, at, rounded(rect(-11.10, FLOOR + 0.62, -10.62, 2.72), 0.02, 3), 0.010, "cab_lining", 0.004)
        for q in inset(rect(-11.10, FLOOR + 0.62, -10.62, 2.72), 0.030):
            screw(m, lambda a, b, d=0.0: at(a, b, d + 0.010), *q, 0.0075)
        leaf(m, at, rounded(rect(-11.60, FLOOR + 0.09, -10.62, FLOOR + 0.40), 0.015, 3), 0.045, "cab_slate", 0.006)
        for i in range(9):
            flat(m, lambda a, b, d=0.0: at(a, b, 0.0455), rect(-11.54, FLOOR + 0.135 + 0.026 * i, -10.68, FLOOR + 0.147 + 0.026 * i), 0.0, "sw_dark")


def blind(k):
    """The roller blind above the windscreen, drawn down a little, and its cords. Its place is seen in the photo from the front."""
    m = k.base
    f = lambda x, z, d=0.0: offset(nose.hood, -IN - d)(nose.a_of(x, z), s_of(z))
    edge = lambda z: float(np.interp(z, (2.262, 2.62, 2.95, 3.25, 3.37), (0.540, 0.610, 0.655, 0.700, 0.712))) - 0.095
    for s in (-1, 1):
        m.tube([f(s * edge(z), z, 0.035) for z in np.linspace(2.42, 3.38, 7)], 0.0035, "sw_silver", 6)
    a, b = f(-edge(3.35), 3.410, 0.050), f(edge(3.35), 3.410, 0.050)
    m.cyl(a, b, 0.032, "sw_silver", 14)
    for p, d in ((a, a - b), (b, b - a)):
        m.lathe([(0.038, -0.004), (0.038, 0.014), (0.032, 0.018), (0, 0.018)], "sw_grey", p, d, 14)
    low = 3.300
    xs = np.linspace(-1, 1, 9)
    P = np.array([[f(x * (edge(z) - 0.004), z, 0.036) for z in (3.395, 3.350, low)] for x in xs])
    for flip in (False, True):
        m.grid(P, "cab_blind", flip=flip)
    m.tube([f(x * edge(low), low, 0.036) for x in xs], 0.009, "sw_silver", 8)
    cord = [f(-0.42, low, 0.040), f(-0.42, low - 0.07, 0.045)]
    m.tube(cord, 0.0015, "sw_soft", 4)
    m.lathe([(0.004, 0), (0.007, 0.004), (0.007, 0.022), (0, 0.026)], "sw_soft", cord[1], (0, 0, -1), 8)


def ceiling(k):
    m = k.base
    ring = [(-u, -v) for u, v in around(CEILING)]
    pts, tris = triangulate(ring)
    for t in tris:
        q = np.array([V(*pts[i], CEILING) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "cab_lining")
    down = lambda x, y, d=0.0: V(x, y, CEILING - d)
    for y0, y1 in ((-12.02, -11.62), (-11.58, -11.18)):
        o = rect(-0.62, y0, -0.18, y1, 0.015, 3)
        leaf(m, down, o, 0.006, "cab_holes", 0.003)
        for c in inset(rect(-0.62, y0, -0.18, y1), 0.022):
            screw(m, lambda a, b, d=0.0: down(a, b, d + 0.006), *c, 0.006)
    o = rect(0.22, -12.05, 0.52, -11.20, 0.02, 4)
    band(m, down, o, [(0, 0), (0, 0.012), (0.004, 0.016), (0.022, 0.016), (0.026, 0.010)], "sw_silver")
    flat(m, down, inset(o, 0.025), 0.0105, "sw_white")
    m.lathe([(0.055, 0), (0.055, 0.012), (0.048, 0.030), (0.030, 0.042), (0, 0.044)], "sw_white", down(0.0, -11.35), (0, 0, -1), 16, 40)


def pad(k, s):
    """A white pad with a round edge beside the windscreen, and on it a black plate with the button of the emergency brake [a]."""
    name = "right" if s < 0 else "left"
    z = 2.665
    a = 1.0
    while inner(a, z)[1] > -12.53:
        a -= 0.004
    a *= s
    e = 1e-3
    p = inner(a, z)
    up = unit(inner(a, z + e) - inner(a, z - e))
    right = unit(inner(a + e, z) - inner(a - e, z))
    if np.cross(right, up)[1] < 0:
        right = -right
    region = k.sheet.region(3010 if s < 0 else 3240, 560, -0.062, -0.095, 0.124, 0.190)
    f = cab.Frame(p, right, up, region)
    leaf(k.base, lambda u, v, h=0.0: f(u, v, h), rounded(rect(-0.088, -0.122, 0.088, 0.122), 0.035, 5), 0.030, "cab_lining", 0.012)
    g = cab.Frame(f(0, 0, 0.030), f.right, f.up, region)
    k.slab(k.base, g, rounded(rect(-0.058, -0.090, 0.058, 0.090), 0.005, 2), 0.0, 0.003, "black", layer=0)
    g = cab.Frame(g(0, 0, 0.003), f.right, f.up, region)
    for u in (-0.047, 0.047):
        for v in (-0.078, 0.078):
            region.screw(u, v)
    cab.button(k, g, 0.0, 0.050, f"button_window_{name}", "ring", lambda q: (q.stroke([(-0.006, -0.004), (-0.0045, 0.0045), (0.0045, 0.0045), (0.006, -0.004)], 0.0008, cab.INK, closed=True), q.stroke([(-0.0015, -0.0015), (0.0015, 0.0025)], 0.0007, cab.INK)), 0.0115)
    c = 0.0, -0.030
    k.base.lathe([(0.0300, 0), (0.0295, 0.004), (0.0170, 0.006), (0.0170, 0.014)], "sw_ring", g(*c), g.out, 24, 40)
    m = k.part(f"button_stop_{name}", g.stand(*c))
    m.lathe([(0.0140, 0.006), (0.0140, 0.020), (0.0215, 0.024), (0.0228, 0.030), (0.0222, 0.038), (0.0195, 0.0415), (0, 0.0425)], "sw_red", g(*c), g.out, 24, 40)


# ---- The wall behind the driver

def rear(k):
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    zs = np.linspace(FLOOR, CEILING, 10)
    wide = lambda z: section(s_of(z))[0] - IN + 0.01
    m.add([V(-wide(z), BACK, z) for z in zs[::-1]] + [V(wide(z), BACK, z) for z in zs], "cab_lining")
    f = m.faces.pop()
    m.faces.append(f if f[1][0][1] < 0 else (f[0][::-1], -f[1], *f[2:]))
    # Places and widths of what follows are from the photo from the front [3], where it is above the desk.
    for x0, x1 in ((-1.315, -0.070), (0.750, 1.315)):
        leaf(m, at, rect(x0, FLOOR, x1, FLOOR + 0.075), 0.008, "cab_kick", 0.003)
    door(k, at, -0.020, 0.700, 3.21)
    pane(k, at, -0.480, 2.300, -0.160, 3.200)
    cupboard(m, at, -0.530, -0.110, FLOOR + 0.12, 2.20, slots=(FLOOR + 0.24, FLOOR + 0.44))
    # A dark strip up to the ceiling, with a box for papers on it and the fire extinguisher at its foot
    leaf(m, at, rect(-0.725, FLOOR + 0.09, -0.555, 3.27), 0.006, "cab_slate", 0.002)
    at_ = lambda x, z, d=0.0: at(x, z, d + 0.006)
    leaf(m, at_, rounded(rect(-0.690, 2.900, -0.580, 3.100), 0.008, 3), 0.075, "cab_lining", 0.006)
    flat(m, at_, rect(-0.680, 2.915, -0.590, 2.925), 0.0755, "sw_dark")
    for x, h in ((-0.672, 3.150), (-0.645, 3.135)):
        q = [V(x, BACK - 0.050, 3.09), V(x + 0.055, BACK - 0.050, 3.09), V(x + 0.055, BACK - 0.050, h), V(x, BACK - 0.050, h)]
        m.add(q if newell(np.array(q))[1] < 0 else q[::-1], "sw_white")
    extinguisher(m, -0.640, BACK - 0.105)
    # A lamp to carry, in its holder
    leaf(m, at, rounded(rect(-0.795, 2.62, -0.745, 2.87), 0.012, 3), 0.050, "sw_black", 0.006)
    m.lathe([(0.021, 0), (0.021, 0.010), (0.017, 0.012), (0, 0.008)], "sw_silver", at(-0.770, 2.835, 0.050), (0, -1, 0), 14, 40)
    m.lathe([(0.009, 0), (0.009, 0.006), (0, 0.007)], "sw_orange", at(-0.770, 2.780, 0.050), (0, -1, 0), 10, 40)
    black_panel(k, -1.235, 1.79)
    folding_seat(m, at, 1.045)
    for x in (0.93, 1.16):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 2.95), (0, -1, 0), 10)
        m.tube([at(x, 2.95, 0.002), at(x, 2.945, 0.029), at(x, 2.950, 0.046), at(x, 2.975, 0.054)], [0.006, 0.006, 0.006, 0.007], "sw_steel", 6)


def pane(k, at, x0, z0, x1, z1):
    """A dark window towards the entrance: frame, seal, and a blind that is rolled up at its top [3]."""
    m = k.base
    o = rounded(rect(x0 - 0.045, z0 - 0.045, x1 + 0.045, z1 + 0.045), 0.03, 4)
    band(m, at, o, [(0, 0), (0, 0.010), (0.004, 0.014), (0.038, 0.014), (0.042, 0.010), (0.046, 0.002)], "cab_lining")
    i = rounded(rect(x0, z0, x1, z1), 0.02, 4)
    band(m, at, inset(i, -0.004), [(0, 0.001), (0.003, 0.007), (0.010, 0.007), (0.013, 0.002)], "sw_soft")
    flat(m, at, i, 0.0015, "sw_dark")
    m.cyl(at(x0 - 0.012, z1 - 0.018, 0.034), at(x1 + 0.012, z1 - 0.018, 0.034), 0.022, "sw_silver", 14)
    for x in (x0 - 0.014, x1 + 0.014):
        m.box((x - 0.005, BACK - 0.060, z1 - 0.045), (x + 0.006, BACK, z1 + 0.010), "sw_grey")
    m.box((x0 - 0.004, BACK - 0.040, z1 - 0.075), (x1 + 0.004, BACK - 0.030, z1 - 0.035), "cab_blind")
    m.cyl(at(x0 - 0.006, z1 - 0.078, 0.035), at(x1 + 0.006, z1 - 0.078, 0.035), 0.006, "sw_silver", 8)


def door(k, at, x0, x1, top):
    """The door to the entrance, with a window [3]."""
    m = k.base
    o = rounded(rect(x0, FLOOR + 0.030, x1, top), 0.03, 4)
    low = lambda x, z, d=0.0: at(x, z, d + 0.004)
    flat(m, low, o, 0.0, "cab_lining")
    band(m, at, o, [(-0.008, 0.0), (-0.006, 0.006), (0.0, 0.008), (0.005, 0.006), (0.007, 0.004)], "sw_soft")
    pane(k, low, x0 + 0.090, 2.300, x1 - 0.090, top - 0.100)
    field = rounded(rect(x0 + 0.09, FLOOR + 0.16, x1 - 0.09, 2.20), 0.04, 4)
    band(m, low, field, [(0, 0), (0.004, 0.004), (0.012, 0.006), (0.020, 0.004), (0.024, 0)], "cab_lining")
    handle(m, low, x0 + 0.040, 2.42)
    for z in (1.75, 2.35, 2.95):
        leaf(m, at, rect(x1 + 0.014, z - 0.060, x1 + 0.044, z + 0.060, 0.006, 2), 0.008, "sw_silver", 0.003)
        m.cyl(at(x1 + 0.010, z - 0.050, 0.014), at(x1 + 0.010, z + 0.050, 0.014), 0.011, "sw_silver", 10)
    rail(m, at(x0 - 0.050, 2.00), at(x0 - 0.050, 2.26), (0, -1, 0), 0.0125, "sw_steel", 0.050)


def folding_seat(m, at, x):
    """For a second person, folded up."""
    leaf(m, at, rounded(rect(x - 0.170, 1.66, x + 0.170, 2.02), 0.05, 4), 0.030, "sw_black", 0.008)
    pillow(m, lambda a, z, h: at(a, z, 0.030 + h), rounded(rect(x - 0.160, 1.67, x + 0.160, 2.01), 0.05, 4), soft(0.055))
    for s in (-1, 1):
        m.lathe([(0.022, 0), (0.022, 0.020), (0, 0.022)], "sw_steel", at(x + s * 0.176, 1.70, 0.012), (0, -1, 0), 12)
    pillow(m, at, rounded(rect(x - 0.160, 2.14, x + 0.160, 2.42), 0.05, 4), soft(0.050))


def black_panel(k, x, z):
    """Fuses, parking brake, battery, and the switches that cut out the train protection."""
    r = k.sheet.region(3594, 540, 0, 0, 0.40, 1.27, 0.64)
    f = cab.Frame((x, BACK, z), (1, 0, 0), (0, 0, 1), r)
    m = k.base
    k.slab(m, f, rounded(rect(0, 0, 0.40, 1.27), 0.008, 2), 0.0, 0.012, "black", layer=0)
    f = cab.Frame(f(0, 0, 0.012), f.right, f.up, r)
    for q in ((0.016, 0.02), (0.384, 0.02), (0.016, 0.42), (0.384, 0.42), (0.016, 0.78), (0.384, 0.78), (0.016, 1.25), (0.384, 1.25)):
        screw(m, lambda a, b, h=0.0: f(a, b, h), *q, 0.0065)
    paper, ink = (0.80, 0.80, 0.78), (0.18, 0.18, 0.18)
    named = {(0, 2): "light", (1, 1): "horn"}
    for row, (u, v, n) in enumerate(((0.060, 1.120, 20), (0.060, 0.900, 14))):
        w = 0.0140
        # The fuses in a cut-out, and below them what each of them is for
        r.box(0.200, v - 0.062, 0.290, 0.058, paper)
        for i in range(n):
            for line in range(4):
                if (i * 7 + line * 3 + row) % 5:
                    r.stroke([(u + w * i + 0.002, v - 0.044 - 0.010 * line), (u + w * i + 0.0035 + 0.0015 * ((i * 5 + line) % 6), v - 0.044 - 0.010 * line)], 0.0024, ink)
        k.slab(m, f, rect(0.055, v - 0.091, 0.345, v - 0.033, 0.002, 1), 0.0, 0.0015, "white")
        cab.block(m, lambda a, b, h: f(u + a, v + b, h), (0, -0.030, 0), (w * n, 0.030, 0.012), "sw_white")
        cab.block(m, lambda a, b, h: f(u + a, v + b, h), (0, -0.014, 0.012), (w * n, 0.014, 0.024), "sw_white")
        for i in range(n):
            c = u + w * (i + 0.5), v
            if i:
                flat(m, lambda a, b, h=0.0: f(a, b, h), rect(u + w * i - 0.0004, v - 0.014, u + w * i + 0.0004, v + 0.014), 0.0244, "sw_grey")
            name = named.get((row, i))
            p = k.part(f"breaker_{name}", f.stand(*c, 0.020)) if name else m
            cab.block(p, lambda a, b, h, c=c: f(c[0] + a, c[1] + b, 0.024 + h), (-0.0045, -0.002, -0.002), (0.0045, 0.007, 0.013), "sw_black")
    ink = cab.INK
    cab.button(k, f, 0.090, 0.640, "button_parking_on", "red", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135, lamp="lamp_parking_rear")
    cab.button(k, f, 0.165, 0.640, "button_parking_off", "green", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135)
    cab.brake(r.at(0.090, 0.678), False, 1.2)
    cab.brake(r.at(0.165, 0.678), True, 1.2)
    battery = lambda q: q.box(0, 0, 0.012, 0.008, ink, 0.0009)
    cab.button(k, f, 0.245, 0.640, "button_battery_on", "white", lambda q: (battery(q), q.text("+", 0, -0.002, 0.007, ink)), r=0.0135)
    cab.button(k, f, 0.320, 0.640, "button_battery_off", "white", lambda q: (battery(q), q.stroke([(-0.007, -0.006), (0.007, 0.006)], 0.0010, ink)), r=0.0135)
    r.stroke([(0.055, 0.580), (0.345, 0.580)], 0.0008)
    for u, name, label in ((0.110, "lzb", "LZB"), (0.200, "pzb", "PZB"), (0.290, "sifa", "SIFA")):
        cab.knob(k, f, u, 0.485, f"switch_{name}")
        r.text(label, u, 0.526, 0.0110)
        r.text("I", u, 0.5085, 0.0080)
        r.text("0", u + 0.029, 0.4810, 0.0080)
    # An empty field below, with the cover of a socket
    k.slab(m, f, rect(0.055, 0.050, 0.345, 0.380, 0.006, 2), 0.0, 0.003, "black")
    for q in inset(rect(0.055, 0.050, 0.345, 0.380), 0.014):
        screw(m, lambda a, b, h=0.0: f(a, b, h + 0.003), *q, 0.0055)


# ---- The seat

def pillow(m, at, outline, rings, mat="cab_cloth"):
    """Something soft: rings around the middle, each with its size and height, from the lower edge to the middle of the top."""
    p = np.array(ccw(outline))
    c = p.mean(0)
    size = np.linalg.norm(p - c, axis=1).mean()
    way, P, T = 0.0, [], []
    for i, (s, h) in enumerate(rings):
        if i:
            way += math.hypot((s - rings[i - 1][0]) * size, h - rings[i - 1][1])
        P.append([at(*(c + (q - c) * s), h) for q in p])
        T.append(way)
    # The cloth begins in the middle, so that the ribs are straight there.
    T = [(way - t) / size + rings[-1][0] for t in T]
    uv = np.array([[((q - c) * t + c) / TILED["cab_cloth"][1] for q in p] for t in T])
    P, out = np.array(P), at(0, 0, 1) - at(0, 0, 0)
    n = len(rings)
    flip = np.cross(P[n - 1][0] - P[n - 2][0], P[n - 2][1] - P[n - 2][0]) @ out < 0
    m.grid(P, mat, closed_v=True, flip=flip, uv=uv)
    q = P[-1]
    m.add(q if newell(q) @ out > 0 else q[::-1], mat, uv=uv[-1] if newell(q) @ out > 0 else uv[-1][::-1])


def soft(thick, seam=0.80):
    """The side of a cushion with its piping, a round edge, and a sewn line on top."""
    t = thick
    return [(0.90, 0.0), (0.99, 0.014), (1.0, t * 0.55), (0.98, t * 0.82), (0.93, t * 0.95), (seam + 0.02, t), (seam, t - 0.006), (seam - 0.02, t), (0.55, t * 1.05), (0.25, t * 1.07)]


def seat(m, x, y, turn=0.0):
    """On a sprung foot, looking towards -Y."""
    s = Mesh()
    # The foot leans, on a plate with four bolts.
    up = lambda a, b, h: V(a, b, h)
    leaf(s, up, rect(-0.17, -0.17, 0.17, 0.17, 0.01, 2), 0.012, "sw_black", 0.003)
    for a in (-0.135, 0.135):
        for b in (-0.135, 0.135):
            bolt(s, lambda u, v, h=0.0: V(u, v, 0.012 + h), a, b, 0.012)
    low, high = np.array(rect(-0.10, -0.11, 0.10, 0.09)), np.array(rect(-0.15, -0.15, 0.15, 0.15))
    for i in range(4):
        j = (i + 1) % 4
        s.add([up(*low[i], 0.012), up(*low[j], 0.012), up(*high[j], 0.17), up(*high[i], 0.17)], "sw_black")
    # Bellows
    folds = 5
    profile = [(0.0, 0.165)]
    for i in range(folds):
        z = 0.165 + 0.024 * i
        profile += [(0.030, z + 0.002), (0.0, z + 0.012), (0.030, z + 0.022)]
    o = rounded(rect(-0.215, -0.215, 0.215, 0.215), 0.05, 2)
    rows = [inset(o, d) for d, _ in profile]
    s.grid(np.array([[up(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(o))]), "sw_soft", closed_u=True)
    s.box((-0.205, -0.215, 0.285), (0.205, 0.205, 0.325), "sw_black", 0.012)
    for a, b in ((-1, -0.10), (1, 0.02)):
        # Handles for height and place
        s.tube([(a * 0.19, b, 0.30), (a * 0.25, b, 0.30), (a * 0.265, b - 0.02, 0.295), (a * 0.265, b - 0.10, 0.285)], 0.007, "sw_black", 8)
    cushion = rounded([(-0.245, -0.26), (0.245, -0.26), (0.240, 0.22), (-0.240, 0.22)], [0.11, 0.11, 0.05, 0.05], 5)
    # The sides of the cushion are higher than its middle.
    dish = lambda a, b, h: V(a, b, 0.325 + h + (0.020 * smooth(0.08, 0.22, abs(a)) - 0.012 * smooth(-0.15, -0.27, b)) * smooth(0.05, 0.12, h))
    pillow(s, dish, cushion, soft(0.125))
    lean = unit(V(0, 0.17, 1))
    side = np.cross(V(1, 0, 0), lean)
    o = V(0, 0.285, 0.41)
    back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b + side * (h + (0.022 * smooth(0.09, 0.21, abs(a)) + 0.014 * smooth(0.30, 0.05, b)) * smooth(0.05, 0.10, h))
    spine = rounded([(-0.215, 0.0), (0.215, 0.0), (0.245, 0.34), (0.185, 0.60), (-0.185, 0.60), (-0.245, 0.34)], [0.06, 0.06, 0.12, 0.09, 0.09, 0.12], 3)
    pillow(s, back, spine, soft(0.110))
    # Its back is a shell.
    shell_back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b - side * h
    pillow(s, shell_back, inset(spine, 0.012), [(1.0, -0.02), (1.0, 0.008), (0.96, 0.022), (0.85, 0.030), (0.4, 0.034)], "sw_black")
    head = rounded(rect(-0.140, 0.0, 0.140, 0.225), 0.075, 5)
    top = o + lean * 0.612 - side * 0.004
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b + side * h, head, soft(0.085, 0.72))
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b - side * h, head, [(0.90, 0.0), (0.99, 0.006), (0.96, 0.016), (0.80, 0.024), (0.4, 0.026)])
    for a in (-0.06, 0.06):
        s.cyl(o + V(a, 0, 0) + lean * 0.56 + side * 0.035, o + V(a, 0, 0) + lean * 0.66 + side * 0.035, 0.007, "sw_steel", 8, caps=False)
    for a in (-1, 1):
        arm = rounded(rect(-0.043, -0.18, 0.043, 0.18), 0.036, 4)
        pillow(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 + h), arm, [(0.90, 0.0), (0.99, 0.006), (1.0, 0.030), (0.97, 0.052), (0.88, 0.064), (0.5, 0.068)])
        flat(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 - h), inset(arm, 0.003), 0.0, "sw_black")
        s.tube([(a * 0.225, 0.30, 0.52), (a * 0.275, 0.27, 0.53), (a * 0.290, 0.21, 0.56), (a * 0.292, 0.16, 0.583)], 0.013, "sw_black", 8)
        s.lathe([(0.026, 0), (0.026, 0.012), (0.020, 0.018), (0, 0.018)], "sw_black", (a * 0.245, 0.275, 0.52), (a, 0, 0), 12, 40)
    # A plinth, because the desk of this trailer is high
    m.box((x - 0.20, y - 0.20, FLOOR), (x + 0.20, y + 0.20, FLOOR + PLINTH), "cab_kick", 0.01)
    m.extend(s, Matrix.Translation((x, y, FLOOR + PLINTH)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build(k):
    lining(k)
    side_covers(k)
    ring = around(FLOOR)
    pts, tris = triangulate([(-u, -v) for u, v in ring])
    for t in tris:
        q = np.array([V(*pts[i], FLOOR) for i in t])
        k.base.add(q if newell(q)[2] > 0 else q[::-1], "cab_floor")
    ceiling(k)
    blind(k)
    for s in (-1, 1):
        pad(k, s)
    rear(k)
    seat(k.base, EYE[0], EYE[1] + 0.21)
