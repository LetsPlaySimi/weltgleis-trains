"""The room around the desk: lining, doors with the panels beside them, the wall to the machine room, floor, ceiling and seats.

The panels beside the doors, the doors and the seats are from the photos in "Siemens Vectron driving cab" on Wikimedia Commons. There is no
photo of the wall behind the driver among them. What is on its black panel is known from a picture in a guide for another simulator. Its
measures are estimates, and so are the cupboards and everything on the door to the machine room.
"""
import math
import numpy as np
from mathutils import Matrix
import body
import cab
from body import CHEEK, LAMP_BOX, MASK, S_END, SECTION, SIDE_LINE, offset, panes, upper
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, WHITE

INSIDE = SIDE - IN  # x of the flat walls
DEEP = 0.014  # the doors lie deeper than the lining
LEAF = rounded(rect(DOOR[0] - 0.01, FLOOR + 0.022, DOOR[2] + 0.01, 3.285), [0.03, 0.03, 0.10, 0.10], 6)
PANE = inset(rect(*DOOR_WINDOW, 0.07, 6), 0.012)
YELLOW, BLACK = "sw_yellow", "sw_dark"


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
    m.lathe([(r, 0), (r * 0.9, r * 0.22), (r * 0.42, r * 0.38), (r * 0.36, r * 0.1), (0, r * 0.1)], mat, o, out, 8, 60)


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
    m.tube(path, r, mat, 10, caps=False)
    for p in (a, b):
        m.lathe([(0.026, 0), (0.025, 0.004), (0.014, 0.006)], mat, p, out, 14, 50)


# ---- Lining

def shell(m):
    """Seen from inside, the outer skin has no back."""
    inn = lambda f: offset(f, -IN)
    holes = [inset(p, -0.004) for p in panes()] + [rect(-LAMP_BOX[0], LAMP_BOX[1], LAMP_BOX[0], LAMP_BOX[2])]
    sides = [S_END * body._k(i) for i in range(len(CHEEK))]
    line = [(-MASK, 0.02), (MASK, 0.02)] + [(MASK, s) for s in sides[1:]] + [(-MASK, s) for s in sides[:0:-1]]
    m.surface(inn(upper), line, "lining", holes=holes, step=(0.2, 0.2), flip=True)
    # The box of the third headlamp comes through the lining, so it has a cover.
    w, l0, l1 = LAMP_BOX
    c = np.array([upper(*q) for q in ((-w, l0), (w, l0), (w, l1), (-w, l1))])
    m.box((-w - 0.02, c[:, 1].min() + 0.02, c[:, 2].min() - 0.05), (w + 0.02, c[:, 1].max() + 0.035, c[:, 2].max() - 0.01), "lining", 0.012, skip="-y")
    # The frames of the windows, between lining and glass
    for p in panes():
        m.rim(offset(upper, -0.02), inset(p, -0.004), "lining", 0.03)
    t = Mesh()
    half(t)
    # Left and right are the same.
    m.extend(t)
    m.extend(t, MIRROR_X)
    down = lambda x, y, h: V(x, y, CEILING - h)
    m.lathe([(0.055, 0), (0.055, 0.012), (0.048, 0.030), (0.030, 0.042), (0, 0.044)], "sw_white", down(0.0, -6.42, 0), (0, 0, -1), 20, 40)
    # The floor, with a skirting along the walls
    m.add([V(-1.38, BACK, FLOOR), V(-1.38, -8.46, FLOOR), V(1.38, -8.46, FLOOR), V(1.38, BACK, FLOOR)], "floor")


