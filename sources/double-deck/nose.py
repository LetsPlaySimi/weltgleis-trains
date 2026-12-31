"""The front of the driving trailer: a hood of plastic with the windscreen, the lamps, and the windows beside the driver.

Its shape was measured in a photo whose camera was calculated from places that are known ([3] in measures.py): the front line in the middle
came out at y = -13.48 where the data sheet has -13.46. Good to about 5 cm.
"""
import math
import numpy as np
from measures import *
from shapes import *
from ends import FRONT
from shell import ALU, DARK, GREY, MID, U, offset, s_of, section, strip, wall

SEAM = -10.97  # the walls of steel begin here
CHIN = 1.265  # lower edge of the hood in the middle

# z, y at the middle of the front
_front = spline([(0.10, -13.40), (0.90, -13.45), (1.26, -13.46), (1.58, -13.445), (1.84, -13.385), (2.21, -13.29), (2.75, -13.12), (3.30, -12.90), (3.72, -12.68), (4.00, -12.46), (4.25, -12.16), (4.45, -11.77), (4.57, -11.38), (TOP, SEAM)])
_ft = np.linspace(0, 1, 500)
_fp = np.array([_front(t) for t in _ft])
_fl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_fp, axis=0), axis=1))])


def y_front(z):
    return float(np.interp(z, _fp[:, 0], _fp[:, 1]))


def up_front(z):
    """The way up along the front."""
    return float(np.interp(z, _fp[:, 0], _fl) - np.interp(CHIN, _fp[:, 0], _fl))


def y_corner(z):
    """Where the side begins to bend towards the front."""
    return float(np.interp(z, *zip((0.1, -12.34), (1.3, -12.38), (2.0, -12.32), (2.25, -12.27), (2.5, -12.17), (2.75, -12.04), (3.0, -11.85), (3.2, -11.67), (3.5, -11.42), (3.9, -11.14), (4.2, -11.0), (4.35, SEAM), (TOP, SEAM))))


# Half of the front seen from above, as shares of the width and of the depth: nearly flat behind the windscreen, then an edge, and a cheek
# that bends slowly into the side [3]. t goes along it from the middle (0) to the side (1).
_plan = spline([(0, 1), (0.20, 0.998), (0.40, 0.988), (0.54, 0.965), (0.63, 0.925), (0.695, 0.865), (0.75, 0.785), (0.82, 0.645), (0.89, 0.465), (0.95, 0.265), (0.985, 0.110), (1, 0)])
_q, _g = np.array([_plan(t) for t in np.linspace(0, 1, 1500)]).T
_arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_q) * SIDE, np.diff(_g) * 1.05))])
ARC = float(_arc[-1])  # metres from the middle to the side
_arc /= _arc[-1]
FLAT = 2.0  # metres of the flat side for each 1 of a


def hood(a, b):
    """a: -1 to 1 around the front, and beyond that along the sides. b: s of the wall."""
    w, z = section(b)
    t, yc = abs(a), y_corner(z)
    if t > 1:
        return V(math.copysign(w, a), yc + (t - 1) * FLAT, z)
    q, g = np.interp(t, _arc, _q), np.interp(t, _arc, _g)
    return V(math.copysign(w * q, a) if a else 0.0, yc + (y_front(z) - yc) * g, z)


def a_of(x, z):
    """The place on the front that is x from the middle."""
    w = section(s_of(z))[0]
    return math.copysign(float(np.interp(min(abs(x) / w, 1), _q, _arc)), x)


def a_side(y, z):
    return 1 + max(0.0, y - y_corner(z)) / FLAT


def on_front(points, z_to_s=True):
    return [(a_of(x, z), s_of(z)) for x, z in points]


# What is cut out, as x and z: [3]
def half(z):
    """Half the width of the dark field with the windscreen."""
    return float(np.interp(z, (1.84, 2.20, 3.30, 3.72), (0.735, 0.775, 0.900, 0.985)))


def field(z0, z1, d, r=0.03, n=8):
    """A piece of the dark field from z0 to z1, d inside its edge."""
    right = [(half(z) - d, z) for z in np.linspace(z0, z1, n)]
    line = right + [(-x, z) for x, z in right[::-1]]
    return on_front(rounded(line, [r if i in (0, n - 1, n, 2 * n - 1) else 0 for i in range(2 * n)], 3))


