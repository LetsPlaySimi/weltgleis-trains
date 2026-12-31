"""The body: front, cheeks, sides, doors, windows, lamps and the roof of the cabs.

The front is one bent sheet, flat from side to side. A slanted cheek joins it to the side, and goes on as the slope of the roof. The lines
between them are not sharp: they have a radius of a few centimetres.
"""
import math
import numpy as np
from measures import *
from shapes import *

GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
SILVER, ALU = (0.42, 0.43, 0.45), (0.40, 0.40, 0.39, 0.6)
U = "underframe"


def _line(points, n=400):
    s = spline(points)
    p = np.array([s(t) for t in np.linspace(0, 1, n)])
    return p, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])


_fp, _fl = _line(FRONT)
_ep, _el = _line(EDGE)
S_END = _fl[-1]  # length of the front from the joint to the roof
CROWN = 0.02  # how far the front is bent from side to side
SPLIT = 3.60  # above it the front bends into the roof


def side_x(y):
    """Half the width: the cabs get a little narrower towards the front, [3]."""
    return SIDE - 0.075 * max(0.0, (abs(y) + CAB_END) / 2.55)


def side(y, z):
    return V(side_x(y), y, z)


def front_y(z):
    return float(np.interp(z, _fp[:, 1], _fp[:, 0]))


def front(x, z):
    return V(x, front_y(z) + CROWN * (x / FACET) ** 2, z)


def s_of(z):
    """How far up the bent sheet a height is."""
    return float(np.interp(z, _fp[:, 1], _fl))


