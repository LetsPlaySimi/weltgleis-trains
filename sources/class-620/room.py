"""The room around the desk: lining, windows from inside, cupboards, the wall behind the driver, ceiling and seat.

One of the photos [a] of cab.py shows the right side of the room: the wide pillar with the two small devices, the window in its black frame, the box
beside the desk, the cupboard with the fuses, and the blind. The left side is an estimate from the small piece of it in two photos. The wall
behind the driver, the floor and the foot of the seat are estimates.
"""
import math
import numpy as np
from mathutils import Matrix
import cab
import hood
from measures import *
from scene import TILED
from section import offset
from shapes import *
from sheet import COLOURS, WHITE

IN = 0.070  # from the skin to the lining
PILLAR = 1.96  # the node of hood.py where the lining begins beside the windscreen
HEAD = 3.285  # lower edge of the lining above the windscreen


def inner(t, z, d=IN):
    """The lining for x > 0: t is the node along the front, see hood.py."""
    return hood.at(t, z) - hood.slope(t, z) * d


def last(z):
    """The node where the wall behind the driver meets the lining."""
    a, b = 4.0, 9.0
    for _ in range(40):
        c = (a + b) / 2
        a, b = (c, b) if inner(c, z)[1] < BACK else (a, c)
    return (a + b) / 2


def around(z, d=IN):
    """The lining at one height, from the back on the right side around the front to the left: x and y."""
    ts = np.concatenate([np.linspace(0, 2, 9)[:-1], np.linspace(2, 4.5, 14)[:-1], np.linspace(4.5, last(z), 9)])
    half = [inner(t, z, d) for t in ts]
    if half[-1][1] < BACK:
        half.append(np.array([half[-1][0], BACK, z]))  # the nose ends before the wall behind the driver
    return [(-float(p[0]), float(p[1])) for p in half[::-1]] + [(float(p[0]), float(p[1])) for p in half[1:]]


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


# ---- Lining and windows

# y, z of the clear field of the side window, see hood.side_window. From inside it has a wide black frame. [a]
VIEW = [(-11.27, 2.10), (-11.27, 2.97), (-11.43, 2.91), (-11.56, 2.82), (-11.70, 2.62), (-11.76, 2.53), (-11.76, 2.10)]
CUT = [(-11.235, 2.155), (-11.235, 2.950), (-11.440, 2.877), (-11.570, 2.775), (-11.686, 2.630), (-11.686, 2.155)]  # the opening in the lining [a]
CLEAR = [(-11.310, 2.260), (-11.310, 2.815), (-11.367, 2.782), (-11.440, 2.720), (-11.515, 2.633), (-11.515, 2.260)]  # inside the black frame [a]
SILL = 1.190, 2.135  # below the window the wall is thicker: x and z of its edge [a]