PANEL = field(1.845, 3.725, 0.0, 0.05, 12)
SCREEN = field(2.30, 3.235, 0.045, 0.04)
SIGN = field(3.325, 3.685, 0.045, 0.02, 4)
LAMP = [(-0.155, 4.045), (-0.115, 3.825), (0.115, 3.825), (0.155, 4.045)]
CUT = 0.56  # between the front and the cheeks in the texture

# The window beside the driver: y, z
_arch = spline([(-11.46, 3.055), (-11.66, 3.020), (-11.84, 2.900), (-11.98, 2.740), (-12.09, 2.550), (-12.19, 2.300), (-12.225, 2.195)])
SIDE_WINDOW = [(-11.02, 2.375), (-11.02, 3.055)] + [tuple(_arch(t)) for t in np.linspace(0, 1, 15)]
BAR = -11.60  # between its two panes


def on_side(points, step=0.08):
    """Places (y, z) on the flat side. Lines are divided, because a straight line there is none in a and b."""
    out = []
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        n = max(1, math.ceil(math.hypot(y1 - y0, z1 - z0) / step))
        out += [(a_side(y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * i / n), z0 + (z1 - z0) * i / n) for i in range(n)]
    return out


def smaller(d):
    """The window beside the driver, d inside its edge."""
    return on_side(rounded(inset(SIDE_WINDOW, d), [max(0.03 - d, 0.008)] * 2 + [0] * 14 + [0.02], 2))


def cheek_line(z0, z1, n=26):
    """From the cut to the seam, between two heights."""
    zs = np.linspace(z0, z1, n)
    return zs


def build(m):
    top = MID - 0.012
    low, chin = SOLE - 0.005, CHIN
    st = (0.085, 0.13)
    # The front in the middle
    line = [(-CUT, chin), (CUT, chin), (CUT, top), (-CUT, top)]
    m.surface(hood, line, "paint", holes=[PANEL, on_front(rounded(LAMP, 0.02, 2))], step=st, isl="front")
    # The cheeks, with the corner of the white strip below
    bs = list(np.linspace(low, 3.1, 14)) + list(np.linspace(3.2, top, 14))
    edge = [(a_side(SEAM, section(b)[1]), b) for b in bs]
    inner = a_of(0.66, 1.1)
    hole = smaller(0.0)
    for s in (-1, 1):
        # CUT is further out than the inner end of the strip, so the strip goes on in the island of the front.
        # Above EDGE it belongs to the roof, because the rows of the walls in the texture end there.
        split = (a_side(SEAM, section(EDGE)[1]), EDGE)
        line = [(s * CUT, low)] + [(s * a, b) for a, b in [q for q in edge if q[1] < EDGE - 0.01] + [split]] + [(s * CUT, EDGE)]
        h = [(s * a, b) for a, b in hole]
        m.surface(hood, line, "paint", holes=[h], step=st, isl="cheek")
        line = [(s * CUT, EDGE)] + [(s * a, b) for a, b in [split] + [q for q in edge if q[1] > EDGE + 0.01]] + [(s * CUT, top)]
        m.surface(hood, line, "paint", step=st, isl="roof")
        m.surface(hood, [(s * inner, low), (s * CUT, low), (s * CUT, chin), (s * inner, chin)], "paint", step=st, isl="front")
        side_window(m, s)
    m.rim(hood, [(-CUT, chin), (CUT, chin), (CUT, chin + 0.01), (-CUT, chin + 0.01)], "rubber", 0.05)
    screens(m)
    lamps(m)
    wiper(m)
    vents(m)
    apron(m)


def side_window(m, s):
    st = (0.085, 0.13)
    f = offset(hood, -0.004)
    h, inner, glass = ([(s * a, b) for a, b in smaller(d)] for d in (0.0, 0.040, 0.030))
    m.surface(f, h, "rubber", holes=[inner], step=st)
    m.rim(hood, h, "rubber", 0.012)
    m.surface(offset(hood, -0.012), glass, "glass", step=st)
    m.rim(offset(hood, -0.012), inner, "hood", 0.045)
    bar = []
    for z in np.linspace(2.29, 3.04, 5):
        bar.append((s * a_side(BAR - 0.022, z), z))
    for z in np.linspace(3.04, 2.31, 5):
        bar.append((s * a_side(BAR + 0.022, z), z))
    m.surface(offset(hood, -0.006), bar, "rubber", step=(9, 9))


