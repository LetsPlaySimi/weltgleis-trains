"""The room around the desk: lining, doors, the panels beside the side windows, the wall to the machine room, floor, ceiling and seats.

From photos of the classes 185, 186 and 188 on Wikimedia Commons (see cab.py): the strips of metal beside the windscreens with the roller
blinds, the panels beside the side windows, the black frames of these windows, the seats. No photo shows the wall behind the driver, the
ceiling or the doors from inside: these are estimates, and so is what is on the black panel behind the driver.
"""
import math
import numpy as np
from mathutils import Matrix
import body
import cab
from body import ALONG, SLOPE, WINDOW, edge, face, mask, middle, offset, panes, s_of, width
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, WHITE

DEEP = 0.012  # the doors lie deeper than the lining
LEAF = rounded(rect(DOOR[0] - 0.012, FLOOR + 0.020, DOOR[2] + 0.012, DOOR[3] - 0.010), 0.075, 5)
YELLOW, BLACK = "sw_yellow", "sw_dark"
inner = offset(face, -IN)


def side(d):
    """The flat wall at the side x > 0, d in front of its lining."""
    return lambda y, z, h=0.0: V(width(y) - IN - d - h, y, z)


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


def hazard(m, at, u0, u1, v0, v1, h):
    """Black and yellow stripes."""
    w = v1 - v0
    n = round((u1 - u0) / (w * 1.1))
    d = (u1 - u0) / n
    for i in range(n):
        for a, b, mat in ((0, 0.5, YELLOW), (0.5, 1, BLACK)):
            q = [(u0 + d * (i + a), v0), (u0 + d * (i + b), v0), (min(u0 + d * (i + b) + w * 0.6, u1), v1), (min(u0 + d * (i + a) + w * 0.6, u1), v1)]
            flat(m, at, q, h, mat) if abs(q[2][0] - q[3][0]) > 1e-4 else m.add([at(*p, h) for p in q[:3]], mat)


def rail(m, a, b, out, r=0.0125, mat="sw_steel", far=0.055):
    """A bar to hold on to, with round feet."""
    a, b, out = V(*a), V(*b), V(*out)
    e = unit(b - a)
    path = [a, a + out * far * 0.7, a + out * far * 0.93 + e * 0.012, a + out * far + e * 0.035, b + out * far - e * 0.035, b + out * far * 0.93 - e * 0.012, b + out * far * 0.7, b]
    m.tube(path, r, mat, 8, caps=False)
    for p in (a, b):
        m.lathe([(0.026, 0), (0.025, 0.004), (0.014, 0.006)], mat, p, out, 10, 50)


# ---- Lining

def shell(m):
    """Seen from inside, the outer skin has no back."""
    lo, hi = s_of(2.30), s_of(3.62)
    ss = np.linspace(lo, hi, 9)
    w = lambda s: mask(s) - 0.02
    holes = [inset(p, 0.0015) for p in panes()]
    m.surface(inner, [(-w(lo), lo)] + [(w(s), s) for s in ss] + [(-w(s), s) for s in ss[::-1]][:-1], "lining", holes=holes, step=(0.25, 0.2), flip=True)
    for p in panes():
        m.rim(offset(face, -0.034), inset(p, 0.0015), "lining", 0.032)
    t = Mesh()
    half(t)
    # Left and right are the same.
    m.extend(t)
    m.extend(t, MIRROR_X)
    down = lambda x, y, h: V(x, y, CEILING - h)
    m.lathe([(0.055, 0), (0.055, 0.012), (0.048, 0.030), (0.030, 0.042), (0, 0.044)], "sw_white", down(0.0, -6.42, 0), (0, 0, -1), 16, 40)
    m.add([V(-1.46, BACK, FLOOR), V(-1.46, -8.44, FLOOR), V(1.46, -8.44, FLOOR), V(1.46, BACK, FLOOR)], "floor")