def offset(f, d):
    """The same surface, d further out."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def both(m, build):
    """What `build` makes for the side x > 0, and the same mirrored."""
    a = Mesh()
    build(a)
    m.extend(a)
    m.extend(a, MIRROR_X)


# ---- The two edges of the cheek, station by station from the joint above the apron over the roof to the machine room

RA, RB = 0.070, 0.05  # radius of the front and of the rear edge


def half_top(y, z):
    """Half the width of the front and of the roof of the cab."""
    return FACET - max(0.0, z - FRONT[-1][1]) * 0.66


def stations():
    out = []
    za = [z for z in np.linspace(NOSE_BOTTOM, SPLIT, 15)]
    sa = [s_of(z) for z in za] + list(np.linspace(s_of(SPLIT), S_END, 9)[1:])
    knee, corner = s_of(3.74), _el[-1]
    for s in sa:
        a = V(0, np.interp(s, _fl, _fp[:, 0]), np.interp(s, _fl, _fp[:, 1]))
        if s <= knee:
            e = corner * s / knee
            b = (np.interp(e, _el, _ep[:, 0]), np.interp(e, _el, _ep[:, 1]))
        else:
            b = (-7.42 + (s - knee) / (S_END - knee) * 0.17, WALL_TOP)
        out.append((V(FACET, a[1] + CROWN, a[2]), side(*b)))
    for t in (0.33, 0.66, 1.0):
        y = -7.35 + (CAB_END + 7.35) * t
        z = FRONT[-1][1] + (HUMP - FRONT[-1][1]) * t
        out.append((V(half_top(y, z), y + CROWN * (1 - t), z), side(-7.25 + (CAB_END + 7.25) * t, WALL_TOP)))
    return out


def strip(line, ra, rb, level=()):
    """The net of a cheek between two lines of points: rounded edge, flat part, rounded edge. Gives the net [station][across].

    `level`: stations that end at a joint, so all of their points are at the same height.
    """
    net = []
    B = np.array([b for _, b in line])
    for i, (a, b) in enumerate(line):
        c = unit(b - a)
        t = unit(B[min(i + 1, len(B) - 1)] - B[max(i - 1, 0)])
        down = unit(np.cross(t, V(1, 0, 0)))  # in the side, away from the cheek
        if down @ c < 0:
            down = -down
        inwards = V(-1, 0, 0)
        row = [(1 - k) ** 2 * (a + inwards * ra) + 2 * k * (1 - k) * a + k * k * (a + c * ra) for k in np.linspace(0, 1, 6)]
        row += [a + c * ra + (b - a - c * (ra + rb)) * k for k in (0.5,)]
        row += [(1 - k) ** 2 * (b - c * rb) + 2 * k * (1 - k) * b + k * k * (b + down * rb) for k in np.linspace(0, 1, 6)]
        # The last points have to lie in the side.
        row[-1][0] = side_x(row[-1][1])
        if i in level:
            for p in row:
                p[2] = a[2]
        net.append(row)
    return np.array(net)


NET = strip(stations(), RA, RB, (0,))
# The first points of each row have to lie in the bent front, or there are hairlines.
for _i, _row in enumerate(NET):
    _row[0][1] -= CROWN * (1 - ((FACET - RA) / FACET) ** 2) * min(1.0, (len(NET) - 1 - _i) / 3)
SECTION = NET[-1]  # the slope of the roof, from above to the side


def cheeks(m):
    """x > 0"""
    m.grid(NET, "paint", isl="side", flip=True)
    # The apron, a little lower, behind a joint
    line = []
    for f in np.linspace(0, 1, 9):
        fp, fl = _line(APRON_FRONT, 200)
        ep, el = _line(APRON_EDGE, 200)
        a = [np.interp(f * fl[-1], fl, fp[:, k]) for k in (0, 1)]
        b = [np.interp(f * el[-1], el, ep[:, k]) for k in (0, 1)]
        line.append((V(FACET, a[0] + CROWN, a[1]), side(*b)))
    line[0] = tuple(p - V(0, 0, 0.008) for p in line[0])
    net = strip(line, 0.03, RB, (0, len(line) - 1))
    # The flat part has a hole with a step in it, so it is a surface of its own.
    m.grid(net[:, :6], "paint", isl="side")
    m.grid(net[:, 7:], "paint", isl="side")
    P, Q = net[:, 5], net[:, 7]
    k = np.linspace(0, 1, len(P))

    def flat(u, v):
        p, q = [V(*[np.interp(v, k, L[:, i]) for i in range(3)]) for L in (P, Q)]
        return p + (q - p) * u

    hole = rounded([(0.17, 0.40), (0.86, 0.40), (0.86, 0.68), (0.17, 0.68)], 0.10, 4)
    m.surface(flat, [(0, 0), (1, 0), (1, 1), (0, 1)], "paint", holes=[hole], step=(0.4, 0.125), isl="side", flip=True)
    m.rim(flat, hole, U, 0.10, tint=BLACK, flip=True)
    n = offset(flat, 0.10)
    m.surface(n, hole, U, step=(1, 1), tint=BLACK, flip=True)
    a, b = flat(0.20, 0.655), flat(0.83, 0.655)
    tread(m, a, b, unit(np.cross(b - a, V(0, 0, 1))) * -1, 0.075)
    # The inner side of the sheet, seen from the front below it
    edge = [p for p in net[:, 0]]
    for p, q in zip(edge, edge[1:]):
        w = V(-0.01, 0.0, 0)
        m.add([p, q, q + V(-0.004, 0.5, 0), p + V(-0.004, 0.5, 0)], U, tint=BLACK)
        m.add([p, q, q + V(-0.004, 0.5, 0), p + V(-0.004, 0.5, 0)][::-1], U, tint=BLACK)
    # The lower edge
    low = [p for p in net[-1]]
    for p, q in zip(low, low[1:]):
        m.add([p, p + V(-0.05, 0.05, 0), q + V(-0.05, 0.05, 0), q], U, tint=DARK)
    # Behind the joint
    top = [p - V(0.008, 0, 0) + V(0, 0.008, 0) for p in NET[0]]
    for p, q in zip(top, top[1:]):
        m.add([p + V(0, 0, 0.01), q + V(0, 0, 0.01), q - V(0, 0, 0.03), p - V(0, 0, 0.03)][::-1], "rubber")
    return net


def tread(m, a, b, out, wide):
    """A step of metal from a to b that looks out by a finger's breadth. `out` points out of the vehicle."""
    a, b, out = V(*a), V(*b), unit(V(*out) * V(1, 1, 0))
    e, up = unit(b - a), V(0, 0, 1)
    p0, p1 = a + out * 0.018, b + out * 0.018
    q0, q1 = p0 - out * wide, p1 - out * wide
    m.add([p0, p1, q1, q0] if np.cross(p1 - p0, q1 - p1)[2] > 0 else [q0, q1, p1, p0], "tread")
    r = 0.012
    m.tube([p0 - up * r, p1 - up * r], r, "metal", 8)
    n = max(2, round(np.linalg.norm(b - a) / 0.022))
    for i in range(n):
        for w in (0.25, 0.5, 0.75):
            c = p0 + (p1 - p0) * (i + 0.5) / n - out * wide * w
            s = 0.0055
            for d0, d1 in (((s, 0), (0, s)), ((0, s), (-s, 0)), ((-s, 0), (0, -s)), ((0, -s), (s, 0))):
                f = [c + e * d0[0] + out * d0[1], c + e * d1[0] + out * d1[1], c + up * 0.005]
                m.add(f if newell(np.array(f))[2] > 0 else f[::-1], "tread")


