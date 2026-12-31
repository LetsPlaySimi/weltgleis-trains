"""The front of the driving trailer: a hood of plastic with the windscreen, the lamps, the opening for the coupling, and the windows beside
the driver.

Its shape was measured in two photos whose cameras were calculated from places that are known ([3] in measures.py), one from the side and
one from the front, and scaled to the length in the drawing [2]. Good to about 5 cm.
"""
import math
import numpy as np
from measures import *
from shapes import *
from ends import FRONT
from shell import ALU, DARK, GREY, MID, U, offset, s_of, section, strip, wall

SEAM = -11.17  # [2], [3] the walls of steel begin here
CHIN = 1.335  # [3] upper edge of the opening for the coupling
LOWEST = 0.52  # of what is painted; the plough is below it

# [2], enlarged, and checked in both photos: z, y at the middle of the front. Below, a lip around the opening; at the top a step up to
# the roof, which is higher than the hood.
_points = [(0.10, -12.85), (0.47, -13.01), (0.61, -13.23), (0.75, -13.42), (0.85, -13.51), (0.94, -13.545), (1.05, -13.560), (1.25, -13.560), (1.29, -13.535), (1.33, -13.50), (1.40, -13.440), (1.51, -13.440), (1.78, -13.432),
           (2.08, -13.395), (2.38, -13.32), (2.66, -13.21), (2.95, -13.045), (3.22, -12.875), (3.505, -12.710), (3.745, -12.545), (3.925, -12.385), (4.135, -12.17), (4.33, -11.91), (4.440, -11.72), (4.470, -11.64), (TOP - 0.01, -11.51), (TOP, -11.49)]
_zz = np.linspace(0.10, TOP, 1200)
_yy = np.interp(_zz, *zip(*_points))
_k = np.hanning(29)
_smooth = np.convolve(np.pad(_yy, 14, "edge"), _k / _k.sum(), "valid")
_yy = np.where(_zz > 4.44, _yy, _smooth)  # the step stays sharp


def _front(t):
    return np.array([np.interp(t, np.linspace(0, 1, 1200), _zz), np.interp(t, np.linspace(0, 1, 1200), _yy)])


_ft = np.linspace(0, 1, 1200)
_fp = np.array([_front(t) for t in _ft])
_fl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_fp, axis=0), axis=1))])


def y_front(z):
    return float(np.interp(z, _fp[:, 0], _fp[:, 1]))


def up_front(z):
    """The way up along the front."""
    return float(np.interp(z, _fp[:, 0], _fl) - np.interp(CHIN, _fp[:, 0], _fl))


def y_corner(z):
    """Where the side begins to bend towards the front."""
    return float(np.interp(z, *zip((0.1, -12.34), (1.3, -12.38), (2.0, -12.32), (2.25, -12.27), (2.5, -12.17), (2.75, -12.04), (3.0, -11.85), (3.2, -11.67), (3.5, -11.50), (3.9, -11.34), (4.2, -11.27), (4.35, -11.24), (4.44, -11.27), (4.48, -11.43), (4.60, -11.44), (TOP, -11.44))))


# Half of the front seen from above, as shares of the width and of the depth: nearly flat behind the windscreen, then an edge, and a cheek
# that bends slowly into the side [3]. t goes along it from the middle (0) to the side (1).
_plan = spline([(0, 1), (0.20, 0.998), (0.40, 0.992), (0.54, 0.978), (0.63, 0.952), (0.69, 0.910), (0.75, 0.838), (0.82, 0.708), (0.89, 0.515), (0.95, 0.295), (0.985, 0.125), (1, 0)])
_q, _g = np.array([_plan(t) for t in np.linspace(0, 1, 1500)]).T
_arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_q) * SIDE, np.diff(_g) * 1.05))])
ARC = float(_arc[-1])  # metres from the middle to the side
_arc /= _arc[-1]
FLAT = 2.0  # metres of the flat side for each 1 of a