def slope_lining():
    """The inside of the slope at the corner and of the roof's edge: from the front to the wall at the side, as rows of points."""
    rows = []
    for s, row in zip(ALONG, SLOPE):
        if middle(s)[1] < 2.2:
            continue
        a = inner(mask(s) - 0.02, s)
        q = edge(s)
        y = q[1] + IN * 0.6 * (1 - smooth(-7.75, -7.60, q[1]))
        b = V(width(y) - IN, y, q[2] - IN * 0.5)
        keep = row[[2, 4, 6, 7]]
        k = np.linspace(0, 1, 6)[1:-1, None]
        # The outer shape, moved so that its ends meet the lining beside it
        rows.append(np.concatenate([[a], keep + (a - row[0]) * (1 - k) + (b - row[-1]) * k, [b]]))
    return np.array(rows)


def half(h):
    """One side, that with x > 0."""
    P = slope_lining()
    P[-1][:, 1] = BEHIND
    P[-1][-1][0] = width(BEHIND) - IN
    h.grid(P, "lining")
    wall = side(0.0)
    line = [(-8.46, FLOOR), (BEHIND, FLOOR), (BEHIND, P[-1][-1][2])] + [(p[1], p[2]) for p in P[::-1, -1]] + [(-8.46, 2.10)]
    keep = [line[0]]
    for q in line[1:]:
        if math.dist(q, keep[-1]) > 0.0008:
            keep.append(q)
    opening = inset(WINDOW, 0.030)
    flat(h, wall, keep, 0.0, "lining", [LEAF, opening])
    side_window(h, wall, opening)
    for q in ((-7.56, 2.42), (-8.10, 2.45), (-7.20, 3.20), (-7.20, 2.45), (-6.27, 1.75), (-6.27, 3.20)):
        screw(h, wall, *q)
    # Joints between its pieces
    for y in (-7.215, -6.310):
        flat(h, wall, rect(y, FLOOR, y + 0.004, 3.262), 0.0008, "sw_soft")
    door(h, wall)
    ceiling(h, P)
    screens(h)


def side_window(h, wall, opening):
    """A broad black frame with screws around the pane."""
    outer = rounded([(q[0] + (0.05 if q[0] > -7.5 else -0.035), q[1] + (0.05 if q[1] > 3.1 else -0.055 if q[1] < 2.75 else 0.012)) for q in rounded([(-7.875, 2.600), (-7.297, 2.600), (-7.297, 3.246), (-7.665, 3.246), (-7.875, 2.930)], 0.001, 1)][::2], [0.10, 0.09, 0.09, 0.12, 0.16], 5)
    flat(h, wall, outer, 0.014, "sw_soft", [opening])
    # As far as the pane, or one would look through behind the outer seal.
    flat(h, wall, opening, -0.033, "sw_soft", [inset(WINDOW, 0.047)])
    n = ccw(outer)
    for a, b in zip(n, n[1:] + n[:1]):
        q = np.array([wall(*a, 0.0), wall(*b, 0.0), wall(*b, 0.014), wall(*a, 0.014)])
        c = wall(-7.58, 2.92)
        h.add(q if newell(q) @ (q.mean(0) - c) > 0 else q[::-1], "sw_soft")
    n = ccw(opening)
    for a, b in zip(n, n[1:] + n[:1]):
        q = np.array([wall(*a, 0.014), wall(*b, 0.014), wall(*b, -0.034), wall(*a, -0.034)])
        h.add(q if newell(q) @ (q.mean(0) - wall(-7.58, 2.92)) < 0 else q[::-1], "sw_soft")
    top = lambda y, z, d=0.0: wall(y, z, d + 0.014)
    for q in ((-7.893, 2.76), (-7.862, 3.00), (-7.265, 2.72), (-7.265, 3.10), (-7.60, 3.272), (-7.60, 2.572)):
        screw(h, top, *q, 0.0065)