def half(h):
    """One side, that with x > 0."""
    inn = offset(upper, -IN)
    sides = [S_END * body._k(i) for i in range(len(CHEEK))]
    P = CHEEK[:, ::2].copy()
    away = np.linspace(0, 1, P.shape[1])[None, :, None]
    # The edge of the lining at the windscreen, and the wall at the side
    edge = np.array([inn(MASK, max(s, 0.02)) for s in sides]) - P[:, 0]
    P += (1 - away) * edge[:, None] + away * V(-IN, IN * 0.6, -IN * 0.5)
    h.grid(P, "lining")
    s = np.array([[V(p[0] - IN, y, p[2] - IN * 0.5) for p in SECTION[::2]] for y in (SEAM - 0.05, BEHIND)])
    h.grid(s, "lining")
    wall = lambda y, z, d=0.0: V(INSIDE - d, y, z)
    line = [(-8.62, FLOOR), (BACK, FLOOR), (BACK, SHOULDER), (SEAM, SHOULDER)] + SIDE_LINE[::-1][1:]
    flat(h, wall, line, 0.0, "lining", [LEAF])
    # Its moulded field in front of the door, with the screws that hold it
    front = [(y + 0.05, z - 0.075) for y, z in SIDE_LINE[::-1] if y < -8.02]
    field = [(-8.44, 1.80), (-7.385, 1.80), (-7.385, 3.255), (-7.93, 3.255)] + front
    band(h, wall, rounded(field, [0.06, 0.06, 0.09, 0.05] + [0] * len(front), 6), [(0, 0), (0.005, 0.0045), (0.013, 0.0065), (0.021, 0.0045), (0.026, 0)], "lining")
    for q in ((-7.60, 2.62), (-8.05, 3.18), (-7.45, 3.18), (-7.45, 1.90), (-6.20, 1.75), (-6.20, 3.22)):
        screw(h, wall, *q)
    # Joints between its pieces
    for y in (-7.105, -6.275):
        flat(h, wall, rect(y, FLOOR, y + 0.004, SHOULDER), 0.0008, "sw_soft")
    door(h, wall)
    # Socket, and a lamp for the steps
    leaf(h, wall, rect(-7.58, 1.93, -7.50, 2.01, 0.008, 3), 0.010, "sw_white")
    h.lathe([(0.026, 0.011), (0.024, 0.0125), (0.021, 0.0105), (0.020, 0.002)], "sw_ring", wall(-7.54, 1.97), (-1, 0, 0), 18, 30)
    flat(h, wall, circle(-7.54, 1.97, 0.0205, 16), 0.0108, "sw_soft")
    ceiling(h)
    # A blind that is rolled up
    s1 = panes()[0]
    high = max(q[1] for q in s1)
    a, b = [offset(upper, -0.075)(x, high - 0.02) for x in (0.055, 1.03)]
    h.cyl(a, b, 0.024, "sw_grey", 12)
    for c in (a, b):
        h.lathe([(0.031, -0.008), (0.031, 0.008), (0, 0.008)], "sw_soft", c, b - a, 12)
    a, b = [offset(upper, -0.082)(x, high - 0.075) for x in (0.055, 1.03)]
    h.cyl(a, b, 0.008, "sw_steel", 8)
    a0, b0 = [offset(upper, -0.086)(x, high - 0.02) for x in (0.055, 1.03)]
    h.add([a0, a, b, b0], "sw_grey")
    h.add([a0, a, b, b0][::-1], "sw_grey")