def broad(z):
    """Half the width. Below the walls of the coach the hood bends inwards. [3]"""
    return float(np.interp(z, (0.16, 0.24, 0.40, 0.62, 0.81, SOLE), (0.95, 1.03, 1.23, 1.355, 1.386, SIDE)))


def hood(a, b):
    """a: -1 to 1 around the front, and beyond that along the sides. b: s of the wall."""
    w, z = section(b)
    if z < SOLE:
        w = broad(z)
    t, yc = abs(a), y_corner(z)
    if t > 1:
        return V(math.copysign(w, a), yc + (t - 1) * FLAT, z)
    q, g = np.interp(t, _arc, _q), np.interp(t, _arc, _g)
    return V(math.copysign(w * q, a) if a else 0.0, yc + (y_front(z) - yc) * g, z)


def a_of(x, z):
    """The place on the front that is x from the middle."""
    w = section(s_of(z))[0] if z >= SOLE else broad(z)
    return math.copysign(float(np.interp(min(abs(x) / w, 1), _q, _arc)), x)


def a_side(y, z):
    return 1 + max(0.0, y - y_corner(z)) / FLAT


def on_front(points, z_to_s=True):
    return [(a_of(x, z), s_of(z)) for x, z in points]


# What is cut out, as x and z: [3]

def both_sides(half):
    """A closed line from its right half, which goes from the bottom to the top."""
    return half + [(-x, z) for x, z in half[::-1] if x > 0]


def soft(points, sharp=(), closed=True):
    """Cuts the corners twice, so that a line of few points becomes a curve. `sharp`: the corners that stay."""
    keep = {tuple(points[i]) for i in sharp}
    for _ in range(2):
        n, out = len(points), []
        for i, p in enumerate(points):
            if tuple(p) in keep or not closed and i in (0, n - 1):
                out.append(p)
                continue
            a, b = points[i - 1], points[(i + 1) % n]
            out += [tuple(0.75 * u + 0.25 * v for u, v in zip(p, q)) for q in (a, b)]
        points = out
    return points