def ceiling(h, P):
    """Flat, a little below the roof, with lamps and sheets for the air."""
    x = float(np.interp(-CEILING, -P[-1][:, 2], P[-1][:, 0]))
    z = CEILING
    h.add([V(0, BEHIND, z), V(x + 0.01, BEHIND, z), V(x + 0.01, -7.72, z), V(1.10, -8.215, z), V(0, -8.245, z)], "lining")
    f = h.faces.pop()
    h.faces.append(f if f[1][0][2] < 0 else (f[0][::-1], -f[1], *f[2:]))
    # What faces away from the sun casts no shadow, so there is something above it that does.
    q = [V(0, BACK, z + 0.02), V(x, BACK, z + 0.02), V(1.10, -8.18, z + 0.02), V(0, -8.20, z + 0.02)]
    h.add(q if newell(np.array(q))[2] > 0 else q[::-1], "kick")
    down = lambda a, b, d=0.0: V(a, b, z - d)
    for y0, y1 in ((-7.86, -7.14), (-7.11, -6.60)):
        o = rect(0.015, y0, 0.36, y1, 0.015, 3)
        leaf(h, down, o, 0.006, "perforated", 0.003)
        for c in inset(rect(0.015, y0, 0.36, y1), 0.022):
            screw(h, lambda a, b, d=0.0: down(a, b, d + 0.006), *c, 0.006)
    o = rect(0.46, -7.52, 0.76, -6.78, 0.02, 4)
    band(h, down, o, [(0, 0), (0, 0.012), (0.004, 0.016), (0.022, 0.016), (0.026, 0.010)], "sw_silver")
    flat(h, down, inset(o, 0.025), 0.0105, "sw_white")


def screens(h):
    """Strips of metal along the windscreen, which guide the roller blind, and the blind itself, drawn down a little."""
    up = [s_of(z) for z in (2.655, 2.85, 3.05, 3.25, 3.41, 3.47)]
    lean = lambda s: 0.018 * (s - up[0]) / (up[-1] - up[0])
    for x0, x1, moves in ((0.004, 0.034, 0), (1.024, 1.060, 1)):
        line = [(x0, 0.0), (x0, 0.007), (x1, 0.007), (x1, 0.0)]
        f = lambda x, s, d: offset(face, -IN - d)(x + moves * lean(s), s)
        P = np.array([[f(x, s, d) for x, d in line] for s in up])
        # Three flat faces: the front and both sides
        for i in range(3):
            h.grid(P[:, i:i + 2], "sw_silver", flip=np.cross(P[1][i] - P[0][i], P[0][i + 1] - P[0][i]) @ ([V(-1, 0, 0), V(0, 1, 0.4), V(1, 0, 0)][i]) < 0)
        for s in np.linspace(s_of(2.72), s_of(3.40), 4):
            screw(h, lambda a, b, d=0.0: f(a, b, 0.007 + d), (x0 + x1) / 2, s, 0.0070, "sw_grey")
    f = lambda x, z, d=0.0: offset(face, -IN - d)(x, s_of(z))
    a, b = f(0.040, 3.440, 0.040), f(1.035, 3.440, 0.040)
    h.cyl(a, b, 0.030, "blind", 14)
    for c in (a, b):
        h.lathe([(0.036, -0.006), (0.036, 0.006), (0, 0.006)], "sw_silver", c, b - a, 14)
    # The cloth hangs down in front of the pane, with a bar at its lower edge.
    p = [f(0.040, 3.430, 0.014), f(1.030, 3.430, 0.014), f(1.026, 3.350, 0.012), f(0.040, 3.350, 0.012)]
    h.add(p if newell(np.array(p))[1] > 0 else p[::-1], "blind")
    h.add(p if newell(np.array(p))[1] <= 0 else p[::-1], "blind")
    a, b = f(0.036, 3.345, 0.014), f(1.030, 3.345, 0.014)
    h.tube([a, b], 0.011, "sw_silver", 8)