def lining(k):
    h = Mesh()
    top = CEIL + 0.03
    zs = [float(z) for z in np.linspace(FLOOR, top, 15)]
    ts = [PILLAR, 2.33, 2.67, 3, 3.25, 3.5, 3.75, 4, 4.5]
    h.grid(np.array([[inner(t, z) for z in zs] for t in ts]), "cab_lining", flip=True)
    f = offset(hood.cheek, -IN)
    line = [(float(hood.at(4.5, z)[1]), z) for z in zs] + [(BACK + 0.02, z) for z in zs[::-1]]
    cut = rounded(CUT, [0.02, 0.03, 0.06, 0.06, 0.04, 0.02], 3)
    h.surface(f, line, "cab_lining", holes=[cut], step=(0.16, 0.16), flip=True)
    # The window: a black frame between the lining and the glass
    clear = rounded(CLEAR, [0.008, 0.02, 0.03, 0.03, 0.02, 0.008], 3)
    h.rim(offset(hood.cheek, -0.045), cut, "cab_lining", IN - 0.045)
    h.surface(offset(hood.cheek, -0.045), cut, "sw_soft", holes=[clear], step=(0.16, 0.16), flip=True)
    h.rim(offset(hood.cheek, -0.012), clear, "sw_soft", 0.033)
    h.surface(offset(hood.cheek, -0.040), rounded(inset(VIEW, -0.030), 0.05, 3), "sw_soft", holes=[clear], step=(0.16, 0.16))  # its back, for the view from outside
    out = inset(cut, -0.014)
    h.surface(offset(hood.cheek, -IN - 0.008), out, "sw_soft", holes=[inset(cut, 0.004)], step=(0.16, 0.16), flip=True)
    h.rim(offset(hood.cheek, -IN + 0.002), out, "sw_soft", 0.010, inward=False)
    # The thicker wall below the window, and a speaker in it
    x, z = SILL
    ys = [float(y) for y in np.linspace(-12.10, BACK + 0.02, 12)]
    h.grid(np.array([[V(offset(hood.cheek, -IN)(y, z + 0.018)[0] + 0.01, y, z + 0.018), V(x + 0.030, y, z + 0.012), V(x + 0.010, y, z + 0.004), V(x + 0.002, y, z - 0.008), V(x, y, z - 0.030), V(x, y, FLOOR)] for y in ys]), "cab_lining", flip=True)
    h.lathe([(0.055, 0), (0.054, 0.005), (0.048, 0.007), (0, 0.004)], "sw_black", V(x, -11.580, 1.800), V(-1, 0, 0), 24, 40)
    # Beside the windscreen: from the lining to the glass, and the printed edge of the glass
    zs = [float(z) for z in np.linspace(2.0, 3.40, 12)]
    h.grid(np.array([[p for p in (inner(PILLAR, z), hood.at(PILLAR, z) + V(0.0, 0.016, 0))] for z in zs]), "sw_soft", flip=False)
    # Above the windscreen
    xs = np.linspace(0, PILLAR, 8)
    h.grid(np.array([[inner(t, z) for z in (HEAD, (HEAD + top) / 2, top)] for t in xs]), "cab_lining", flip=True)
    h.grid(np.array([[inner(t, HEAD), hood.at(t, HEAD) + V(0, 0.016, 0)] for t in xs]), "sw_soft", flip=True)
    low, high = 2.10, HEAD + 0.02
    edge = [(0, low)] + [(float(hood.at(PILLAR, z)[0]), z) for z in np.linspace(low, high, 9)] + [(0, high)]
    clear = rounded(hood.CLEAR, [0, 0.10, 0.10, 0], 3)
    ring = edge + clear[::-1]
    h.surface(offset(hood.front, -0.013), ring, "sw_soft", step=(0.16, 0.16), flip=True)
    k.base.extend(h)
    k.base.extend(h, MIRROR_X)


def windows(k):
    """Handle and lock of the side windows, the signs for the emergency exit, and small devices on the pillars. [a]"""
    m = k.base
    for s in (-1, 1):
        f = lambda y, z, d=0.0: (lambda p: V(s * p[0], p[1], p[2]))(offset(hood.cheek, -0.045 - d)(y, z))
        rail(m, f(-11.630, 2.255), f(-11.625, 2.435), f(-11.6, 2.3, 1) - f(-11.6, 2.3), 0.008, "sw_black", 0.034)
        leaf(m, f, rounded(rect(-11.440, 2.190, -11.385, 2.222), 0.004, 2), 0.014, "sw_black", 0.003)
        for y in (-11.425, -11.400):
            screw(m, lambda a, b, d=0.0: f(a, b, d + 0.014), y, 2.210, 0.006)
        # A green sign: the window is an emergency exit
        g = lambda y, z, d=0.0: (lambda p: V(s * p[0], p[1], p[2]))(offset(hood.cheek, -IN - d)(y, z))
        y, z = -11.737, 2.470
        o, right = g(y, z, 0.004), unit(g(y + 0.01, z) - g(y - 0.01, z)) * s
        e = cab.Frame(o, right, g(y, z + 0.01) - g(y, z - 0.01), k.sheet.region(2404 + 100 * (s > 0), 4, -0.028, -0.030, 0.056, 0.060, 1.0))
        e.view.fill(rect(-0.0275, -0.0295, 0.0275, 0.0295), SIGN)
        e.view.box(0, 0, 0.046, 0.050, WHITE, 0.0009)
        man(e.view, -s)
        k.slab(m, e, rounded(rect(-0.027, -0.029, 0.027, 0.029), 0.003, 2), 0.0, 0.0015, "green", layer=None)
        devices(k, s)