def ceiling(h):
    arch = sorted((p[0] - IN, p[2] - IN * 0.5) for p in SECTION if p[0] > IN)
    x = float(np.interp(-CEILING, [-q[1] for q in arch], [q[0] for q in arch]))
    y = SEAM - 0.06
    h.add([V(0, BEHIND, CEILING), V(x, BEHIND, CEILING), V(x, y, CEILING), V(0, y, CEILING)], "lining")
    over = [V(q, y, z) for q, z in [(0.0, arch[0][1])] + arch if z > CEILING]
    for q, w in zip(over, over[1:] + [V(x, y, CEILING)]):
        f = [V(q[0], q[1], CEILING), V(w[0], w[1], CEILING), w, q]
        h.add(f if newell(np.array(f))[1] > 0 else f[::-1], "lining")
    down = lambda a, b, d=0.0: V(a, b, CEILING - d)
    # What faces away from the sun casts no shadow, so there is something above it that does.
    q = [V(0, -5.94, CEILING + 0.02), V(x, -5.94, CEILING + 0.02), V(x, SEAM, CEILING + 0.02), V(0, SEAM, CEILING + 0.02)]
    h.add(q if newell(np.array(q))[2] > 0 else q[::-1], "kick")
    # Sheets with small holes for the air, and lamps
    for y0, y1 in ((-7.90, -7.18), (-7.15, -6.60)):
        o = rect(0.015, y0, 0.36, y1, 0.015, 3)
        leaf(h, down, o, 0.006, "perforated", 0.003)
        for q in inset(rect(0.015, y0, 0.36, y1), 0.022):
            screw(h, lambda a, b, d=0.0: down(a, b, d + 0.006), *q, 0.006)
    o = rect(0.44, -7.47, 0.74, -6.73, 0.02, 4)
    band(h, down, o, [(0, 0), (0, 0.012), (0.004, 0.016), (0.022, 0.016), (0.026, 0.010)], "sw_silver")
    flat(h, down, inset(o, 0.025), 0.0105, "sw_white")


def door(h, wall):
    """The way out: it lies in a rubber seal, and its window can be let down."""
    (y0, z0), (y1, z1) = np.min(LEAF, 0), np.max(LEAF, 0)
    at = lambda y, z, d=0.0: wall(y, z, d - DEEP)
    flat(h, at, LEAF, 0.0, "lining", [PANE])
    band(h, wall, LEAF, [(-0.013, 0.0), (-0.010, 0.006), (-0.002, 0.009), (0.007, 0.006), (0.011, -DEEP)], "sw_soft")
    band(h, at, PANE, [(-0.030, 0.0), (-0.027, 0.007), (-0.016, 0.012), (-0.004, 0.009), (0.0, 0.0), (0.001, -0.026)], "sw_soft")
    hazard(h, wall, y0 + 0.08, y1 - 0.02, z1 + 0.014, z1 + 0.042, 0.0012)
    for q in ((y0 + 0.20, z1 - 0.045), (y1 - 0.17, z1 - 0.045), (y0 + 0.045, 3.06), (y0 + 0.045, 2.72), (y1 - 0.045, 3.06), (y1 - 0.045, 2.40), (y0 + 0.045, 1.90), (y1 - 0.045, 1.90), (y0 + 0.25, 1.70), (y1 - 0.25, 1.70)):
        screw(h, at, *q)
    # The latch of the window
    w0, w1 = np.min(PANE, 0), np.max(PANE, 0)
    mid = (w0[0] + w1[0]) / 2
    leaf(h, at, rect(mid - 0.050, w1[1] - 0.004, mid + 0.050, w1[1] + 0.026, 0.008, 3), 0.022, "sw_soft")
    leaf(h, at, rect(mid - 0.013, w1[1] - 0.110, mid + 0.013, w1[1] + 0.004, 0.010, 3), 0.018, "sw_silver")
    # The bar across the pane that it slides with
    h.box(at(w0[0] + 0.002, w1[1] - 0.030, -0.012), at(w1[0] - 0.002, w1[1] - 0.006, 0.002), "sw_soft")
    # Hinges at the rear
    for z in (1.98, 3.00):
        plate = rect(y1 + 0.020, z - 0.105, y1 + 0.075, z + 0.105, 0.006, 2)
        leaf(h, wall, plate, 0.010, "feet", 0.003)
        h.cyl(wall(y1 + 0.012, z - 0.055, 0.016), wall(y1 + 0.012, z + 0.055, 0.016), 0.012, "sw_silver", 12)
        for d in (-0.078, 0.078):
            bolt(h, lambda a, b, c=0.0: wall(a, b, c + 0.010), y1 + 0.049, z + d, 0.0115)
    for a in (-0.021, 0.021):
        for b in (-0.026, 0.026):
            bolt(h, at, y1 - 0.075 + a, 2.68 + b, 0.0075)
    handle(h, at, y0 + 0.060, 2.33)
    # Bars to hold on to
    rail(h, wall(y0 - 0.045, 2.10), wall(y0 - 0.045, 2.95), (-1, 0, 0), 0.011, "sw_black", 0.050)
    rail(h, wall(-6.185, 1.98), wall(-6.185, 3.02), (-1, 0, 0))
    # The sill
    floor = lambda y, x, d=0.0: V(x, y, FLOOR + d)
    h.add([floor(y0, INSIDE - 0.10, 0.003), floor(y1, INSIDE - 0.10, 0.003), floor(y1, INSIDE + DEEP, 0.003), floor(y0, INSIDE + DEEP, 0.003)], "chequer")
    f = h.faces.pop()
    h.faces.append(f if f[1][0][2] > 0 else (f[0][::-1], -f[1], *f[2:]))
    hazard(h, floor, y0, y1, INSIDE - 0.138, INSIDE - 0.10, 0.003)