# ---- The front

WINDOW = (1.03, 2.565, 1.00, 3.475)  # [3], [4] half the width and height of the lower and the upper edge
POST = 0.030
TOP_LAMP = (0.150, 2.325, 2.520)  # [4]
LAMP = (0.555, 1.515, 1.045, 1.755)  # [4]
FLAP = (0.590, 2.335, 0.960, 2.520)  # [4]


def panes():
    w, z0, w1, z1 = WINDOW
    e = 0.044
    r = [(POST, z0 + e), (w - e, z0 + e), (w1 - e, z1 - e), (POST, z1 - e)]
    return [rounded(r, 0.018, 3), rounded([(-x, z) for x, z in r[::-1]], 0.018, 3)]


def face(m):
    """The flat front with its windscreens and lamps."""
    x = FACET - RA
    w, z0, w1, z1 = WINDOW
    frame = rounded([(-w, z0), (w, z0), (w1, z1), (-w1, z1)], 0.02, 3)
    lamps = [rounded(rect(*LAMP), 0.012, 2), rounded(rect(-LAMP[2], LAMP[1], -LAMP[0], LAMP[3]), 0.012, 2)]
    a, t0, t1 = TOP_LAMP
    top = rounded(rect(-a, t0, a, t1), 0.012, 2)
    zs = [z for z in np.linspace(NOSE_BOTTOM, SPLIT, 15)]
    line = [(-x, z) for z in zs] + [(x, z) for z in zs[::-1]]
    m.surface(front, line, "paint", holes=[frame, top, *lamps], step=(0.35, 0.12), isl="front")
    # Over the bend into the roof
    s = np.linspace(s_of(SPLIT), S_END, 9)
    xs = np.linspace(-x, x, 7)
    P = [[V(q, np.interp(k, _fl, _fp[:, 0]) + CROWN * (q / FACET) ** 2, np.interp(k, _fl, _fp[:, 1])) for q in xs] for k in s]
    m.grid(P, "paint", isl="front", flip=True)
    # The windscreens stand a little back in a black frame
    p = panes()
    m.surface(front, frame, "rubber", holes=p, step=(0.35, 0.12))
    rail = offset(front, 0.007)
    ring = inset(frame, 0.016)
    m.surface(rail, frame, "rubber", holes=[ring], step=(0.35, 0.12))
    m.rim(rail, frame, "rubber", 0.007, inward=False)
    m.rim(rail, ring, "rubber", 0.007)
    for q in p:
        # A light strip lies in the seal around each pane [4].
        o, i = inset(q, -0.019), inset(q, -0.008)
        m.surface(offset(front, 0.0045), o, "metal", holes=[i], step=(0.5, 0.2))
        m.rim(offset(front, 0.0045), o, "metal", 0.0045, inward=False)
        m.surface(offset(front, -0.006), q, "glass", step=(0.35, 0.14))
        m.rim(front, q, "rubber", 0.05)
    lamp(m, top, [(0.0, 0.072, "fresnel")])
    for g, hole in zip((1, -1), lamps):
        c = (LAMP[1] + LAMP[3]) / 2
        lamp(m, hole, [(g * 0.925, 0.082, "fresnel"), (g * 0.690, 0.082, "spokes")], c)
    # Lower edge
    e = [front(q, NOSE_BOTTOM) for q in np.linspace(-FACET, FACET, 9)]
    for p, q in zip(e, e[1:]):
        m.add([p + V(0, 0.55, -0.005), q + V(0, 0.55, -0.005), q, p][::-1], U, tint=BLACK)