def dense(points, step=0.09):
    """Lines divided, because a straight one is none on the bent front."""
    out = []
    for (x0, z0), (x1, z1) in zip(points, points[1:] + points[:1]):
        n = max(1, math.ceil(math.hypot(x1 - x0, z1 - z0) / step))
        out += [(x0 + (x1 - x0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
    return out


_edge = [(0.0, 2.200), (0.505, 2.208), (0.560, 2.222), (0.598, 2.255), (0.620, 2.310), (0.655, 2.55), (0.700, 2.90), (0.745, 3.25), (0.778, 3.46), (0.785, 3.555),
         (0.770, 3.635), (0.728, 3.745), (0.672, 3.845), (0.605, 3.925), (0.515, 3.985), (0.400, 4.022), (0.200, 4.040), (0.0, 4.045)]
# Its lower corners are covered.
_glass = [(0.0, 2.262), (0.372, 2.262), (0.386, 2.358), (0.572, 2.362), (0.610, 2.62), (0.655, 2.95), (0.700, 3.250), (0.712, 3.365), (0.0, 3.372)]
_sign = [(0.0, 3.425), (0.722, 3.420), (0.735, 3.520), (0.728, 3.590), (0.690, 3.690), (0.0, 3.695)]
FIELD, SCREEN_, SIGN_ = (dense(both_sides(q)) for q in (_edge, _glass, _sign))
PANEL, SCREEN, SIGN = on_front(FIELD), on_front(SCREEN_), on_front(SIGN_)
LAMP = [(-0.150, 3.765), (0.150, 3.765), (0.092, 3.925), (0.055, 3.950), (-0.055, 3.950), (-0.092, 3.925)]
# The lamps in the corners: a dark cover, a round lamp and a field of diodes
UNIT = [(0.798, 2.140), (0.690, 2.132), (0.600, 2.105), (0.540, 2.055), (0.497, 1.975), (0.462, 1.860), (0.436, 1.715), (0.540, 1.718), (0.625, 1.738), (0.685, 1.785), (0.725, 1.870), (0.758, 1.985)]
ROUND_LAMP = 0.603, 1.976, 0.060
DIODES = [(0.507, 1.872), (0.668, 1.876), (0.700, 1.960), (0.735, 2.080), (0.712, 2.084), (0.672, 1.965), (0.640, 1.835), (0.590, 1.775), (0.492, 1.768)]
OPENING = 0.60, 0.50, 1.22  # half the width of the opening for the coupling, below and at the top, and the height where it gets narrower
CUT = 0.56  # between the front and the cheeks in the texture

# The dark field beside the driver with its two windows: y, z [3]
_arch = [(-11.50, 3.045), (-11.61, 3.015), (-11.72, 2.970), (-11.87, 2.885), (-11.965, 2.810), (-12.05, 2.720), (-12.12, 2.625), (-12.18, 2.515), (-12.245, 2.370), (-12.295, 2.215), (-12.345, 2.050), (-12.375, 1.900), (-12.400, 1.640)]
_low = [(-12.20, 1.728), (-11.97, 1.825), (-11.80, 1.900), (-11.63, 1.985), (-11.51, 2.060), (-11.42, 2.140), (-11.345, 2.225), (-11.295, 2.320), (-11.255, 2.450), (-11.222, 2.600), (-11.195, 2.800)]
SIDE_WINDOW = soft([(-11.180, 3.055)] + _arch + _low, (0, len(_arch)))
# The glass in it, in front of the bar and behind it: the lower part of the field is painted plastic.
BAR = -11.885
FRONT_GLASS = soft([(-11.925, 2.225), (-11.925, 2.790), (-12.00, 2.715), (-12.075, 2.625), (-12.135, 2.520), (-12.195, 2.385), (-12.245, 2.240)], (0, 1, 6))
REAR_GLASS = soft([(-11.855, 2.225), (-11.420, 2.225), (-11.360, 2.300), (-11.305, 2.430), (-11.272, 2.600), (-11.245, 2.800), (-11.235, 3.000), (-11.500, 2.992), (-11.610, 2.965), (-11.720, 2.918), (-11.800, 2.870), (-11.855, 2.832)], (0, 6, 11))


def on_side(points, step=0.08):
    """Places (y, z) on the flat side. Lines are divided, because a straight line there is none in a and b."""
    out = []
    for (y0, z0), (y1, z1) in zip(points, points[1:] + points[:1]):
        n = max(1, math.ceil(math.hypot(y1 - y0, z1 - z0) / step))
        out += [(a_side(y0 + (y1 - y0) * i / n, z0 + (z1 - z0) * i / n), z0 + (z1 - z0) * i / n) for i in range(n)]
    return out


def rear(z):
    """y of the rear edge of the hood below the wall. [3]"""
    return float(np.interp(z, (0.20, 0.36, 0.48, 0.84, SOLE), (-12.24, -12.18, -12.13, -11.97, -11.92)))


def mouth(z0):
    """The edge of the opening for the coupling, from the lower left over the top to the lower right, as x and z."""
    w, n, z1 = OPENING
    right = [(w, z0), (w, 0.80), (w, 1.05), (w - 0.004, z1)] + [(n + (w - 0.004 - n) * math.cos(t), z1 + (CHIN - z1) * math.sin(t)) for t in np.linspace(0.3, math.pi / 2, 6)]
    right += [(0.25, CHIN), (0.0, CHIN)]
    return [(-x, z) for x, z in right] + right[-2::-1]


def build(m):
    top = MID - 0.012
    low = SOLE - 0.005
    st = (0.085, 0.13)
    # The front in the middle, around the opening
    units = [on_front(dense([(s * x, z) for x, z in rounded(UNIT, [0.012, 0, 0.02, 0.02, 0, 0, 0.02, 0, 0.02, 0.02, 0, 0], 2)])) for s in (-1, 1)]
    lamp_line = on_front(rounded(LAMP, 0.012, 2))
    # The pieces meet at CUT in the same corners, so that no gaps open.
    low_, mid_, up_ = np.linspace(LOWEST, low, 5), np.linspace(low, EDGE, 55), np.linspace(EDGE, top, 7)
    all_ = [*low_, *mid_[1:], *up_[1:]]
    line = [(-CUT, LOWEST)] + on_front(mouth(LOWEST)) + [(CUT, b) for b in all_] + [(-CUT, b) for b in all_[:0:-1]]
    m.surface(hood, line, "paint", holes=[PANEL, *units, *grille_lines()], step=(st[0], st[1] / 2), isl="front")
    m.rim(hood, on_front(mouth(LOWEST)), "paint", 0.06, isl="front")
    # The cheeks
    bs = list(np.linspace(low, 3.1, 14)) + list(np.linspace(3.2, top, 14))
    edge = [(a_side(SEAM, section(b)[1]), b) for b in bs]
    hole = on_side(SIDE_WINDOW)
    for s in (-1, 1):
        # Above EDGE it belongs to the roof, because the rows of the walls in the texture end there.
        split = (a_side(SEAM, section(EDGE)[1]), EDGE)
        line = [(s * a, b) for a, b in [q for q in edge if q[1] < EDGE - 0.01] + [split]] + [(s * CUT, b) for b in mid_[::-1]]
        h = [(s * a, b) for a, b in hole]
        m.surface(hood, line, "paint", holes=[h], step=st, isl="cheek")
        line = [(s * a, b) for a, b in [split] + [q for q in edge if q[1] > EDGE + 0.01]] + [(s * CUT, b) for b in up_[::-1]]
        m.surface(hood, line, "paint", step=st, isl="roof")
        # Down to the plough
        back = [(s * a_side(rear(z), z), z) for z in np.linspace(LOWEST, low, 6)]
        m.surface(hood, [*back, *[(s * CUT, b) for b in low_[::-1]]], "paint", step=st, isl="cheek")
        side_window(m, s, h)
        # The openings below the buffers, where the sockets are
        m.surface(offset(hood, 0.016), ccw(on_front(dense(rounded([(s * 0.665, 0.635), (s * 1.065, 0.635), (s * 1.085, 0.700), (s * 1.085, 0.875), (s * 0.690, 0.875)], 0.03, 2)))), "hole", step=(0.03, 0.05))
    screens(m, units, lamp_line)
    wiper(m)
    vents(m)
    apron(m)


def side_window(m, s, line):
    st = (0.085, 0.13)
    glasses = [[(s * a, b) for a, b in on_side(g)] for g in (FRONT_GLASS, REAR_GLASS)]
    f = offset(hood, -0.003)
    m.surface(f, line, "plastic", holes=glasses, step=st)
    m.rim(hood, line, "rubber", 0.010)
    for i, g in enumerate(glasses):
        m.surface(offset(hood, -0.008), inset(g, -0.004), "glass", step=st)
        m.rim(offset(hood, -0.006), g, "hood", 0.045)
        if i:
            # The rear one can be opened: a frame of rubber around it
            m.surface(offset(hood, 0.004), inset(g, -0.040), "rubber", holes=[g], step=st)
            m.rim(offset(hood, 0.004), inset(g, -0.040), "rubber", 0.010, inward=False)
            m.surface(offset(hood, 0.006), inset(g, -0.012), "trim", holes=[inset(g, -0.007)], step=st)


def sign():
    """The lit part of the display above the windscreen, as a picture that can be read from outside. The game draws on it."""
    m = Mesh()
    w, z0, z1 = SIGN_FRONT
    f = offset(hood, -0.005)
    u, v = np.linspace(0, 1, 13), np.linspace(0, 1, 5)
    # Seen from in front, +X is on the right.
    m.grid(np.array([[f(a_of(w * (2 * a - 1), z), s_of(z)) for z in z0 + (z1 - z0) * v] for a in u]), "sign", uv=np.array([[(a, b) for b in v] for a in u]))
    return m


def screens(m, units, lamp_line):
    st = (0.085, 0.13)
    f = offset(hood, -0.003)
    m.surface(f, PANEL, "black", holes=[SCREEN, SIGN, lamp_line], step=st)
    m.rim(hood, PANEL, "rubber", 0.006)
    m.surface(offset(hood, -0.004), inset(SCREEN, -0.006), "glass", step=st)
    m.surface(offset(hood, -0.010), inset(SIGN, -0.006), "screen", step=st)
    # The upper lamp: a field of diodes
    m.surface(offset(hood, -0.010), lamp_line, "black", step=st)
    diodes(m, [(-0.142, 3.772), (-0.078, 3.772), (-0.058, 3.808), (0.058, 3.808), (0.078, 3.772), (0.142, 3.772), (0.088, 3.918), (0.052, 3.943), (-0.052, 3.943), (-0.088, 3.918)], -0.006)
    for s, line in zip((-1, 1), units):
        x, z, r = ROUND_LAMP
        ring = on_front([(s * (x + r * math.cos(t)), z + r * math.sin(t)) for t in np.arange(18) * math.pi / 9])
        m.surface(f, line, "black", holes=[ring], step=st)
        m.rim(hood, line, "rubber", 0.012)
        p = offset(hood, -0.006)(a_of(s * x, z), z)
        lamp(m, p, unit(V(s * 0.25, -1, 0.10)), r - 0.002)
        diodes(m, [(s * a, b) for a, b in DIODES], 0.001)
    # The lid in the middle: its joint, and three rows of slots
    for s in (-1, 1):
        way = [(0.0, 2.112), (0.39, 2.110), (0.435, 2.095), (0.460, 2.055), (0.373, CHIN + 0.004)]
        for (x0, z0), (x1, z1) in zip(way, way[1:]):
            n = max(1, round(math.hypot(x1 - x0, z1 - z0) / 0.09))
            for i in range(n):
                p, q = ((s * (x0 + (x1 - x0) * k / n), z0 + (z1 - z0) * k / n) for k in (i, i + 1))
                d = np.array([q[1] - p[1], p[0] - q[0]]) / math.dist(p, q) * 0.0035
                m.surface(offset(hood, 0.0030), ccw(on_front([(p[0] - d[0], p[1] - d[1]), (q[0] - d[0], q[1] - d[1]), (q[0] + d[0], q[1] + d[1]), (p[0] + d[0], p[1] + d[1])])), "hole", step=(9, 9))
    for g in grille_lines():
        m.surface(offset(hood, -0.018), inset(g, -0.004), "hole", step=(9, 9))
        m.rim(hood, g, "plastic", 0.018)
        a0, a1, b0, b1 = min(p[0] for p in g), max(p[0] for p in g), min(p[1] for p in g), max(p[1] for p in g)
        n = 12
        for i in range(n):
            c = a0 + (a1 - a0) * (i + 0.5) / n
            m.surface(offset(hood, -0.006), rect(c - (a1 - a0) / n * 0.22, b0, c + (a1 - a0) / n * 0.22, b1), "plastic", step=(9, 9))
    # Two slots for the hooks that hold the hood
    for s in (-1, 1):
        m.surface(offset(hood, 0.0015), ccw(on_front([(s * 0.84, 1.292), (s * 0.90, 1.292), (s * 0.90, 1.312), (s * 0.84, 1.312)])), "hole", step=(9, 9))


def grille_lines():
    """The slots of the inlet below the windscreen."""
    out = []
    for z, x0, x1 in ((2.048, 0.075, 0.300), (1.986, 0.018, 0.288), (1.928, 0.018, 0.262)):
        for s in (-1, 1):
            u, v = sorted((s * x0, s * x1))
            out.append(on_front(rounded([(u, z - 0.021), (v, z - 0.021), (v, z + 0.021), (u, z + 0.021)], 0.012, 2)))
    return out


def diodes(m, line, d):
    """Rows of small round lenses inside a line."""
    line = ccw(line)
    m.surface(offset(hood, d - 0.001), ccw(on_front(dense(line))), "lens", step=(0.085, 0.13))
    inner = inset(line, 0.0075)
    xs, zs = [p[0] for p in line], [p[1] for p in line]
    pitch = 0.0205
    for j, z in enumerate(np.arange(min(zs), max(zs), pitch * 0.87)):
        for x in np.arange(min(xs) + (j % 2) * pitch / 2, max(xs), pitch):
            if inside((x, z), inner):
                f = offset(hood, d)
                ring = [f(a_of(x + 0.0085 * math.cos(t), z), s_of(z + 0.0085 * math.sin(t))) for t in np.arange(6) * math.pi / 3]
                m.add(ring, "diode")


def lamp(m, p, n, r):
    """A lamp in the hole of the cover: ring, mirror and bulb, with a lens in front."""
    m.lathe([(r * 1.08, 0.004), (r * 0.98, 0.004), (r * 0.94, -0.012), (r * 0.55, -0.055), (r * 0.16, -0.075), (r * 0.16, -0.045), (0, -0.040)], "light_head", p, n, 16, 40)
    m.lathe([(r * 1.08, 0.004), (r * 1.08, -0.02)][::-1], "rubber", p, n, 16)
    m.lathe([(r * 0.97, 0.002), (r * 0.7, 0.008), (0, 0.012)], "lamp_glass", p, n, 16, 60)


def wiper(m):
    """Two arms that keep the blade upright. [3]"""
    f = lambda x, z, d: offset(hood, d)(a_of(x, z), s_of(z))
    a = f(-0.01, 2.065, 0.0)
    n = unit(f(0.0, 2.065, 1.0) - a)
    m.box(a + V(-0.055, -0.035, -0.035), a + V(0.075, 0.0, 0.045), "rubber", 0.01)
    m.lathe([(0.032, 0), (0.032, 0.05), (0.018, 0.065), (0, 0.065)], "rubber", a, n, 10)
    m.lathe([(0.022, 0), (0.022, 0.05), (0, 0.055)], "rubber", f(0.065, 2.085, 0.0), n, 8)
    m.tube([f(-0.01, 2.065, 0.055), f(0.20, 2.38, 0.075), f(0.485, 2.815, 0.055)], [0.020, 0.016, 0.010], "rubber", 6)
    m.tube([f(0.065, 2.085, 0.050), f(0.27, 2.38, 0.070), f(0.525, 2.775, 0.055)], 0.008, "rubber", 6)
    m.tube([f(0.470, 2.835, 0.050), f(0.545, 2.755, 0.045)], 0.013, "rubber", 6)
    m.tube([f(0.500, z, 0.022) for z in (2.38, 2.55, 2.70, 2.80, 2.90, 3.05, 3.23)], [0.006, 0.009, 0.012, 0.014, 0.012, 0.009, 0.006], "rubber", 6)


VENT = -10.96, -10.30, 3.32, 4.02  # [2], [3] y, z: the inlet high in the wall behind the driver
SLOTS = -11.09, -10.53, 2.84, 3.12
GRILLE = -11.07, -10.45, 1.55, 1.79  # [3] only on the left side


def slotted():
    """Where the slats of the inlets are: (y0, y1, z0, z1) for the left and for the right side. They are in the texture, see `textures.grilles`."""
    y0, y1, z0, z1 = VENT
    both = [(y0 + 0.05, y1 - 0.05, section(s_of(z0) + 0.05)[1], section(s_of(z1) - 0.05)[1]), inner(SLOTS)]
    return {"left": both + [inner(GRILLE)], "right": both}


def inner(place):
    """A small inlet without its frame."""
    y0, y1, z0, z1 = place
    return y0 + 0.06, y1 - 0.05, z0 + 0.05, z1 - 0.04


def slats(a, place):
    """A small inlet in a frame."""
    (y0, y1, z0, z1), (u0, u1, w0, w1) = place, inner(place)
    a.prism(rect(y0, z0, y1, z1, 0.01, 1), "paint", (SIDE - 0.002, 0, 0), (0, 1, 0), (0, 0, 1), 0.008, holes=[rect(u0, w0, u1, w1)], isl="wall", back=False)
    a.add([V(SIDE + 0.001, u0, w0), V(SIDE + 0.001, u1, w0), V(SIDE + 0.001, u1, w1), V(SIDE + 0.001, u0, w1)], "paint", isl="wall")


def vents(m):
    """Two inlets in the wall of steel behind the hood, on both sides, and a third one on the left."""
    a = Mesh()
    y0, y1, z0, z1 = VENT
    s0, s1 = s_of(z0), s_of(z1)
    f = offset(wall, 0.010)
    a.surface(f, rect(y0, s0, y1, s1), "paint", holes=[rect(y0 + 0.05, s0 + 0.05, y1 - 0.05, s1 - 0.05)], step=(9, 0.12), isl="wall")
    a.rim(f, rect(y0, s0, y1, s1), "paint", 0.012, isl="wall", inward=False)
    strip(a, y0 + 0.05, y1 - 0.05, s0 + 0.05, s1 - 0.05, "paint", "wall", 0.12, offset(wall, 0.004))
    slats(a, SLOTS)
    m.extend(a)
    m.extend(a, MIRROR_X)
    slats(m, GRILLE)


# ---- Below the hood

def apron(m):
    """The plough that clears the rails, below the painted hood. [3]"""
    def f(a, z):
        # From the lower edge of the hood down, and forwards again to its own edge
        p = hood(a, LOWEST)
        k = min(max((LOWEST - z) / (LOWEST - 0.17), 0), 1)
        # [2] back below the hood, and forwards again to its edge
        w, push = 1 - 0.20 * k**1.3, float(np.interp(k, (0, 0.14, 0.40, 1), (0, -0.13, -0.10, -0.03)))
        front = np.clip((-12.45 - p[1]) / 0.5, 0, 1)
        return V(p[0] * w, p[1] - push * front, z)

    r = a_side(rear(LOWEST), LOWEST)
    line = dense([(-r, LOWEST), (-r * 0.985, 0.40), (-r * 0.93, 0.26), (-r * 0.86, 0.175), (r * 0.86, 0.175), (r * 0.93, 0.26), (r * 0.985, 0.40), (r, LOWEST)][::-1], 0.10)
    line = ccw(line)
    m.surface(f, line, U, step=(0.10, 0.07), tint=FRONT)
    m.surface(offset(f, -0.014), line, U, step=(0.12, 0.10), tint=DARK, flip=True)
    m.rim(f, line, U, 0.014, tint=GREY, inward=False)
    # The dark inside of the hood towards the bogie, and the box behind the opening
    for s in (-1, 1):
        zs = np.linspace(0.40, SOLE - 0.01, 6)
        e = [hood(s * a_side(rear(z), z), z) for z in zs]
        for u, v in zip(e, e[1:]):
            q = [u, V(s * 0.70, u[1], u[2]), V(s * 0.70, v[1], v[2]), v]
            m.add(q if s > 0 else q[::-1], U, tint=DARK)
            m.add(q[::-1] if s > 0 else q, U, tint=DARK)