def door(h, wall):
    """The way out, without a window. It lies in a rubber seal."""
    (y0, z0), (y1, z1) = np.min(LEAF, 0), np.max(LEAF, 0)
    at = lambda y, z, d=0.0: wall(y, z, d - DEEP)
    flat(h, at, LEAF, 0.0, "lining")
    band(h, wall, LEAF, [(-0.013, 0.0), (-0.010, 0.006), (-0.002, 0.009), (0.007, 0.006), (0.011, -DEEP)], "sw_soft")
    # A pressed field makes it stiff.
    field = rounded(rect(y0 + 0.10, z0 + 0.14, y1 - 0.09, z1 - 0.12), 0.05, 4)
    band(h, at, field, [(0, 0), (0.004, 0.004), (0.012, 0.006), (0.020, 0.004), (0.024, 0)], "lining")
    hazard(h, wall, y0 + 0.08, y1 - 0.08, z1 - 0.004 + 0.020, z1 + 0.036, 0.0012) if z1 + 0.036 < CANT - 0.035 else None
    for q in ((y0 + 0.05, 3.06), (y0 + 0.05, 2.72), (y1 - 0.045, 3.06), (y1 - 0.045, 2.40), (y0 + 0.05, 1.90), (y1 - 0.045, 1.90)):
        screw(h, at, *q)
    # Hinges at the rear
    for z in (1.98, 2.88):
        plate = rect(y1 + 0.018, z - 0.060, y1 + 0.060, z + 0.060, 0.006, 2)
        leaf(h, wall, plate, 0.008, "sw_silver", 0.003)
        h.cyl(wall(y1 + 0.010, z - 0.050, 0.014), wall(y1 + 0.010, z + 0.050, 0.014), 0.011, "sw_silver", 10)
        for d in (-0.040, 0.040):
            bolt(h, lambda a, b, c=0.0: wall(a, b, c + 0.008), y1 + 0.041, z + d, 0.0085)
    handle(h, at, y0 + 0.060, 2.33)
    # Bars to hold on to
    rail(h, wall(y0 + 0.17, 2.08), wall(y0 + 0.46, 2.08), (-1, 0, 0), 0.011, "sw_steel", 0.055)
    rail(h, wall(y0 - 0.050, 1.98), wall(y0 - 0.050, 2.50), (-1, 0, 0), 0.0125, "sw_steel", 0.050)
    rail(h, wall(-6.235, 1.98), wall(-6.235, 3.02), (-1, 0, 0), 0.0125, "sw_steel", 0.050)
    # The sill
    inside_ = width(-6.75) - IN
    floor = lambda y, x, d=0.0: V(x, y, FLOOR + d)
    q = np.array([floor(y0, inside_ - 0.10, 0.003), floor(y1, inside_ - 0.10, 0.003), floor(y1, inside_ + DEEP, 0.003), floor(y0, inside_ + DEEP, 0.003)])
    h.add(q if newell(q)[2] > 0 else q[::-1], "chequer")
    hazard(h, floor, y0, y1, inside_ - 0.138, inside_ - 0.10, 0.003)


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


# ---- The panels beside the side windows

PANEL = rounded([(-0.047, 0.0), (0.047, 0.0), (0.047, 0.355), (0.020, 0.420), (-0.047, 0.420)], [0.006, 0.006, 0.02, 0.02, 0.006], 3)


def side_panel(k, name, s, y, z):
    """For driving while the driver looks out of the window. `s` is 1 on the driver's side. The upper corner at the front is cut off."""
    # The driver sees the front of the vehicle on the left of the right wall, and on the right of the left one.
    x = width(y) - IN
    along = unit(V(-TAPER, s, 0))
    region = k.sheet.region(1980 if s > 0 else 2180, 510, -0.050, 0, 0.100, 0.424)
    frame = cab.Frame((-s * (x - 0.001), y, z), along, (0, 0, 1), region)
    line = [(-s * a, b) for a, b in PANEL]
    k.slab(k.base, frame, line, 0.0, 0.006, "black", layer=0)
    f = cab.Frame(frame(0, 0, 0.006), frame.right, frame.up, region)
    g = region
    for u, v in ((-0.039, 0.009), (0.039, 0.009), (-0.039, 0.200), (0.039, 0.200), (0.039 * s, 0.410), (-0.039 * s, 0.345)):
        g.screw(u, v)
    # Train protection
    cab.button(k, f, -0.022, 0.335, f"button_order_{name}", "black", cab.signal, 0.0100, square=True)
    cab.toggle(k, f, 0.022, 0.335, f"switch_watchful_{name}", "ball")
    g.text("1", -0.022, 0.3020, 0.0080)
    g.text("3", 0.022, 0.3020, 0.0080)
    cab.button(k, f, -0.008, 0.252, f"button_free_{name}", "black", lambda q: q.text("2", 0, -0.0035, 0.0090), 0.0110)
    # Traction for shunting: a lever that is turned
    u, v = 0.0, 0.146
    cab_lever(k, f, u, v, f"lever_shunt_{name}")
    for a, t in ((-45, "0"), (45, "T")):
        a = a * s
        g.text(t, u + 0.041 * math.sin(math.radians(a)), v - 0.041 * math.cos(math.radians(a)) - 0.003, 0.0085)
    p = [(u + r * math.sin(math.radians(a * s)), v - r * math.cos(math.radians(a * s))) for a, r in ((-34, 0.0365), (-15, 0.0360), (15, 0.0352), (34, 0.0345), (34, 0.0425), (15, 0.0415), (-15, 0.0385))]
    for i in range(1, len(p) - 1):
        g.fill([p[0], p[i], p[i + 1]])
    # Emergency brake
    u, v = -0.008, 0.050
    k.base.lathe([(0.0265, 0), (0.0260, 0.003), (0.0150, 0.004), (0.0150, 0.012)], "sw_yellow", f(u, v), f.out, 20, 40)
    m = k.part(f"button_stop_{name}", f.stand(u, v))
    m.lathe([(0.0130, 0.004), (0.0130, 0.018), (0.0195, 0.021), (0.0205, 0.026), (0.0200, 0.034), (0.0180, 0.037), (0, 0.038)], "sw_red", f(u, v), f.out, 20, 40)