def lamp(m, hole, lights, height=None):
    """A box behind a pane in a frame with screws. Its rear is a plate in the colour of the front, with round lenses."""
    glass = inset(hole, 0.014)
    h = 0.010
    # Frame
    f = offset(front, h)
    m.surface(f, hole, "paint", holes=[glass], step=(9, 9), isl="front")
    m.rim(f, hole, "paint", h, inward=False, isl="front_edge")
    m.rim(f, glass, "rubber", 0.022)
    m.surface(offset(front, 0.004), glass, "lamp_glass", step=(9, 9))
    ps = np.array(hole)
    lo, hi = ps.min(0), ps.max(0)
    z = (lo[1] + hi[1]) / 2 if height is None else height
    # The rear is upright, because the lenses look ahead.
    back = front_y(lo[1]) + 0.125
    e = 0.012
    q = [V(lo[0] + e, 0, lo[1] + e), V(hi[0] - e, 0, lo[1] + e), V(hi[0] - e, 0, hi[1] - e), V(lo[0] + e, 0, hi[1] - e)]
    near = [front(p[0], p[2]) + V(0, 0.004, 0) for p in q]
    far = [V(p[0], back, p[2]) for p in q]
    for i in range(4):
        j = (i + 1) % 4
        m.add([near[i], near[j], far[j], far[i]], "interior")
        m.add([near[i], near[j], far[j], far[i]][::-1], U, tint=(0.05, 0.05, 0.05))
    m.add(far[::-1], "interior")
    plate = rect(q[0][0], q[0][2], q[2][0], q[2][2])
    holes = [circle(x, z, r, 28) for x, r, _ in lights]
    g = lambda a, b: V(a, back - 0.02, b)
    m.surface(g, plate, "paint", holes=holes, step=(9, 9), isl="front")
    for x, r, kind in lights:
        c = V(x, back - 0.02, z)
        lens(m, c, r, kind)
        for a in (0.25, 0.75, 1.25, 1.75):
            d = V(math.cos(a * math.pi), 0, math.sin(a * math.pi)) * (r + 0.009)
            if abs(d[2]) + 0.006 < hi[1] - z:
                m.lathe([(0.005, 0), (0.005, 0.004), (0, 0.004)], "metal", c + d, (0, -1, 0), 6)


def lens(m, c, r, kind):
    """A round lens. "fresnel": in fine rings, for the white light; "spokes": the lens of the red tail light and the full beam, with ribs."""
    ax = V(0, -1, 0)
    m.lathe([(r, -0.004), (r, 0.004), (r - 0.005, 0.005), (r - 0.006, 0.0)], "metal", c, ax, 28, 30)
    n = 6
    if kind == "fresnel":
        prof = []
        for i in range(n):
            a, b = (r - 0.006) * (1 - i / n), (r - 0.006) * (1 - (i + 1) / n)
            prof += [(a, 0.0), (b + (a - b) * 0.15, 0.0035 * (1 - i / n))]
        m.lathe(prof + [(0, 0.001)], "light_head", c, ax, 28, 12)
        return
    m.lathe([(r - 0.006, 0.0), (r * 0.5, 0.006), (0, 0.009)], "light_full", c, ax, 28, 60)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        d, t = V(math.cos(a), 0, math.sin(a)), V(-math.sin(a), 0, math.cos(a))
        p, q = c + d * 0.012 + ax * 0.0095, c + d * (r - 0.01) + ax * 0.003
        for s in (-1, 1):
            f = [p, q, q + t * s * 0.004 - ax * 0.002, p + t * s * 0.004 - ax * 0.002]
            m.add(f if newell(np.array(f))[1] < 0 else f[::-1], "light_full")


# ---- The sides

def side_line():
    """The outline of the side towards the cheek, from below."""
    return [(p[1], p[2]) for p in NET[:, -1]]


STEP = [(-6.935, 1.175, -6.425, 1.375), (-6.935, 0.815, -6.425, 0.990)]  # [5] the steps in the frame and in the skirt
WINDOW_SIDE = [(-7.900, 2.665), (-7.120, 2.665), (-7.120, 3.270), (-7.470, 3.270)]  # [5] both panes together