def sign():
    """The lit part of the display above the windscreen, as a picture that can be read from outside. The game draws on it."""
    m = Mesh()
    w, z0, z1 = SIGN_FRONT
    f = offset(hood, -0.005)
    u, v = np.linspace(0, 1, 13), np.linspace(0, 1, 5)
    # Seen from in front, +X is on the right.
    m.grid(np.array([[f(a_of(w * (2 * a - 1), z), s_of(z)) for z in z0 + (z1 - z0) * v] for a in u]), "sign", uv=np.array([[(a, b) for b in v] for a in u]))
    return m


def screens(m):
    st = (0.085, 0.13)
    f = offset(hood, -0.003)
    lamps_ = [on_front([(x + 0.083 * math.cos(t), 2.02 + 0.083 * math.sin(t)) for t in np.arange(16) * math.pi / 8]) for x in LAMPS]
    m.surface(f, PANEL, "black", holes=[SCREEN, SIGN, *lamps_], step=st)
    m.rim(hood, PANEL, "rubber", 0.006)
    m.surface(offset(hood, -0.004), inset(SCREEN, -0.006), "glass", step=st)
    m.surface(offset(hood, -0.010), inset(SIGN, -0.006), "screen", step=st)
    # Joints of the lids of the lamps
    for x in (-0.265, 0.265):
        m.surface(offset(hood, -0.0022), on_front([(x - 0.003, 1.86), (x + 0.003, 1.86), (x + 0.003, 2.255), (x - 0.003, 2.255)]), "hole", step=(9, 0.13))
    m.surface(offset(hood, -0.0022), on_front([(-half(2.26) + 0.01, 2.256), (half(2.26) - 0.01, 2.256), (half(2.262) - 0.01, 2.263), (-half(2.262) + 0.01, 2.263)]), "hole", step=(0.05, 9))


LAMPS = (-0.60, -0.39, 0.39, 0.60)


def lamp(m, p, n, r):
    """A lamp in the hole of the panel: ring, mirror and bulb, with a lens in front."""
    m.lathe([(r * 1.08, 0.004), (r * 0.98, 0.004), (r * 0.94, -0.012), (r * 0.55, -0.055), (r * 0.16, -0.075), (r * 0.16, -0.045), (0, -0.040)], "light_head", p, n, 16, 40)
    m.lathe([(r * 1.08, 0.004), (r * 1.08, -0.02)][::-1], "rubber", p, n, 16)
    m.lathe([(r * 0.97, 0.002), (r * 0.7, 0.008), (0, 0.012)], "lamp_glass", p, n, 16, 60)


def lamps(m):
    out = unit(V(0, -1, 0.10))
    for x in LAMPS:
        p = offset(hood, -0.006)(a_of(x, 2.02), 2.02)
        lamp(m, p, out, 0.078)
    # The third one above the sign, in a niche
    line = on_front(rounded(LAMP, 0.02, 2))
    n = V(0, -1, 0)
    y = hood(0, s_of(3.825))[1]
    m.surface(offset(hood, -0.002), line, "black", holes=[on_front([(0.088 * math.cos(t), 3.925 + 0.088 * math.sin(t)) for t in np.arange(16) * math.pi / 8])], step=(0.2, 0.2))
    p = hood(0, s_of(3.925))
    slope = unit(hood(0, s_of(3.95)) - hood(0, s_of(3.90)))
    lamp(m, p, unit(V(0, slope[1] * 0 - slope[2], slope[1])), 0.080)


def wiper(m):
    f = lambda x, z, d: offset(hood, d)(a_of(x, z), s_of(z))
    a = f(0.0, 2.05, 0.0)
    n = unit(f(0.0, 2.05, 1.0) - a)
    m.lathe([(0.032, 0), (0.032, 0.03), (0.018, 0.045), (0, 0.045)], "rubber", a, n, 10)
    m.lathe([(0.022, 0), (0.022, 0.03), (0, 0.035)], "rubber", f(0.075, 2.03, 0.0), n, 8)
    b = f(0.44, 2.72, 0.045)
    m.cyl(a + n * 0.04, b, 0.011, "rubber", 6)
    m.cyl(f(0.075, 2.03, 0.035), f(0.475, 2.69, 0.045), 0.007, "rubber", 6)
    m.tube([f(0.42, 2.73, 0.045), f(0.50, 2.68, 0.040)], 0.012, "rubber", 6)
    m.tube([f(0.455 + 0.03 * (z - 2.7), z, 0.020) for z in (2.36, 2.55, 2.72, 2.90, 3.08)], [0.006, 0.010, 0.014, 0.010, 0.006], "rubber", 6)


VENT = -10.86, -10.37, 3.30, 4.02  # [3] y, z: the inlet high in the wall behind the driver
SLOTS = -10.86, -10.37, 2.93, 3.07