def bolt(m, at, u, v, r):
    """With a washer and six sides."""
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r * 1.35, 0), (r * 1.3, r * 0.2), (r * 0.9, r * 0.22)], "sw_steel", o, out, 12)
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


# ---- The panels beside the doors

def side_panel(k, name, door_side, frame):
    """For driving while the driver looks out of the window. Both have the same things; on each of them the door is on the other side."""
    s, g = door_side, frame.view
    outline = rounded(rect(-0.095, 0.0, 0.095, 0.85), 0.012, 4)
    k.slab(k.base, frame, outline, 0.0, 0.005, "black", layer=0)
    f = cab.Frame(frame(0, 0, 0.005), frame.right, frame.up, g)
    for v in (0.025, 0.185, 0.365, 0.545, 0.700, 0.825):
        for u in (-0.081, 0.081):
            g.screw(u, v)
    # Horn, doors of the train
    cab.toggle(k, f, s * 0.018, 0.767, f"switch_horn_{name}", "ball")
    for high, v in ((True, 0.784), (False, 0.750)):
        cab.horn(g.at(s * 0.060 - 0.006, v, scale=1.5), high)
    cab.toggle(k, f, 0.0, 0.655, f"switch_doors_{name}", "bar", colour="white")
    for v, closing in ((0.681, True), (0.631, False)):
        q = g.at(s * 0.052, v, scale=1.2)
        for a in (-1, 1):
            q.box(a * 0.0048, 0, 0.0088, 0.0150, WHITE, 0.0008)
            q.box(a * 0.0048, 0.0032, 0.0035, 0.0038, WHITE, 0.0006)
            q.arrow(a * 0.0150, 0, 180 if (a > 0) == closing else 0, 0.0095, 0.0009, head=0.0036)
    # Train protection
    cab.toggle(k, f, s * 0.020, 0.545, f"switch_watchful_{name}", "ball", colour="orange")
    cab.button(k, f, -s * 0.030, 0.545, f"button_order_{name}", "red", r=0.0125)
    for u, order in ((s * 0.020, False), (-s * 0.030, True)):
        q = g.at(u, 0.597, scale=1.25)
        cab.signal(q.at(0, 0, 90))
        q.stroke([(0, -0.0075), (0, -0.0120)], 0.0008)
        if order:
            q.arrow(0, -0.001, 0, 0.018, 0.0008)
        else:
            q.stroke([(0.0055, 0.000), (0.0075, -0.0045), (0.0115, 0.0075)], 0.0009)
    # Direction
    for u, forward in ((s * 0.022, False), (-s * 0.030, True)):
        cab.button(k, f, u, 0.442, f"button_{'forward' if forward else 'reverse'}_{name}", "white", lambda q, u=u: cab.big_arrow(q, 0 if u > 0 else 180), r=0.0125)
    # Traction, and the brake of the locomotive
    u, v = -s * 0.006, 0.325
    turner(k, f, u, v, f"lever_shunt_{name}")
    for a, t in ((-30, "0"), (0, "T-"), (30, "T+")):
        g.text(t, u + s * 0.044 * math.sin(math.radians(a)), v - 0.044 * math.cos(math.radians(a)) - 0.003, 0.0100)
    c = -s * 0.058, v - 0.004
    q = g.at(*c)
    q.text("SOS", 0, -0.0042, 0.0120)
    k.slab(k.part(f"button_sos_{name}", f.stand(*c)), f, rect(c[0] - 0.016, c[1] - 0.009, c[0] + 0.016, c[1] + 0.009, 0.003, 2), 0.0, 0.0022, "black")
    v = 0.190
    turner(k, f, u, v, f"lever_brake_{name}")
    cab.brake(g.at(u + s * 0.034, v - 0.048, scale=1.5), True)
    cab.brake(g.at(u - s * 0.034, v - 0.048, scale=1.5), False)