def wall(m):
    """A quarter of the sides: x > 0, y < 0, from the cheek to the middle of the vehicle."""
    top = WALL_TOP - RB
    win = rounded(WINDOW_SIDE, [0.02, 0.06, 0.08, 0.10], 4)
    door = rect(*DOOR, 0.075, 5)
    step = rect(*STEP[0], 0.055, 4)
    line = side_line()
    # The frame reaches to the apron, whose joint is below the end of the front.
    e = line[0]
    line = [(0, SKIRT_TOP + 0.006), (0, top)] + [p for p in line[::-1]]
    line = [(0, top), (CAB_END, top)] + [p for p in side_line()[::-1] if p[0] < CAB_END - 0.01]
    line += [(APRON_END, NOSE_BOTTOM), (APRON_END, SKIRT_TOP + 0.006), (0, SKIRT_TOP + 0.006)]
    m.surface(side, line, "paint", holes=[win, door, step], step=(1.3, 9), isl="side", extra=[(CAB_END, 2.4), (CAB_END, 1.5)])
    m.rim(side, step, U, 0.13, tint=DARK)
    m.surface(offset(side, -0.13), step, U, step=(9, 9), tint=BLACK)
    a, b = side(STEP[0][0] + 0.03, 1.215), side(STEP[0][2] - 0.03, 1.215)
    tread(m, a, b, (1, 0, 0), 0.11)
    # The fold above the frame, [4]
    fold = [side(y, z) + V(h, 0, 0) for y in (APRON_END, CAB_END, 0) for z, h in ((SOLE - 0.012, 0.0), (SOLE - 0.012, 0.007), (SOLE - 0.004, 0.007), (SOLE, 0.0))]
    fold = np.array(fold).reshape(3, 4, 3)
    for k in range(3):
        m.grid(fold[:, k:k + 2], "paint", isl="side")
    # The rest of the apron at the side
    ep, el = _line(APRON_EDGE, 200)
    # Joint below the sheet of the side
    # in short pieces, for the side bends inwards towards the front
    ys = [*np.linspace(APRON_END, CAB_END, 13), -3.0, 0]
    m.grid([[side(y, SKIRT_TOP + z) - V(0.024, 0, 0) for z in (-0.03, 0.03)] for y in ys], "rubber")
    window(m, win)
    leaf(m, door)


def apron_side(m, net):
    """Between the rounded edge of the apron and the joint to the frame."""
    line = [(p[1], p[2]) for p in net[:, -1]]
    out = [(APRON_END - 0.006, line[0][1])] + line + [(APRON_END - 0.006, line[-1][1])]
    m.surface(side, out, "paint", step=(9, 9), isl="side")
    m.add([side(APRON_END + d, z) - V(0.008, 0, 0) for d, z in ((-0.03, APRON), (0.03, APRON), (0.03, 1.34), (-0.03, 1.34))][::-1], "rubber")
    for z in (0.70, 1.02, 1.28):
        for y in (APRON_END - 0.035,):
            p = side(y, z)
            m.lathe([(0.010, 0), (0.008, 0.004), (0, 0.005)], "metal", p, (1, 0, 0), 8, 50)


def window(m, win):
    """The sliding window and the fixed triangular pane in front of it, in one black frame, [4]."""
    f = rounded(inset(WINDOW_SIDE, 0.030), [0.008, 0.035, 0.050, 0.070], 4)
    m.surface(side, win, "rubber", holes=[f], step=(9, 9))
    r = offset(side, 0.006)
    m.surface(r, win, "rubber", holes=[inset(win, 0.012)], step=(9, 9))
    m.rim(r, win, "rubber", 0.006, inward=False)
    m.rim(r, inset(win, 0.012), "rubber", 0.006)
    m.rim(side, f, "rubber", 0.03)
    bar = -7.690  # [5]
    lo = [p for p in f]
    cut = lambda keep: _clip(f, bar, keep)
    behind = offset(side, -0.008)
    m.surface(behind, cut(-1), "glass", step=(9, 9))
    m.surface(behind, _clip(f, bar + 0.035, 1), "glass", step=(9, 9))
    a, b = [np.interp(bar, *zip(*sorted(l))) for l in ([WINDOW_SIDE[0], WINDOW_SIDE[3]], [(-9, 2.695), (-6, 2.695)])]
    p = side(bar + 0.017, 0)
    m.box((p[0] - 0.05, bar, b), (p[0] + 0.003, bar + 0.035, a - 0.02), "rubber", 0.004)