def vents(m):
    """Two inlets in the wall of steel behind the hood, on both sides."""
    a = Mesh()
    y0, y1, z0, z1 = VENT
    s0, s1 = s_of(z0), s_of(z1)
    f = offset(wall, 0.010)
    a.surface(f, rect(y0, s0, y1, s1), "paint", holes=[rect(y0 + 0.05, s0 + 0.05, y1 - 0.05, s1 - 0.05)], step=(9, 0.12), isl="wall")
    a.rim(f, rect(y0, s0, y1, s1), "paint", 0.012, isl="wall", inward=False)
    strip(a, y0 + 0.04, y1 - 0.04, s0 + 0.04, s1 - 0.04, "hole", None, 0.2, offset(wall, 0.002))
    n = 11
    for i in range(n):
        c, w = y0 + 0.05 + (y1 - y0 - 0.10) * (i + 0.5) / n, (y1 - y0 - 0.10) / n * 0.32
        strip(a, c - w, c + w, s0 + 0.05, s1 - 0.05, "paint", "wall", 0.12, offset(wall, 0.007))
    y0, y1, z0, z1 = SLOTS
    a.add([V(SIDE + 0.0015, y0, z0), V(SIDE + 0.0015, y1, z0), V(SIDE + 0.0015, y1, z1), V(SIDE + 0.0015, y0, z1)], "hole")
    for i in range(5):
        c = z0 + (z1 - z0) * i / 4
        a.box((SIDE - 0.001, y0, c - 0.009), (SIDE + 0.010, y1, c + 0.009), "paint", isl="wall", skip="-x")
    m.extend(a)
    m.extend(a, MIRROR_X)


# ---- Below the hood

def skirt(a, z, lean):
    """The surface of the hood going on downwards, and inwards by `lean` for each metre."""
    p = hood(a, SOLE)
    d = (SOLE - z) * lean
    q = V(p[0] * (1 - d / SIDE), p[1] + d, z)
    return q


def apron(m):
    """Dark cladding around the corners, and below it the plough that clears the rails. [3]"""
    inner = a_of(0.60, 1.0)
    f = lambda a, z: skirt(a, z, 0.16 if z > 0.50 else 0.16 + (0.50 - z) * 0.9)
    rear = lambda z: a_side(np.interp(z, (0.20, 0.48, SOLE), (-12.05, -11.95, -11.72)), 1.0)
    for s in (-1, 1):
        line = [(s * inner, 0.47), (s * rear(0.47), 0.47), (s * rear(0.72), 0.72), (s * rear(SOLE), SOLE - 0.008), (s * inner, SOLE - 0.008)]
        m.surface(f, line, U, step=(0.12, 0.3), tint=FRONT)
        m.rim(f, line, U, 0.02, tint=GREY, inward=False)
        # Step for the shunter, let into it
        y = -12.02
        p = lambda yy, z: f(s * a_side(yy, 1.0), z) + V(s * 0.004, 0, 0)
        q = [p(y - 0.10, 0.66), p(y + 0.10, 0.66), p(y + 0.10, 0.88), p(y - 0.10, 0.88)]
        m.add(q if s > 0 else q[::-1], "hole")
        m.box((s * 1.30, y - 0.10, 0.67), (s * 1.40, y + 0.10, 0.69), U, tint=ALU)
        # The end of the cladding towards the bogie
        e = [f(s * rear(z), z) for z in (0.20, 0.47, 0.72, SOLE - 0.008)]
        for u, v in zip(e, e[1:]):
            q = [u, V(s * 0.75, u[1], u[2]), V(s * 0.75, v[1], v[2]), v]
            m.add(q if s > 0 else q[::-1], U, tint=DARK)
    # The plough in three sheets
    k = a_of(0.52, 1.0)
    r = rear(0.2)
    for a, b in ((-r, -k - 0.003), (-k + 0.003, k - 0.003), (k + 0.003, r)):
        line = [(a, 0.185), (b, 0.185), (b, 0.462), (a, 0.462)]
        m.surface(f, line, U, step=(0.12, 0.12), tint=FRONT)
        back = [(a, 0.185), (b, 0.185), (b, 0.50), (a, 0.50)]
        for flip in (False, True):  # behind the joints too
            m.surface(offset(f, -0.012), back, U, step=(0.12, 0.3), tint=DARK, flip=flip)
        m.rim(f, line, U, 0.012, tint=GREY, inward=False)