def cab_lever(k, f, u, v, name):
    m = k.part(name, f.stand(u, v))
    k.base.lathe([(0.0255, 0), (0.0245, 0.004), (0.0195, 0.005)], "sw_soft", f(u, v), f.out, 18, 40)
    m.lathe([(0.0190, 0.004), (0.0185, 0.014), (0.0150, 0.018), (0, 0.019)], "sw_black", f(u, v), f.out, 16, 40)
    m.tube([f(u, v, 0.010), f(u, v + 0.018, 0.019), f(u, v + 0.044, 0.027), f(u, v + 0.056, 0.030)], [0.0100, 0.0070, 0.0058, 0.0056], "sw_black", 8, caps=False)
    cab.ball(m, f(u, v + 0.066, 0.032), 0.0110, f.up, "sw_black", 10)
    flat(m, lambda a, b, h=0.0: f(u + a, v + b, 0.0146 + h), [(-0.0030, -0.0105), (0.0030, -0.0105), (0, -0.0175)], 0.0, "sw_white")


# ---- The wall behind the driver

def rear(k, P):
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    top = CEILING + 0.015
    arch = [(p[0], p[2]) for p in P[-1][::-1] if p[2] < top] + [(float(np.interp(-top, -P[-1][:, 2], P[-1][:, 0])), top)]
    m.add([V(x, BACK, z) for x, z in [(-1.45, FLOOR), (1.45, FLOOR)] + [(x + 0.02, z) for x, z in arch] + [(-x - 0.02, z) for x, z in arch[::-1]]], "lining")
    f = m.faces.pop()
    m.faces.append(f if f[1][0][1] < 0 else (f[0][::-1], -f[1], *f[2:]))
    for x0, x1 in ((-1.42, -0.375), (0.375, 1.42)):
        leaf(m, at, rect(x0, FLOOR, x1, FLOOR + 0.075), 0.008, "kick", 0.003)
    leaf(m, at, rect(-1.14, CEILING - 0.030, 1.14, CEILING), 0.012, "lining", 0.004)
    machine_door(k, at)
    # Cupboards: behind the driver a narrow one, on the other side two large ones
    cupboard(m, at, -0.915, -0.405, 2.27, 3.44, slots=(2.36, 2.70), columns=2)
    cupboard(m, at, -0.915, -0.405, 1.69, 2.24)
    cupboard(m, at, -1.375, -0.945, 1.69, 2.10)
    cupboard(m, at, 0.405, 0.885, 1.69, 3.44, slots=(3.04, 3.32), columns=2)
    cupboard(m, at, 0.915, 1.365, 2.30, 3.22)
    extinguisher(m, 1.140, BACK - 0.095)
    # Two hooks for coats
    for x in (0.54, 0.75):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 2.90, 0.016), (0, -1, 0), 10)
        m.tube([at(x, 2.90, 0.018), at(x, 2.895, 0.045), at(x, 2.900, 0.062), at(x, 2.925, 0.070)], [0.006, 0.006, 0.006, 0.007], "sw_steel", 6)
    black_panel(k)