def turner(k, f, u, v, name):
    """A lever that is turned, with a ball at its end and a white pointer on the other side."""
    m = k.part(name, f.stand(u, v))
    at = lambda a, b, h: f(u + a, v + b, h)
    k.base.lathe([(0.0215, 0), (0.0215, 0.002), (0, 0.002)], "sw_soft", f(u, v), f.out, 20)
    a = np.radians(np.linspace(-60, 240, 17))
    k.slab(m, f, [(u + 0.0225 * math.cos(t), v + 0.0225 * math.sin(t)) for t in a] + [(u, v - 0.033)], 0.002, 0.0055, "ring", layer=None)
    flat(m, lambda a, b, h=0.0: at(a, b, h), [(0.0225 * math.cos(t), 0.0225 * math.sin(t)) for t in a] + [(0, -0.033)], 0.0060, "sw_ring")
    m.lathe([(0.0190, 0.005), (0.0190, 0.020), (0.0165, 0.0245), (0.0, 0.0250)], "sw_black", at(0, 0, 0), f.out, 18, 40)
    screw(m, lambda a, b, h=0.0: at(a, b, h + 0.0248), 0, -0.002, 0.0048)
    m.tube([at(0, 0.006, 0.016), at(0, 0.026, 0.021), at(0, 0.050, 0.029), at(0, 0.066, 0.033)], [0.0125, 0.0092, 0.0070, 0.0066], "sw_black", 10, caps=False)
    cab.ball(m, at(0, 0.077, 0.036), 0.0135, f.up, "sw_black", 12)


# ---- The wall behind the driver