def _clip(poly, y, keep):
    """The part of a shape on one side of an upright line."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]
        ip, iq = keep * (p[0] - y) >= 0, keep * (q[0] - y) >= 0
        if ip != iq:
            t = (y - p[0]) / (q[0] - p[0])
            out.append((y, p[1] + t * (q[1] - p[1])))
        if iq:
            out.append(q)
    return out


def leaf(m, door):
    """The door has no window. It closes flush with the side, [4]."""
    y, z, y2, z2 = DOOR
    m.rim(side, door, "rubber", 0.03)
    deep = offset(side, -0.012)
    m.surface(deep, door, "rubber", step=(9, 9))
    inner = inset(door, 0.010)
    d = offset(side, -0.003)
    m.surface(d, inner, "paint", step=(9, 9), isl="side")
    m.rim(d, inner, "rubber", 0.01, inward=False)
    # Handle in a plate, lock, and the handrails that end at the step
    h = y + 0.075
    x = side_x(h)
    m.box((x - 0.01, h - 0.022, 2.30), (x + 0.005, h + 0.022, 2.56), "metal", 0.0)
    m.cyl((x + 0.004, h, 2.50), (x + 0.045, h, 2.50), 0.011, "metal", 10)
    m.tube([(x + 0.042, h, 2.512), (x + 0.046, h, 2.47), (x + 0.050, h, 2.36), (x + 0.044, h, 2.33)], 0.0095, "metal", 8)
    m.lathe([(0.016, 0), (0.016, 0.006), (0.006, 0.006), (0.006, 0.002), (0, 0.002)], "metal", (x + 0.003, h, 2.335), (1, 0, 0), 12)
    # The lock below it [5]
    m.box((x - 0.01, h - 0.017, 1.76), (x + 0.005, h + 0.017, 1.89), "metal", 0.0)
    m.cyl((x + 0.004, h, 1.83), (x + 0.030, h, 1.83), 0.010, "metal", 10)
    m.box((x + 0.022, h - 0.010, 1.818), (x + 0.036, h + 0.085, 1.842), "metal", 0.0)
    for r in RAILS:
        x = side_x(r)
        path = [(x - 0.005, r, 2.835), (x + 0.045, r, 2.835), (x + 0.062, r, 2.815), (x + 0.062, r, 1.215), (x + 0.045, r, 1.195), (x - 0.005, r, 1.195)]
        m.tube(path, 0.0135, "metal", 10, caps=False)
        for zz in (2.835, 1.195):
            m.lathe([(0.030, 0), (0.030, 0.008), (0.014, 0.012)], "metal", (x, r, zz), (1, 0, 0), 14, 40)
        for zz in (2.02,):
            m.cyl((x, r, zz), (x + 0.055, r, zz), 0.009, "metal", 8)
            m.lathe([(0.024, 0), (0.024, 0.006), (0.009, 0.008)], "metal", (x, r, zz), (1, 0, 0), 12, 40)


# ---- The skirt below the frame, with the places where a crane or a jack holds the vehicle

JACKS = (-8.040, -2.860)  # [5]
JACK, JACK_BOTTOM = 0.222, 0.635  # [5] half its width, its lower edge
JOINTS = (-5.725, -1.330)  # [5] between two sheets of the skirt


def skirt(m):
    """x > 0, y < 0"""
    d = 0.010
    f = lambda y, z: side(y, z) - V(d, 0, 0)
    lift = [(c - JACK, c + JACK) for c in JACKS]
    pieces = [(lift[0][1] + 0.004, JOINTS[0] - 0.003), (JOINTS[0] + 0.003, lift[1][0] - 0.004), (lift[1][1] + 0.004, JOINTS[1] - 0.003), (JOINTS[1] + 0.003, 0)]
    for a, b in pieces:
        step = [rect(*STEP[1], 0.055, 4)] if a < STEP[1][0] and b > STEP[1][2] else []
        m.surface(f, [(a, SKIRT), (b, SKIRT), (b, SKIRT_TOP), (a, SKIRT_TOP)], "paint", holes=step, step=(9, 9), isl="side")
        # Its lower edge is folded inwards.
        m.add([f(a, SKIRT), f(b, SKIRT), f(b, SKIRT) - V(0.035, 0, 0), f(a, SKIRT) - V(0.035, 0, 0)][::-1], "paint", isl="side")
        for h in step:
            m.rim(f, h, U, 0.12, tint=DARK)
            m.surface(offset(f, -0.12), h, U, step=(9, 9), tint=BLACK)
            tread(m, f(STEP[1][0] + 0.03, 0.850), f(STEP[1][2] - 0.03, 0.850), (1, 0, 0), 0.10)
        # Dark behind the joints
        m.add([side(y, z) - V(d + 0.012, 0, 0) for y, z in ((a - 0.03, SKIRT + 0.002), (a + 0.03, SKIRT + 0.002), (a + 0.03, SKIRT_TOP), (a - 0.03, SKIRT_TOP))], "rubber")
        m.add([side(y, z) - V(d + 0.012, 0, 0) for y, z in ((b - 0.03, SKIRT + 0.002), (b + 0.03, SKIRT + 0.002), (b + 0.03, SKIRT_TOP), (b - 0.03, SKIRT_TOP))], "rubber")
        n = max(1, round((b - a) / 0.95))
        for i in range(n + 1):
            y = a + 0.07 + (b - a - 0.14) * i / n
            if b - a > 0.4 and (b < -0.01 or i < n):
                m.lathe([(0.015, 0), (0.013, 0.005), (0.007, 0.006), (0.007, 0.002), (0, 0.002)], "rubber", f(y, SKIRT_TOP - 0.045), (1, 0, 0), 10, 40)
    for c, (a, b) in zip(JACKS, lift):
        hole = rect(c - 0.095, 0.830, c + 0.095, 1.040, 0.03, 4)
        m.surface(f, [(a, JACK_BOTTOM), (b, JACK_BOTTOM), (b, SKIRT_TOP), (a, SKIRT_TOP)], "paint", holes=[hole], step=(9, 9), isl="side")
        w = V(0.2, 0, 0)
        p, q = f(a, JACK_BOTTOM), f(b, JACK_BOTTOM)
        m.add([p, q, q - w, p - w][::-1], U, tint=GREY)
        up = V(0, 0, SKIRT_TOP - JACK_BOTTOM)
        m.add([p, p - w, p - w + up, p + up][::-1], U, tint=GREY)
        m.add([q, q - w, q - w + up, q + up], U, tint=GREY)
        # Bolts at its corners
        for y in (a + 0.030, b - 0.030):
            for z in (JACK_BOTTOM + 0.04, SKIRT_TOP - 0.045):
                m.lathe([(0.010, 0), (0.008, 0.004), (0, 0.005)], "metal", f(y, z), (1, 0, 0), 8, 50)
        m.rim(f, hole, U, 0.09, tint=GREY)
        m.surface(offset(f, -0.09), hole, U, step=(9, 9), tint=DARK)
        x = side_x(c) - d
        # The round seat in it, and the ring below
        m.lathe([(0.070, 0), (0.070, 0.055), (0.058, 0.065), (0.030, 0.065), (0.026, 0.045), (0, 0.045)], U, (x - 0.09, c, 0.945), (1, 0, 0), 20, 40, tint=GREY)
        m.box((x - 0.09, c - 0.012, 1.00), (x - 0.02, c + 0.012, 1.04), U, tint=GREY)
        m.lathe([(0.030, 0), (0.030, 0.006), (0.019, 0.008), (0.017, 0.002), (0, 0.002)], "metal", (x, c, 0.735), (1, 0, 0), 14, 40)


# ---- The roof of the cab

def cab_roof(m):
    """x > 0. From the bend of the front it rises to the machine room and ends there with a wall."""
    A = NET[-4:, 0]
    ks = np.linspace(0, 1, 4)  # the same points as the last row of the front
    pts = [[V(p[0] * k, p[1] - CROWN * (1 - i / 3) * ((FACET - RA) / FACET) ** 2 * (1 - k * k), p[2]) for k in ks] for i, p in enumerate(A)]
    m.grid(pts, "paint", isl="roof", flip=True)
    end = [V(0, CAB_END, HUMP)] + [p for p in SECTION] + [V(SIDE - 0.10, CAB_END, WALL_TOP - 0.1), V(0, CAB_END, WALL_TOP - 0.1)]
    pts, tris = triangulate([(p[0], p[2]) for p in end])
    for t in tris:
        f = [V(pts[i][0], CAB_END, pts[i][1]) for i in t]
        m.add(f if newell(np.array(f))[1] > 0 else f[::-1], U, tint=DARK)


def build(m):
    """One end of the vehicle, the one towards -Y, up to the middle."""
    face(m)

    def half(a):
        apron_side(a, cheeks(a))
        wall(a)
        skirt(a)
        cab_roof(a)

    both(m, half)