def man(g, d):
    """A person who climbs out of a window."""
    g.disc(0.004 * d, 0.0145, 0.0032)
    g.stroke([(0.002 * d, 0.010), (-0.004 * d, 0.000)], 0.0038)
    g.stroke([(0.001 * d, 0.008), (0.010 * d, 0.004)], 0.0020)
    g.stroke([(-0.004 * d, 0.000), (0.006 * d, -0.002), (0.005 * d, -0.010)], 0.0024)
    g.stroke([(-0.004 * d, 0.000), (-0.006 * d, -0.008), (-0.013 * d, -0.012)], 0.0024)
    g.box(0.013 * d, -0.004, 0.0022, 0.030)


def devices(k, s):
    """On the pillar: a lamp on a cord, and at the right side also a socket with a cord; above them a plate with the numbers of the vehicle. [a]"""
    m = k.base

    def place(t, z):
        p, n = inner(t, z), hood.slope(t, z)
        o, n = V(s * p[0], p[1], p[2]), V(-s * n[0], -n[1], -n[2])
        up = unit(V(0, 0, 1) - n * n[2])
        return cab.Frame(o, np.cross(up, n), up)
    top, low, reel = place(4.25, 2.680), place(4.75, 2.500), place(5.10, 2.280)
    a, b = low(0, 0, 0.020), top(0, 0, 0.032)
    d, long = unit(b - a), float(np.linalg.norm(b - a))
    cab.block(m, lambda p, q, h: top(p, q, h), (-0.012, -0.030, 0.0), (0.012, 0.000, 0.020), "sw_soft")
    m.lathe([(0.0, 0.0), (0.008, 0.004), (0.0110, 0.015), (0.0110, long * 0.60), (0.0145, long * 0.66), (0.0145, long - 0.040), (0.0170, long - 0.032), (0.0170, long - 0.004), (0.014, long), (0, long - 0.002)], "sw_silver", a, d, 14, 40)
    m.lathe([(0.0155, long * 0.68), (0.0155, long * 0.76)], "sw_red", a, d, 14, 40)
    m.lathe([(0.0155, long * 0.79), (0.0155, long * 0.85)], "sw_green", a, d, 14, 40)
    m.lathe([(0.030, 0), (0.030, 0.022), (0.026, 0.028), (0, 0.028)], "sw_grey", reel(0, 0), reel.out, 18, 40)
    e = a - d * 0.060
    m.tube([a, e], 0.0022, "sw_soft", 5)
    cab.coil(m, [e, e - d * 0.030 + V(0, 0, -0.020), reel(0.030, 0.045, 0.016), reel(0.024, 0.010, 0.012)], 0.0100, 0.0031, 20)
    if s < 0:
        d = place(5.52, 2.610)
        cab.block(m, lambda p, q, h: d(p, q, h), (-0.016, -0.030, 0.0), (0.016, 0.040, 0.006), "sw_black")
        cab.block(m, lambda p, q, h: d(p, q, h), (-0.009, -0.032, 0.006), (0.009, 0.000, 0.022), "sw_soft")
        a = d(0, -0.032, 0.014)
        b = a + V(0, -0.030, -0.085)
        m.tube([a, b], 0.0022, "sw_soft", 5)
        cab.coil(m, [b, (b + reel(-0.030, 0.0, 0.016)) / 2 + V(0, 0, -0.020), reel(-0.045, -0.006, 0.016), reel(-0.024, 0.004, 0.012)], 0.0100, 0.0031, 22)
    # Letters directly on the lining
    e = place(3.10, 3.080)
    e.view = k.sheet.region(2604 + 270 * (s > 0), 4, -0.080, -0.130, 0.160, 0.260, 1.0)
    e.view.box(0, 0, 0.160, 0.260, PAPER)
    for z, text, size in ((0.090, "Führerraum", 0.0150), (0.005, "MAX: R 147 t", 0.0210), (-0.055, "Höchstgeschwindigkeit", 0.0090), (-0.078, "140 km/h", 0.0150)):
        e.view.text(text, 0, z, size, INK)
    k.slab(m, e, rect(-0.078, -0.128, 0.078, 0.128), 0.0, 0.0006, "white", layer=None)


PAPER = (0.797, 0.797, 0.782)  # as cab_lining
INK = (0.16, 0.17, 0.19)
SIGN = (0.05, 0.42, 0.31)


BOX = 0.580, -0.390, -0.115  # u, v and w of the near corner of the boxes beside the desk [a]