def rear(k):
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    arch = [(p[0] - 0.02, p[2] - 0.02) for p in SECTION]
    m.add([V(x, BACK, z) for x, z in [(-1.40, FLOOR), (1.40, FLOOR)] + arch[::-1] + [(-x, z) for x, z in arch]], "lining")
    for x0, x1 in ((-1.38, -0.375), (0.375, 1.38)):
        leaf(m, at, rect(x0, FLOOR, x1, FLOOR + 0.075), 0.008, "kick", 0.003)
    # A strip covers the joint to the ceiling.
    leaf(m, at, rect(-1.19, 3.618, 1.19, CEILING), 0.016, "sw_soft", 0.004)
    machine_door(k, at)
    # Cupboards: behind the driver a narrow one, on the other side two large ones
    cupboard(m, at, -0.905, -0.405, 2.27, 3.52, slots=(2.36, 2.72), columns=2)
    cupboard(m, at, -0.905, -0.405, 1.73, 2.24)
    cupboard(m, at, -1.335, -0.935, 1.73, 2.22)
    cupboard(m, at, 0.405, 0.865, 1.73, 3.52, slots=(3.10, 3.40), columns=2)
    cupboard(m, at, 0.895, 1.335, 2.30, 3.42)
    # Beside the cover below the black panel there is a switch for the light.
    leaf(m, lambda x, z, d=0.0: at(x, z, d + 0.016), rect(-1.02, 2.10, -0.975, 2.17, 0.004, 2), 0.004, "sw_white")
    cab.block(m, lambda x, z, d: at(-0.9975 + x, 2.135 + z, 0.020 + d), (-0.010, -0.019, 0), (0.010, 0.019, 0.005), "sw_soft")
    extinguisher(m, 1.115, BACK - 0.095)
    # Two hooks for coats
    for x in (0.52, 0.74):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 2.95, 0.016), (0, -1, 0), 12)
        m.tube([at(x, 2.95, 0.018), at(x, 2.945, 0.045), at(x, 2.950, 0.062), at(x, 2.975, 0.070)], [0.006, 0.006, 0.006, 0.007], "sw_steel", 8)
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
        m.lathe([(0.019, 0), (0.019, 0.010), (0.016, 0.017), (0.0, 0.018)], "sw_black", top(x0 + 0.040, z), (0, -1, 0), 14, 40)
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
    m.lathe([(0.0, 0.0), (0.060, 0.0), (0.070, 0.012), (0.071, 0.02), (0.071, 0.40), (0.066, 0.435), (0.048, 0.465), (0.022, 0.480), (0.022, 0.500), (0.0, 0.500)], "sw_red", (x, y, z), (0, 0, 1), 20, 50)
    m.lathe([(0.0715, 0.14), (0.0718, 0.145), (0.0718, 0.30), (0.0715, 0.305)], "sw_white", (x, y, z), (0, 0, 1), 20)
    m.box((x - 0.016, y - 0.016, z + 0.495), (x + 0.016, y + 0.016, z + 0.535), "sw_steel")
    m.box((x - 0.011, y - 0.10, z + 0.535), (x + 0.011, y + 0.02, z + 0.545), "sw_black")
    m.tube([(x, y - 0.012, z + 0.520), (x + 0.05, y - 0.03, z + 0.52), (x + 0.088, y - 0.03, z + 0.45), (x + 0.086, y - 0.03, z + 0.30), (x + 0.082, y - 0.03, z + 0.18)], 0.009, "sw_soft", 8)
    for h in (0.10, 0.36):
        m.lathe([(0.0735, h), (0.0745, h + 0.002), (0.0745, h + 0.023), (0.0735, h + 0.025)], "sw_soft", (x, y, z), (0, 0, 1), 20)
        m.box((x - 0.03, y + 0.06, z + h), (x + 0.03, y + 0.095, z + h + 0.025), "sw_soft")