def cupboard(m, at, x0, x1, z0, z1, slots=None, columns=1):
    o = rect(x0, z0, x1, z1, 0.012, 3)
    band(m, at, inset(o, -0.005), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
    leaf(m, at, o, 0.016, "lining", 0.005)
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
                m.add(q if newell(np.array(q))[1] < 0 else q[::-1], "lining")


def machine_door(k, at):
    m = k.base
    o = rounded(rect(-0.325, FLOOR + 0.055, 0.325, 3.52), 0.10, 7)
    band(m, at, inset(o, -0.022), [(0, 0), (0.002, 0.008), (0.011, 0.012), (0.020, 0.008), (0.026, 0.001)], "sw_soft")
    leaf(m, at, inset(o, 0.003), 0.020, "lining", 0.006)
    top = lambda x, z, d=0.0: at(x, z, d + 0.020)
    for z in (1.80, 2.18, 2.56, 2.94, 3.32):
        for x in (-0.275, 0.275):
            screw(m, top, x, z)
    for x in (-0.12, 0.12):
        screw(m, top, x, 3.46)
        screw(m, top, x, 1.735)
    # Pressed down, the red bar opens it from both sides.
    for x, z in ((-0.225, 2.55), (0.205, 2.63)):
        leaf(m, top, rounded(rect(x - 0.040, z - 0.075, x + 0.040, z + 0.075), 0.020, 4), 0.026, "sw_white", 0.006)
        for d in (-0.055, 0.055):
            screw(m, lambda a, b, h=0.0: top(a, b, h + 0.026), x, z + d, 0.006)
    m.tube([top(-0.225, 2.525, 0.020), top(-0.222, 2.505, 0.052), top(-0.195, 2.470, 0.066), top(-0.10, 2.462, 0.068), top(0.09, 2.500, 0.068), top(0.180, 2.555, 0.064), top(0.203, 2.590, 0.050), top(0.205, 2.610, 0.020)], 0.0125, "sw_red", 10, caps=False)
    for z in (1.95, 3.22):
        m.cyl(at(-0.352, z - 0.06, 0.016), at(-0.352, z + 0.06, 0.016), 0.013, "sw_silver", 12)
    # Signs: high voltage behind it, and that it is a way out
    f = cab.Frame((0, BACK - 0.020, 0), (1, 0, 0), (0, 0, 1))
    r = k.sheet.region(3740, 4, 0, 0, 0.20, 0.32)
    a = f(-0.10, 2.98, 0)
    f = cab.Frame(a, (1, 0, 0), (0, 0, 1), r)
    for size, colour in ((0.066, COLOURS["dark"]), (0.054, (0.98, 0.76, 0.02))):
        r.fill([(0.10 + size * 1.15 * math.cos(t), 0.235 + size * 1.15 * math.sin(t)) for t in np.radians((90, 210, 330))], colour)
    r.fill([(0.104, 0.272), (0.088, 0.232), (0.099, 0.232)], COLOURS["dark"])
    r.fill([(0.099, 0.238), (0.112, 0.238), (0.096, 0.208)], COLOURS["dark"])
    k.plate(m, f, rounded([(0.10 + 0.076 * math.cos(t), 0.235 + 0.076 * math.sin(t)) for t in np.radians((90, 210, 330))], 0.006, 3), 0.0008)
    green = (0.02, 0.45, 0.25)
    r.box(0.10, 0.075, 0.19, 0.10, green)
    r.box(0.045, 0.075, 0.040, 0.078)
    r.box(0.053, 0.072, 0.026, 0.066, green)
    r.arrow(0.150, 0.075, 180, 0.050, 0.010, WHITE, 0.022)
    # A running person
    r.disc(0.093, 0.104, 0.0066)
    r.stroke([(0.095, 0.092), (0.101, 0.070), (0.090, 0.056), (0.094, 0.040)], 0.0075)
    r.stroke([(0.101, 0.070), (0.112, 0.056), (0.121, 0.058)], 0.0070)
    r.stroke([(0.082, 0.084), (0.092, 0.092), (0.104, 0.086), (0.109, 0.076)], 0.0052)
    k.plate(m, f, rect(0.008, 0.028, 0.192, 0.122, 0.004, 2), 0.0008)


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


def black_panel(k):
    """Fuses, parking brake, battery, the switches that cut out the train protection, and one switch for each engine."""
    r = k.sheet.region(3594, 540, 0, 0, 0.40, 1.27, 0.64)
    f = cab.Frame((-1.365, BACK, 2.13), (1, 0, 0), (0, 0, 1), r)
    m = k.base
    k.slab(m, f, rounded([(0, 0), (0.40, 0), (0.40, 1.27), (0.12, 1.27), (0, 1.10)], [0.008, 0.008, 0.008, 0.02, 0.02], 3), 0.0, 0.012, "black", layer=0)
    f = cab.Frame(f(0, 0, 0.012), f.right, f.up, r)
    for q in ((0.016, 0.02), (0.384, 0.02), (0.016, 0.42), (0.384, 0.42), (0.016, 0.78), (0.384, 0.78), (0.016, 1.07), (0.384, 1.25), (0.15, 1.25)):
        screw(m, lambda a, b, h=0.0: f(a, b, h), *q, 0.0065)
    paper, ink = (0.80, 0.80, 0.78), (0.18, 0.18, 0.18)
    named = {(0, 2): "light", (1, 0): "horn_high", (1, 1): "horn_low"}
    for row, (u, v, n) in enumerate(((0.060, 1.060, 20), (0.060, 0.870, 10))):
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
        if n < 20:
            r.box((u + w * n + 0.349) / 2, v, 0.341 - u - w * n, 0.060, paper)
            k.slab(m, f, rect(u + w * n + 0.004, v - 0.030, 0.345, v + 0.030, 0.002, 1), 0.0, 0.010, "white")
    # Parking brake and battery
    ink = cab.INK
    cab.button(k, f, 0.090, 0.640, "button_parking_on", "red", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135, lamp="lamp_parking_rear")
    cab.button(k, f, 0.165, 0.640, "button_parking_off", "green", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135)
    cab.brake(r.at(0.090, 0.678), False, 1.2)
    cab.brake(r.at(0.165, 0.678), True, 1.2)
    battery = lambda q: q.box(0, 0, 0.012, 0.008, ink, 0.0009)
    cab.button(k, f, 0.245, 0.640, "button_battery_on", "white", lambda q: (battery(q), q.text("+", 0, -0.002, 0.007, ink)), r=0.0135)
    cab.button(k, f, 0.320, 0.640, "button_battery_off", "white", lambda q: (battery(q), q.stroke([(-0.007, -0.006), (0.007, 0.006)], 0.0010, ink)), r=0.0135)
    r.stroke([(0.055, 0.580), (0.345, 0.580)], 0.0008)
    # Cutting out the train protection
    for u, name, label in ((0.110, "lzb", "LZB"), (0.200, "pzb", "PZB"), (0.290, "sifa", "SIFA")):
        cab.knob(k, f, u, 0.485, f"switch_{name}")
        r.text(label, u, 0.526, 0.0110)
        r.text("I", u, 0.5085, 0.0080)
        r.text("0", u + 0.029, 0.4810, 0.0080)
    r.stroke([(0.055, 0.425), (0.345, 0.425)], 0.0008)
    # The engines
    cab.engine(r.at(0.200, 0.392), 2.0)
    for i in range(4):
        u = 0.080 + 0.080 * i
        cab.knob(k, f, u, 0.310, f"switch_engine_{i + 1}")
        r.text(str(i + 1), u, 0.351, 0.0130)
        r.text("I", u, 0.3335, 0.0080)
        r.text("0", u + 0.029, 0.3060, 0.0080)
    # An empty field below, with the cover of a socket
    k.slab(m, f, rect(0.055, 0.050, 0.345, 0.225, 0.006, 2), 0.0, 0.003, "black")
    for q in inset(rect(0.055, 0.050, 0.345, 0.225), 0.014):
        screw(m, lambda a, b, h=0.0: f(a, b, h + 0.003), *q, 0.0055)


# ---- Seats

def pillow(m, at, outline, rings, mat="cloth"):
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
    uv = np.array([[((q - c) * t + c) / TILED["cloth"][1] for q in p] for t in T])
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
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build(k):
    shell(k.base)
    rear(k, slope_lining())
    # The driver sits on the right.
    side_panel(k, "right", 1, -7.968, 2.500)
    side_panel(k, "left", -1, -7.968, 2.500)
    seat(k.base, EYE[0], -7.26)
    seat(k.base, 0.66, -6.98, 4)