def shelf(k):
    """Beside the desk there is a box up to the wall on each side. Behind the panels its top goes on to the windscreen. [a]"""
    m = k.base
    u0, v0, w0 = BOX
    top = DESK + w0
    line = [q for q in [(-x, AHEAD - y) for x, y in around(top)] if q[1] > v0 + 0.002]
    u = max(abs(line[0][0]), abs(line[-1][0]))
    e = 1 if line[0][0] > 0 else -1
    path = [(e * u, v0), *line, (-e * u, v0), (-e * u0, v0), (-e * u0, -0.32), (-e * 0.36, 0.04), (e * 0.36, 0.04), (e * u0, -0.32), (e * u0, v0)]
    pts, tris = triangulate(path)
    for t in tris:
        q = np.array([cab.P(*pts[i], w0) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "cab_cover")
    for s in (-1, 1):
        # The edge beside the knees of the driver leans. At the left side this is an estimate.
        f = cab.Frame(cab.P(u0 if s > 0 else -u, v0, FLOOR - DESK), (-1, 0, 0), (0, 0, 1))
        at = lambda a, b, h=0.0: f(a - u0 if s > 0 else u - a, b, h)
        h, knee, in_ = top - FLOOR, 0.545, 0.750
        edge = [(u0, h), (in_, knee), (in_, 0)]
        flat(m, at, edge + [(u, 0), (u, h)], 0.0, "cab_cover")
        for (a, b), (c, d) in zip(edge, edge[1:]):
            for q in ((cab.P(s * u0, -0.322, b + FLOOR - DESK), at(a, b), at(c, d)), (cab.P(s * u0, -0.322, b + FLOOR - DESK), at(c, d), cab.P(s * u0, -0.322, d + FLOOR - DESK))):
                q = np.array(q)
                m.add(q if newell(q) @ (cab.P(0, -0.7) - q.mean(0)) > 0 else q[::-1], "cab_cover")
        m.tube([at(u0, h - 0.004), at(u, h - 0.004)], 0.006, "cab_cover", 6, caps=False)
        # A lid above and a door below it, with black locks
        leaf(m, at, rounded([(0.612, h - 0.078), (1.134, h - 0.078), (1.128, h - 0.010), (0.594, h - 0.010)], 0.006, 2), 0.012, "cab_cover", 0.004)
        leaf(m, at, rounded([(0.772, 0.100), (1.078, 0.100), (1.078, 0.420), (1.134, h - 0.086), (0.616, h - 0.086), (0.772, knee - 0.045)], 0.012, 2), 0.012, "cab_cover", 0.004)
        for a in (0.733, 1.062):
            cab.lock(m, lambda p, q, d=0.0: at(p, q, d + 0.012), a, h - 0.044)
        flat(m, at, rect(in_, 0, u, 0.07), 0.004, "cab_kick")
        if s > 0:
            rail(m, at(0.895, h, -0.014), at(1.085, h, -0.014), (0, 0, 1), 0.0095, "sw_black", 0.050)
            # A bin for waste on the door
            box = lambda a, b, c: at(a, b, c + 0.012)
            for a0, a1, b0, b1, h0, h1 in ((0.800, 0.930, 0.300, 0.305, 0.0, 0.085), (0.800, 0.804, 0.300, 0.580, 0.0, 0.085), (0.926, 0.930, 0.300, 0.580, 0.0, 0.085), (0.800, 0.930, 0.300, 0.540, 0.081, 0.085), (0.930, 1.010, 0.300, 0.560, 0.0, 0.003)):
                cab.block(m, box, (a0, b0, h0), (a1, b1, h1), "sw_silver")


# ---- Ceiling and blind

def blind(k):
    """The blind of the windscreen in its black frame. In the photo it is half down; here it is higher, so that the driver sees the signals. [a]"""
    m = k.base
    f = lambda t, z, d: (lambda p: V(math.copysign(p[0], t) if t else 0.0, p[1], p[2]))(inner(abs(t), z, IN + d))
    for s in (-1, 1):
        # Rails at both sides
        P = np.array([[f(s * t, z, d) for t, d in ((PILLAR - 0.03, -0.01), (PILLAR - 0.03, 0.030), (PILLAR + 0.10, 0.030), (PILLAR + 0.10, -0.01))] for z in np.linspace(2.05, HEAD + 0.05, 10)])
        m.grid(P, "sw_soft", flip=s > 0)
    ts = np.linspace(-PILLAR, PILLAR, 15)
    # The box of the blind
    P = np.array([[f(t, z, d) for z, d in ((HEAD - 0.005, -0.01), (HEAD - 0.005, 0.052), (HEAD + 0.010, 0.062), (HEAD + 0.065, 0.062), (HEAD + 0.075, 0.052), (HEAD + 0.075, -0.01))] for t in ts])
    m.grid(P, "sw_soft", flip=True)
    low = 3.070
    P = np.array([[f(t, z, 0.018) for z in (HEAD, (HEAD + low) / 2, low)] for t in ts])
    m.grid(P, "cab_blind", flip=False)
    P = np.array([[f(t, z, 0.0165) for z in (HEAD, (HEAD + low) / 2, low)] for t in ts])
    m.grid(P, "sw_shade", flip=True)
    m.tube([f(t, low, 0.018) for t in ts], 0.0085, "sw_grey", 8)


def ceiling(k):
    m = k.base
    pts, tris = triangulate(around(CEIL, IN - 0.03))  # its edge is behind the lining
    for t in tris:
        q = np.array([V(*pts[i], CEIL) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "cab_lining")
    down = lambda x, y, d=0.0: V(x, y, CEIL - d)
    # Large panels with dark joints between them [a]
    for o in (rect(-0.74, -11.62, 0.74, -11.06), rect(-0.74, -11.03, 0.74, -10.42)):
        band(m, down, inset(o, -0.008), [(0, 0.0008), (0.009, 0.0008)], "sw_dark")
        leaf(m, down, rounded(o, 0.01, 2), 0.008, "cab_lining", 0.004)
    low = lambda x, y, d=0.0: down(x, y, d + 0.008)
    for x in (-0.47, 0.47):
        o = rect(x - 0.085, -11.56, x + 0.085, -11.12, 0.02, 3)
        band(m, low, o, [(0, 0), (0, 0.006), (0.004, 0.009), (0.014, 0.009), (0.017, 0.005)], "sw_silver")
        flat(m, low, inset(o, 0.016), 0.0055, "sw_white")
    o = rect(-0.16, -11.52, 0.16, -11.20, 0.01, 2)
    leaf(m, low, o, 0.006, "cab_holes", 0.003)
    for c in inset(o, 0.018)[::3]:
        screw(m, lambda a, b, d=0.0: low(a, b, d + 0.006), *c, 0.005)
    # A small dome beside the blind, which is the detector for smoke
    m.lathe([(0.045, 0), (0.045, 0.010), (0.036, 0.024), (0.020, 0.032), (0, 0.033)], "sw_white", down(0.0, -11.78), (0, 0, -1), 18, 40)
    m.lathe([(0.020, 0.0315), (0.016, 0.036), (0, 0.037)], "sw_soft", down(0.0, -11.78), (0, 0, -1), 12, 40)


# ---- Behind the driver

NICHE = -11.02, -10.52, 2.66, 3.01  # y and z of the recess with the fuses [a]


def cupboard(k):
    """At the right wall behind the window: a tall cupboard with the fuses. [a]"""
    m = k.base
    x, y0 = -1.060, -11.215
    at = lambda y, z, d=0.0: V(x + d, y, z)
    a, b, c, d = NICHE
    flat(m, at, rect(y0, FLOOR, BACK, CEIL), 0.0, "cab_grey", [rect(a, c, b, d)])
    edge = [(-float(inner(t, z)[0]), z) for z in np.linspace(CEIL, FLOOR, 9) for t in [near(y0, z)]]
    q = np.array([V(x, y0, FLOOR), V(x, y0, CEIL)] + [V(p[0] - 0.01, y0, p[1]) for p in edge])
    m.add(q if newell(q)[1] < 0 else q[::-1], "cab_grey")
    m.tube([at(y0, FLOOR), at(y0, CEIL)], 0.004, "cab_grey", 6, caps=False)
    # The recess, with a black edge and hinges
    deep = 0.055
    for p, q in zip(rect(a, c, b, d), rect(a, c, b, d)[1:] + rect(a, c, b, d)[:1]):
        r = np.array([at(*p), at(*q), at(*q, -deep), at(*p, -deep)])
        mid = at((a + b) / 2, (c + d) / 2, -deep / 2)
        m.add(r if newell(r) @ (mid - r.mean(0)) > 0 else r[::-1], "sw_soft")
    r = k.sheet.region(4, 1390, 0, 0, b - a, d - c)
    f = cab.Frame(at(a, c, -deep), (0, 1, 0), (0, 0, 1), r)
    r.box((b - a) / 2, (d - c) / 2, b - a, d - c, (0.30, 0.305, 0.31))
    k.plate(m, f, rect(0, 0, b - a, d - c), 0.0, layer=0)
    band(m, at, inset(rect(a, c, b, d), -0.014), [(0, 0), (0, 0.004), (0.014, 0.004)], "sw_soft")
    for z in (c + 0.03, c + 0.055, d - 0.055, d - 0.03):
        screw(m, lambda p, q, h=0.0: at(p, q, h + 0.004), a - 0.007, z, 0.006)
    fuses(k, f, r)
    # Two switches that cut out the safety systems. The labels are estimates.
    r = k.sheet.region(850, 1390, 0, 0, 0.300, 0.130)
    f = cab.Frame(at(-10.920, 3.130), (0, 1, 0), (0, 0, 1), r)
    k.slab(m, f, rounded(rect(0, 0, 0.300, 0.130), 0.006, 2), 0.0, 0.004, "black", layer=0)
    f = cab.Frame(f(0, 0, 0.004), f.right, f.up, r)
    for u, name, text in ((0.085, "switch_sifa", "Sifa"), (0.215, "switch_pzb", "PZB")):
        cab.rotary(k, f, u, 0.055, name, ((0.0, 0.0185, "1"), (0.0185, 0.0, "0")))
        r.text(text, u, 0.100, 0.0140)
    door_ = rect(y0 + 0.06, FLOOR + 0.12, BACK - 0.06, 2.52)
    band(m, at, inset(door_, -0.004), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
    leaf(m, at, rounded(door_, 0.008, 2), 0.008, "cab_grey", 0.004)
    for z in (FLOOR + 0.30, 2.34):
        cab.lock(m, lambda p, q, h=0.0: at(p, q, h + 0.008), y0 + 0.105, z)
    flat(m, at, rect(y0, FLOOR, BACK, FLOOR + 0.07), 0.004, "cab_kick")


def near(y, z):
    """The node where the lining is at y."""
    a, b = 3.0, 9.0
    for _ in range(40):
        c = (a + b) / 2
        a, b = (c, b) if inner(c, z)[1] < y else (a, c)
    return (a + b) / 2


FUSES = {1: "pzb", 2: "sifa", 4: "radio", 6: "wiper"}


def fuses(k, f, r):
    """One row: ten fuses, a cover, and two more. Below each there is a label. [a]"""
    m, v = k.base, 0.190
    x = 0.075
    for group, n in enumerate((8, 0, 2)):
        w = 0.0176
        if not n:
            cab.block(m, lambda a, b, h: f(x + a, v + b, h), (0.002, -0.036, 0), (0.128, 0.036, 0.030), "sw_white")
            x += 0.130
            continue
        cab.block(m, lambda a, b, h: f(x + a, v + b, h), (0, -0.030, 0), (w * n, 0.030, 0.014), "sw_white")
        cab.block(m, lambda a, b, h: f(x + a, v + b, h), (0, -0.016, 0.014), (w * n, 0.016, 0.030), "sw_white")
        flat(m, lambda a, b, h=0.0: f(x + a, v + b, h), rect(0, 0.0165, w * n, 0.0215), 0.0146, "sw_red")
        for i in range(n):
            s = x + w * (i + 0.5)
            if i:
                flat(m, lambda a, b, h=0.0: f(a, b, h), rect(x + w * i - 0.0004, v - 0.016, x + w * i + 0.0004, v + 0.016), 0.0304, "sw_grey")
            name = FUSES.get(i) if group == 0 else None
            p = k.part(f"breaker_{name}", f.stand(s, v, 0.024)) if name else m
            cab.block(p, lambda a, b, h: f(s + a, v + b, 0.030 + h), (-0.0055, -0.003, -0.003), (0.0055, 0.007, 0.012), "sw_black")
            # Labels below
            r.box(s, v - 0.085, w - 0.003, 0.070, (0.78, 0.78, 0.76))
            for line in range(5):
                if (i * 7 + line * 3 + group) % 4:
                    r.stroke([(s - 0.005, v - 0.060 - 0.011 * line), (s - 0.001 + 0.0012 * ((i * 5 + line) % 5), v - 0.060 - 0.011 * line)], 0.0020, INK)
        x += w * n
    for q in ((0.03, 0.04), (0.03, 0.31), (0.33, 0.31), (0.47, 0.04)):
        screw(m, lambda a, b, h=0.0: f(a, b, h), *q, 0.0070)


def rear(k):
    """An estimate: no photo shows this wall."""
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    edge = [(float(inner(last(z), z)[0]) + 0.01, float(z)) for z in np.linspace(FLOOR, CEIL, 9)]
    q = np.array([at(*p) for p in edge] + [at(-a, z) for a, z in edge[::-1]])
    m.add(q if newell(q)[1] < 0 else q[::-1], "cab_lining")
    leaf(m, at, rect(0.47, FLOOR, edge[0][0] - 0.01, FLOOR + 0.07), 0.008, "cab_kick", 0.003)
    door(k, at, -0.290, 0.400, 3.30)
    # A narrow cupboard, the fire extinguisher, hooks for coats, and a folding seat
    o = rounded(rect(0.500, FLOOR + 0.10, 0.690, 3.30), 0.008, 2)
    leaf(m, at, o, 0.012, "cab_cover", 0.004)
    for z in (FLOOR + 0.25, 3.15):
        cab.lock(m, lambda p, r, d=0.0: at(p, r, d + 0.012), 0.535, z)
    extinguisher(m, 0.595, BACK - 0.110)
    for x in (0.80, 1.05):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 3.05), (0, -1, 0), 10)
        m.tube([at(x, 3.05, 0.002), at(x, 3.045, 0.029), at(x, 3.050, 0.046), at(x, 3.075, 0.054)], [0.006, 0.006, 0.006, 0.007], "sw_steel", 6)
    folding_seat(m, at, 0.965)
    # At the right of the door, above the driver's bag: a box for the papers
    leaf(m, at, rounded(rect(-0.980, 2.35, -0.420, 2.75), 0.012, 3), 0.090, "cab_cover", 0.006)
    flat(m, lambda x, z, d=0.0: at(x, z, d + 0.0905), rect(-0.950, 2.690, -0.450, 2.705), 0.0, "sw_dark")


def door(k, at, x0, x1, top):
    """The door to the passengers, with a dark window. An estimate."""
    m = k.base
    low = lambda x, z, d=0.0: at(x, z, d + 0.004)
    o = rounded(rect(x0, FLOOR + 0.030, x1, top), 0.03, 4)
    flat(m, low, o, 0.0, "cab_cover")
    band(m, at, o, [(-0.008, 0.0), (-0.006, 0.006), (0.0, 0.008), (0.005, 0.006), (0.007, 0.004)], "sw_soft")
    i = rounded(rect(x0 + 0.120, 2.30, x1 - 0.120, top - 0.120), 0.03, 4)
    band(m, low, inset(i, -0.030), [(0, 0), (0, 0.006), (0.004, 0.009), (0.026, 0.009), (0.030, 0.004)], "sw_soft")
    flat(m, low, i, 0.0015, "sw_dark")
    handle(m, low, x0 + 0.050, 2.34)
    for z in (1.70, 2.40, 3.10):
        m.cyl(at(x1 + 0.010, z - 0.050, 0.014), at(x1 + 0.010, z + 0.050, 0.014), 0.011, "sw_silver", 10)


def folding_seat(m, at, x):
    """For a second person, folded up."""
    leaf(m, at, rounded(rect(x - 0.170, 1.84, x + 0.170, 2.20), 0.05, 4), 0.030, "sw_black", 0.008)
    pillow(m, lambda a, z, h: at(a, z, 0.030 + h), rounded(rect(x - 0.160, 1.85, x + 0.160, 2.19), 0.05, 4), soft(0.055))
    for s in (-1, 1):
        m.lathe([(0.022, 0), (0.022, 0.020), (0, 0.022)], "sw_steel", at(x + s * 0.176, 1.88, 0.012), (0, -1, 0), 12)
    pillow(m, at, rounded(rect(x - 0.160, 2.32, x + 0.160, 2.60), 0.05, 4), soft(0.050))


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
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build(k):
    lining(k)
    windows(k)
    shelf(k)
    line = [q for q in around(FLOOR, IN - 0.03) if q[1] > AHEAD - 0.15]
    pts, tris = triangulate(line)
    for t in tris:
        q = np.array([V(*pts[i], FLOOR) for i in t])
        k.base.add(q if newell(q)[2] > 0 else q[::-1], "cab_floor")
    ceiling(k)
    blind(k)
    cupboard(k)
    rear(k)
    seat(k.base, EYE[0], EYE[1] + 0.21)