def black_panel(k):
    """Fuses, parking brake, battery, and the switches that cut out the train protection."""
    r = k.sheet.region(3594, 540, 0, 0, 0.40, 1.33, 0.64)
    f = cab.Frame((-1.335, BACK, 2.25), (1, 0, 0), (0, 0, 1), r)
    m = k.base
    k.slab(m, f, rounded([(0, 0), (0.40, 0), (0.40, 1.33), (0.085, 1.33), (0, 1.13)], [0.008, 0.008, 0.008, 0.02, 0.02], 3), 0.0, 0.012, "black", layer=0)
    f = cab.Frame(f(0, 0, 0.012), f.right, f.up, r)
    for q in ((0.016, 0.02), (0.384, 0.02), (0.016, 0.42), (0.384, 0.42), (0.016, 0.80), (0.384, 0.80), (0.016, 1.10), (0.384, 1.31), (0.12, 1.31)):
        screw(m, lambda a, b, h=0.0: f(a, b, h), *q, 0.0065)
    paper, ink = (0.80, 0.80, 0.78), (0.18, 0.18, 0.18)
    named = {(0, 2): "light", (1, 0): "horn_high", (1, 1): "horn_low"}
    for row, (u, v, n) in enumerate(((0.060, 1.080, 20), (0.060, 0.880, 10))):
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
    # Lamps against the direction, parking brake, battery
    cab.toggle(k, f, 0.080, 0.570, "switch_signal_lamps", "knob")
    for v, a in ((0.605, False), (0.535, True)):
        cab.lamp_sign(r.at(0.110, v), 3, a)
    cab.button(k, f, 0.165, 0.560, "button_parking_on", "red", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135, lamp="lamp_parking")
    cab.button(k, f, 0.240, 0.535, "button_parking_off", "green", lambda q: q.text("P", 0, -0.0045, 0.013), r=0.0135)
    cab.brake(r.at(0.165, 0.602), False, 1.2)
    cab.brake(r.at(0.240, 0.577), True, 1.2)
    cab.button(k, f, 0.325, 0.615, "button_battery_on", "white", lambda q: (q.box(0, 0, 0.012, 0.008, cab.INK, 0.0009), q.text("+", 0, -0.002, 0.007, cab.INK)), r=0.0135)
    cab.button(k, f, 0.325, 0.515, "button_battery_off", "white", lambda q: (q.box(0, 0, 0.012, 0.008, cab.INK, 0.0009), q.stroke([(-0.007, -0.006), (0.007, 0.006)], 0.0010, cab.INK)), r=0.0135)
    # Cutting out
    for u, name, label in ((0.110, "lzb", "LZB"), (0.200, "pzb", "PZB"), (0.290, "sifa", "SIFA")):
        cab.toggle(k, f, u, 0.395, f"switch_{name}", "knob")
        r.text(label, u, 0.436, 0.0110)
        r.text("I", u, 0.3605, 0.0085)
        r.text("0", u + 0.030, 0.3915, 0.0085)
    r.stroke([(0.075, 0.470), (0.325, 0.470)], 0.0008)
    # An empty field below, with the cover of a socket
    k.slab(m, f, rect(0.055, 0.075, 0.345, 0.290, 0.006, 2), 0.0, 0.003, "black")
    for q in inset(rect(0.055, 0.075, 0.345, 0.290), 0.014):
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
    return [(0.90, 0.0), (0.985, 0.012), (1.0, t * 0.30), (1.0, t * 0.62), (0.985, t * 0.80), (0.94, t * 0.93), (0.88, t * 0.99), (seam + 0.02, t), (seam, t - 0.006), (seam - 0.02, t), (0.55, t * 1.05), (0.25, t * 1.07)]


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
    folds = 6
    profile = [(0.0, 0.165)]
    for i in range(folds):
        z = 0.165 + 0.020 * i
        profile += [(0.030, z + 0.002), (0.0, z + 0.010), (0.030, z + 0.018)]
    o = rounded(rect(-0.215, -0.215, 0.215, 0.215), 0.05, 4)
    rows = [inset(o, d) for d, _ in profile]
    s.grid(np.array([[up(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(o))]), "sw_soft", closed_u=True)
    s.box((-0.205, -0.215, 0.285), (0.205, 0.205, 0.325), "sw_black", 0.012)
    for a, b in ((-1, -0.10), (1, 0.02)):
        # Handles for height and place
        s.tube([(a * 0.19, b, 0.30), (a * 0.25, b, 0.30), (a * 0.265, b - 0.02, 0.295), (a * 0.265, b - 0.10, 0.285)], 0.007, "sw_black", 8)
    cushion = rounded([(-0.245, -0.26), (0.245, -0.26), (0.240, 0.22), (-0.240, 0.22)], [0.11, 0.11, 0.05, 0.05], 7)
    # The sides of the cushion are higher than its middle.
    dish = lambda a, b, h: V(a, b, 0.325 + h + (0.020 * smooth(0.08, 0.22, abs(a)) - 0.012 * smooth(-0.15, -0.27, b)) * smooth(0.05, 0.12, h))
    pillow(s, dish, cushion, soft(0.125))
    lean = unit(V(0, 0.17, 1))
    side = np.cross(V(1, 0, 0), lean)
    o = V(0, 0.285, 0.41)
    back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b + side * (h + (0.022 * smooth(0.09, 0.21, abs(a)) + 0.014 * smooth(0.30, 0.05, b)) * smooth(0.05, 0.10, h))
    spine = rounded([(-0.215, 0.0), (0.215, 0.0), (0.245, 0.34), (0.185, 0.60), (-0.185, 0.60), (-0.245, 0.34)], [0.06, 0.06, 0.12, 0.09, 0.09, 0.12], 6)
    pillow(s, back, spine, soft(0.110))
    # Its back is a shell.
    shell_back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b - side * h
    pillow(s, shell_back, inset(spine, 0.012), [(1.0, -0.02), (1.0, 0.008), (0.96, 0.022), (0.85, 0.030), (0.4, 0.034)], "sw_black")
    head = rounded(rect(-0.140, 0.0, 0.140, 0.225), 0.075, 7)
    top = o + lean * 0.612 - side * 0.004
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b + side * h, head, soft(0.085, 0.72))
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b - side * h, head, [(0.90, 0.0), (0.99, 0.006), (0.96, 0.016), (0.80, 0.024), (0.4, 0.026)])
    for a in (-0.06, 0.06):
        s.cyl(o + V(a, 0, 0) + lean * 0.56 + side * 0.035, o + V(a, 0, 0) + lean * 0.66 + side * 0.035, 0.007, "sw_steel", 8, caps=False)
    for a in (-1, 1):
        arm = rounded(rect(-0.038, -0.17, 0.038, 0.17), 0.030, 6)
        pillow(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 + h), arm, [(0.90, 0.0), (0.99, 0.006), (1.0, 0.030), (0.97, 0.052), (0.88, 0.064), (0.5, 0.068)])
        flat(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 - h), inset(arm, 0.003), 0.0, "sw_black")
        s.tube([(a * 0.225, 0.30, 0.52), (a * 0.275, 0.27, 0.53), (a * 0.290, 0.21, 0.56), (a * 0.292, 0.16, 0.583)], 0.013, "sw_black", 8)
        s.lathe([(0.026, 0), (0.026, 0.012), (0.020, 0.018), (0, 0.018)], "sw_black", (a * 0.245, 0.275, 0.52), (a, 0, 0), 12, 40)
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build(k):
    shell(k.base)
    rear(k)
    # The driver sits on the right.
    side_panel(k, "right", 1, cab.Frame((-INSIDE, -7.240, 2.36), (0, 1, 0), (0, 0, 1), k.sheet.region(2950, 540, -0.097, 0, 0.194, 0.85)))
    side_panel(k, "left", -1, cab.Frame((INSIDE, -7.240, 2.36), (0, -1, 0), (0, 0, 1), k.sheet.region(3272, 540, -0.097, 0, 0.194, 0.85)))
    # A foot switch beside each door
    floor = cab.Frame((0, 0, FLOOR), (-1, 0, 0), (0, -1, 0))
    for name, u in (("right", 1.13), ("left", -1.13)):
        v = 7.02
        k.base.lathe([(0.052, 0), (0.050, 0.003), (0.044, 0.004), (0.043, 0.001)], "sw_steel", floor(u, v), floor.out, 24, 40)
        m = k.part(f"pedal_window_{name}", floor.stand(u, v))
        m.lathe([(0.042, 0.001), (0.041, 0.010), (0.034, 0.015), (0, 0.018)], "sw_silver", floor(u, v), floor.out, 24, 50)
    seat(k.base, EYE[0], -7.12)
    seat(k.base, 0.80, -7.10, 6)
