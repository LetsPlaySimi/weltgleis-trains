"""The body: walls with their windows and doors, roof, end walls, and the tub between the bogies."""
import math
import numpy as np
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.046, 0.048, 0.050), (0.022, 0.0225, 0.024), (0.012, 0.012, 0.013)
PLATE = (0.105, 0.112, 0.118)
STEEL, ALU = (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)

# ---- The cross-section. s is the height as far as the wall is upright, and from there the way along the wall up to the middle of the roof.

# [2] x, z
_line = spline([(SIDE, BEND), (SIDE - 0.004, BEND + 0.06), (1.355, 3.55), (1.250, 3.78), (1.080, 4.07), (0.825, 4.345), (0.580, 4.532), (0.440, 4.600), (0.350, 4.622), (0.180, 4.629), (0.0, TOP)])
_t = np.linspace(0, 1, 600)
_p = np.array([_line(t) for t in _t])
_l = BEND + np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_p, axis=0), axis=1))])
MID = float(_l[-1])  # s at the middle of the roof


def section(s):
    """x and z of the wall at s."""
    if s <= BEND:
        return SIDE, s
    t = np.interp(s, _l, _t)
    x, z = _line(t)
    return float(x), float(z)


def s_of(z):
    return z if z <= BEND else float(np.interp(z, _p[:, 1], _l))


def s_of_x(x):
    """For the roof, where the height hardly changes."""
    return float(np.interp(-abs(x), -_p[:, 0], _l))


def wall(y, s):
    x, z = section(s)
    return V(x, y, z)


def offset(f, d):
    """The same surface, d further out."""
    e = 1e-4

    def g(a, b):
        n = np.cross(f(a + e, b) - f(a - e, b), f(a, b + e) - f(a, b - e))
        return f(a, b) + unit(n) * d

    return g


def strip(m, a, b, s0, s1, mat, isl, step, f=wall):
    """A curved piece without holes. Its corners lie where `Mesh.surface` with this step has them, so that no gap opens between the two."""
    ss = np.linspace(s0, s1, max(1, math.ceil((s1 - s0) / step - 1e-6)) + 1)
    e = 1e-4
    P = np.array([[f(y, s) for s in ss] for y in (a, b)])
    N = [unit(np.cross(V(0, 1, 0), f(a, min(s + e, MID)) - f(a, s - e))) for s in ss]
    m.grid(P, mat, isl=isl, normals=np.array([N, N]))


# ---- Windows and doors. Everything is built at x > 0; the other side is mirrored.

ROUND = 0.085  # radius of the corners of the windows
RUBBER = 0.036
DEEP = 0.058  # from the skin to the lining
JOIN = 3.09  # below the upper windows: here the flat wall ends


def pane(m, f, line, step, opening=None, glass="glass"):
    """What fills the hole `line`: a rubber seal with a bright strip in it, the glass, and behind it the edge of the wall."""
    inner = inset(line, RUBBER)
    m.surface(f, line, "rubber", holes=[inset(line, 0.023)], step=step)
    m.surface(offset(f, 0.0015), inset(line, 0.023), "trim", holes=[inset(line, 0.030)], step=step)
    m.surface(f, inset(line, 0.030), "rubber", holes=[inner], step=step)
    m.surface(offset(f, -0.007), inset(line, RUBBER - 0.006), glass, step=step)
    m.rim(offset(f, -0.008), inner, "hood", DEEP - 0.008)
    if opening:
        # The upper part can be tilted inwards: a bar across, and a second pane
        y0, y1 = min(p[0] for p in inner), max(p[0] for p in inner)
        top = max(p[1] for p in inner)
        bar = rect(y0, top - opening - 0.045, y1, top - opening)
        m.surface(offset(f, -0.003), bar, "rubber", step=step)


def window(y0, y1, z0, z1):
    return rect(y0, s_of(z0), y1, s_of(z1), ROUND, 4)


def leaf(m, y0, y1, z0, z1, glass):
    """One half of a door, with its long window and the seal around it."""
    line = rect(y0, z0, y1, z1)
    u0, u1, w0, w1 = glass
    hole = rounded(rect(u0, w0, u1, w1), (u1 - u0) / 2 - 0.001, 5)
    f = offset(wall, -0.006)
    m.surface(f, line, "paint", holes=[hole], step=(9, 9), isl="wall")
    m.rim(f, line, "rubber", 0.05, inward=False)
    m.surface(offset(wall, -0.004), hole, "rubber", holes=[inset(hole, 0.028)], step=(9, 9))
    m.surface(offset(wall, -0.012), inset(hole, 0.022), "glass", step=(9, 9))
    m.rim(offset(wall, -0.012), inset(hole, 0.028), "hood", 0.035)


def leaves(kind, s):
    """The two leaves of the door at the end s: (y0, y1), and the window of each."""
    (a, b, z0, z1), (u, v, w0, w1) = kind
    mid = (a + b) / 2
    gap = 0.026
    for y0, y1, g0, g1 in ((a + 0.012, mid - gap, mid - v, mid - u), (mid + gap, b - 0.046, mid + u, mid + v)):
        yield tuple(sorted((s * y0, s * y1))), (*sorted((s * g0, s * g1)), w0, w1)


def door(m, s, kind):
    """Two leaves that swing out and slide."""
    a, b, z0, z1 = kind[0]
    mid = (a + b) / 2
    for (y0, y1), glass in leaves(kind, s):
        leaf(m, y0, y1, z0, z1, glass)
    # Behind the gaps
    y0, y1 = sorted((s * a, s * b))
    for u, v in ((y0, y0 + 0.055), (s * mid - 0.030, s * mid + 0.030), (y1 - 0.055, y1)):
        m.box((SIDE - 0.045, u, z0), (SIDE - 0.009, v, z1), "rubber", skip="-x")
    # The gutter above it, and the two round things over it: lamp and loudspeaker [3]
    m.box((SIDE - 0.02, y0 - 0.12, z1 + 0.012), (SIDE + 0.026, y1 + 0.12, z1 + 0.036), "paint", 0.008, isl="wall")
    for d, what in ((-0.075, "lamp_glass"), (0.075, "trim")):
        p = wall(s * mid + d, z1 + 0.145)
        n = unit(np.cross(V(0, 1, 0), wall(0, z1 + 0.15) - wall(0, z1 + 0.14)))
        m.lathe([(0.052, 0), (0.052, 0.006), (0.040, 0.010), (0.036, 0.007)], "trim", p, n, 14)
        m.lathe([(0.037, 0.007), (0, 0.009)], what, p, n, 14)
    if kind is LOW_DOOR:
        # The ramp that comes out below it
        m.box((SIDE - 0.30, y0 + 0.13, z0 - 0.045), (SIDE + 0.045, y1 - 0.13, z0 - 0.010), U, 0.008, tint=GREY)
        m.box((SIDE + 0.030, y0 + 0.14, z0 - 0.0095), (SIDE + 0.045, y1 - 0.14, z0 - 0.006), "trim", skip="-z")
    # On one leaf the push button, and the locks below [3]
    zb = 1.60 if kind is LOW_DOOR else 1.78
    y = s * mid - 0.075
    m.lathe([(0.040, 0), (0.040, 0.004), (0.034, 0.008), (0.026, 0.008)], "trim", (SIDE - 0.006, y, zb), (1, 0, 0), 14)
    m.lathe([(0.026, 0.008), (0.024, 0.013), (0, 0.014)], "button", (SIDE - 0.006, y, zb), (1, 0, 0), 12)
    if kind is LOW_DOOR:
        for d in (-1, 1):
            m.box((SIDE - 0.01, s * mid + d * 0.085 - 0.012, 1.02), (SIDE - 0.003, s * mid + d * 0.085 + 0.012, 1.18), "rubber", skip="-x")
    for q in (a + 0.18, b - 0.18):
        m.lathe([(0.018, 0), (0.018, 0.004), (0, 0.004)], "rubber", (SIDE - 0.006, s * q, zb + (0.05 if kind is HIGH_DOOR else -0.40)), (1, 0, 0), 8)


def louvre(m, y0, y1, z0, z1):
    """A large grille, set back a little. Its slats are in the texture: modelled ones flicker as soon as they are farther away."""
    line = rect(y0, z0, y1, z1)
    m.surface(offset(wall, -0.008), line, "paint", step=(9, 9), isl="wall")
    m.rim(wall, line, "paint", 0.008, isl="wall")


def display(m):
    """Shows where the train goes: dark behind glass, in a frame. The lights are an object of their own, see `sign`."""
    y0, y1, z0, z1 = DISPLAY
    m.prism(rect(y0, z0, y1, z1, 0.02, 2), "paint", (SIDE - 0.002, 0, 0), (0, 1, 0), (0, 0, 1), 0.010, holes=[rect(y0 + 0.0525, z0 + 0.060, y1 - 0.0525, z1 - 0.047)], isl="wall", back=False)
    m.add([V(SIDE + 0.0015, y0 + 0.05, z0 + 0.045), V(SIDE + 0.0015, y1 - 0.05, z0 + 0.045), V(SIDE + 0.0015, y1 - 0.05, z1 - 0.045), V(SIDE + 0.0015, y0 + 0.05, z1 - 0.045)], "screen")


def sign(s):
    """The lit part of the display on one side (1 is the left one), as a picture that can be read from outside. The game draws on it."""
    m = Mesh()
    w, h = SIGN_SIDE[0] / 2, SIGN_SIDE[1] / 2
    z = (DISPLAY[2] + DISPLAY[3]) / 2 + 0.0065
    # From outside, the front of the vehicle is on the left of the left side and on the right of the other one.
    m.add([V(s * (SIDE + 0.004), s * y, z + v) for y, v in ((-w, -h), (w, -h), (w, h), (-w, h))], "sign", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return m


def latch(m, y, z):
    m.box((SIDE - 0.002, y - 0.045, z - 0.022), (SIDE + 0.004, y + 0.045, z + 0.022), "trim", skip="-x")
    m.add([V(SIDE + 0.0045, y - 0.032, z - 0.013), V(SIDE + 0.0045, y + 0.032, z - 0.013), V(SIDE + 0.0045, y + 0.032, z + 0.013), V(SIDE + 0.0045, y - 0.032, z + 0.013)], "hole")


def hatches(m, s, place):
    """The cupboards at the end: two lids with latches and a grille. Their joints are in the normal map of `paint`. [3]"""
    y0, y1 = place
    w = y1 - y0
    for y in (y0 + 0.24 * w, y1 - 0.26 * w):
        for z in (2.70, 1.72):
            latch(m, s * y, z)
    # The grille in its frame, with a hinge below and screws around both lids
    a, b = sorted((s * (y0 + 0.07), s * (y1 - 0.10)))
    m.prism(rect(a, 2.055, b, 2.295, 0.012, 1), "paint", (SIDE - 0.002, 0, 0), (0, 1, 0), (0, 0, 1), 0.012, holes=[rect(a + 0.05, 2.105, b - 0.05, 2.235)], isl="wall", back=False)
    m.add([V(SIDE + 0.0015, a + 0.05, 2.105), V(SIDE + 0.0015, b - 0.05, 2.105), V(SIDE + 0.0015, b - 0.05, 2.235), V(SIDE + 0.0015, a + 0.05, 2.235)], "grille", uv=[(a * 14, 0), (b * 14, 0), (b * 14, 1), (a * 14, 1)])
    for y in (y0 + 0.12 * w, y0 + 0.5 * w, y1 - 0.12 * w):
        for z in (3.06, 1.985, 1.865):
            m.lathe([(0.015, 0), (0.015, 0.004), (0, 0.004)], "trim" if z > 1.9 else "rubber", (SIDE, s * y, z), (1, 0, 0), 6)
    u, v = sorted((s * (y0 + 0.13), s * (y1 - 0.13)))
    m.box((SIDE - 0.002, u, 1.795), (SIDE + 0.010, v, 1.807), "paint", isl="wall", skip="-x")


# What each side has. A window is (y0, y1, z0, z1, how much of it opens).

def _row(centres, z, opens=(), w=WIDE):
    return [(c * PITCH - w / 2, c * PITCH + w / 2, *z, 0.26 if i in opens else None) for i, c in enumerate(centres)]


def _at(s, *windows):
    """Windows at the end s: (from, to, how much of it opens)."""
    return [(*sorted((s * a, s * b)), *MIDDLE, o) for a, b, o in windows]


_ends = lambda s: _at(s, (LOUVRE[0], LOUVRE[1], 0.26))
CUPBOARD, TRAILER_CUPBOARD = (11.32, 13.03), (11.15, 12.80)  # [3]
_ten = np.arange(10) - 4.5
_eight = np.arange(8) - 3.5
# The coaches of both classes are the same outside. [3] The left side has the wide window of the first end and the cupboards of the other
# one, the right side [2] a small window with a grille below it at both ends.
COACH = {
    "left": {"windows": _row(range(-5, 6), UPPER, (1, 5)) + _row(_ten, LOWER, (2, 5)) + _at(-1, (11.32, 12.62, None)),
             "louvres": [], "lids": [CUPBOARD], "door": HIGH_DOOR},
    "right": {"windows": _row(range(-5, 6), UPPER, (4, 9)) + _row(_ten, LOWER, (9,)) + _ends(-1) + _ends(1),
              "louvres": [(-LOUVRE[1], -LOUVRE[0], *LOUVRE[2:]), LOUVRE], "lids": [], "door": HIGH_DOOR},
}
# The driving trailer: the place for bicycles and wheelchairs and the toilet are below on the left side. [3] left, [2] right
_six = [(-5.50, -4.24, *LOWER, None), (-4.10, -2.86, *LOWER, 0.26), (-2.70, -1.88, *LOWER, None), (1.48, 2.73, *LOWER, None), (2.87, 4.12, *LOWER, None), (4.26, 5.51, *LOWER, None)]
TRAILER = {
    "left": {"windows": _row(range(-5, 6), UPPER, (0, 7, 9)) + _six + [(-9.63, -8.82, 2.17, 3.09, None)] + _at(1, (9.71, 10.97, None), (8.77, 9.57, None)),
             "louvres": [FRONT_LOUVRE], "lids": [TRAILER_CUPBOARD], "door": LOW_DOOR},
    "right": {"windows": _row(range(-5, 6), UPPER, (6, 8, 10)) + _row(_eight, LOWER, (7,)) + [(-9.98, -8.73, 2.15, 3.07, None)] + _at(1, (8.82, 9.62, None), (10.0, 10.8, 0.26), (11.16, 11.98, None)),
              "louvres": [TRAILER_LOUVRE], "lids": [], "door": LOW_DOOR},
}
# [3] The lower edge of the wall towards the end, y and z; on the coaches it goes down again below the doors.
LOW_EDGE = [(SLOPE[1], SILL), (8.03, 0.59), (8.13, 0.706), (8.30, 0.84), (8.43, 0.89), (SLOPE[0], SOLE)]
HIGH_EDGE = [(HIGH_SLOPE[1], SILL), (8.27, 0.60), (8.37, 0.74), (8.50, 0.88), (HIGH_SLOPE[0], SOLE), (8.74, SOLE), (8.86, 0.80), (11.17, 0.80), (11.33, SOLE)]


def side(m, what, front):
    """x > 0, from y = `front` to the rear end."""
    kind = what["door"]
    d = kind[0]
    door_holes = [rect(*sorted((s * d[0], s * d[1]))[:1], d[2], sorted((s * d[0], s * d[1]))[1], d[3]) for s in (-1, 1)]
    edge = HIGH_EDGE if kind is HIGH_DOOR else LOW_EDGE
    end = END - BEVEL
    # Two halves, because they lie in different rows of the texture
    for a, b in ((front, 0.0), (0.0, end)):
        if a < 0:
            low = [(a, SOLE), *[(-y, z) for y, z in edge[::-1]], (b, SILL)]
        else:
            low = [(a, SILL), *edge, (b, SOLE)]
        line = low + [(b, JOIN), (a, JOIN)]
        holes = [window(*w[:4]) for w in what["windows"] if w[2] != UPPER[0] and a <= w[0] < b]
        holes += [h for h in door_holes if a <= h[0][0] < b] + [rect(u, z0, v, z1) for u, v, z0, z1 in what["louvres"] if a <= u < b]
        m.surface(wall, line, "paint", holes=holes, step=(9, 9), isl="wall")
    cut = -PITCH / 2
    far = 7.78
    strip(m, front, -far, JOIN, EDGE, "paint", "wall", 0.145)
    strip(m, far, end, JOIN, EDGE, "paint", "wall", 0.145)
    for a, b in ((-far, cut), (cut, far)):
        holes = [window(*w[:4]) for w in what["windows"] if w[2] == UPPER[0] and a <= w[0] < b]
        m.surface(wall, rect(a, JOIN, b, EDGE), "paint", holes=holes, step=(6.0, 0.145), isl="wall")
    for w in what["windows"]:
        pane(m, wall, window(*w[:4]), (9, 0.145) if w[2] == UPPER[0] else (9, 9), w[4])
    for s in (-1, 1):
        door(m, s, kind)
    for u, v, z0, z1 in what["louvres"]:
        louvre(m, u, v, z0, z1)
        # Its frame with screws
        m.prism(rect(u - 0.04, z0 - 0.09, v + 0.04, z1 + 0.05), "paint", (SIDE - 0.002, 0, 0), (0, 1, 0), (0, 0, 1), 0.006, holes=[rect(u, z0, v, z1)], isl="wall", back=False)
    for place in what["lids"]:
        hatches(m, 1, place)
    display(m)
    lamps(m, kind)


def lamps(m, kind):
    """Small things on the wall: the levers to open the doors from outside behind their glass, and the way in for the water. [2], [3]"""
    for s in (-1, 1):
        y = s * (5.03 if kind is LOW_DOOR else 8.10)
        m.box((SIDE - 0.004, y - 0.035, 1.03), (SIDE + 0.004, y + 0.035, 1.12), "rubber", skip="-x")
    if kind is HIGH_DOOR:
        for s in (-1, 1):
            # The folding step: a box and a round shaft below the door, on arms [3]
            a, b = sorted((s * 9.02, s * 10.98))
            m.prism([(1.17, 0.625), (1.355, 0.625), (1.375, 0.66), (1.345, 0.765), (1.17, 0.765)], U, (0, b, 0), (1, 0, 0), (0, 0, 1), b - a - 0.10, 0.006, tint=PLATE)
            for y0, y1 in ((a, a + 0.36), (b - 0.36, b)):
                m.cyl((1.32, y0, 0.655), (1.32, y1, 0.655), 0.058, U, 14, tint=PLATE)
            for y in (a + 0.45, b - 0.45):
                m.box((1.14, y - 0.10, 0.74), (1.19, y + 0.10, SOLE), U, tint=PLATE)
            for i in range(4):
                m.lathe([(0.013, 0), (0.013, 0.006), (0, 0.006)], "trim", (1.352, a + 0.35 + (b - a - 0.7) * i / 3, 0.735), (0.96, 0, 0.27), 6)
            for y, d in ((a + 0.12, 1), (b - 0.12, -1)):
                m.cable([(1.30, y + d * 0.13, 0.80), (1.36, y + d * 0.03, 0.70), (1.37, y, 0.55), (1.33, y + d * 0.10, 0.50)], 0.010, "trim", 5, 8)


# ---- Roof

BEVEL = 0.045  # the edge between the walls and the end wall


def roof(m, front, coolers):
    """x > 0. `coolers`: for each unit (y0, y1, y of the flat grille beside it: y0, y1)."""
    end = END - BEVEL
    s0, s1 = EDGE + 0.05, s_of_x(0.52)
    f0, f1 = EDGE + 0.10, s_of_x(0.60)
    holes = []
    for a, b, c, d in coolers:
        holes += [rect(a, s0, b, s1)] + ([rect(c, f0, d, f1)] if c is not None else [])
    y = front
    for a, b, c, d in sorted(coolers, key=lambda q: q[0]):
        u, v = (max(min(a, c) - 0.03, front), max(b, d) + 0.03) if c is not None else (a - 0.03, b + 0.03)
        if u > y:
            strip(m, y, u, EDGE, MID, "paint", "roof", 0.13)
        m.surface(wall, rect(u, EDGE, v, MID), "paint", holes=[h for h in holes if u < h[0][0] < v], step=(0.9, 0.13), isl="roof")
        y = v
    strip(m, y, end, EDGE, MID, "paint", "roof", 0.13)
    for a, b, c, d in coolers:
        # Three fields of slats in a frame, standing a little out of the roof
        f = offset(wall, 0.012)
        fields = [rect(a + 0.05 + (b - a - 0.04) / 3 * i, s0 + 0.10, a + 0.01 + (b - a - 0.04) / 3 * (i + 1), s1 - 0.05) for i in range(3)]
        m.surface(f, rect(a, s0, b, s1), U, holes=fields, step=(9, 0.16), tint=GREY)
        m.rim(f, rect(a, s0, b, s1), U, 0.02, tint=GREY, inward=False)
        m.surface(offset(wall, -0.09), rect(a, s0, b, s1), "hole", step=(9, 0.2))
        for g in fields:
            u, v = g[0][0], g[1][0]
            lo, hi = g[0][1], g[2][1]
            for i in range(6):
                q = lo + (hi - lo) * (i + 0.5) / 6
                p0, p1 = offset(wall, 0.008)(u, q - 0.030), offset(wall, -0.035)(u, q + 0.028)
                e = V(0, v - u, 0)
                m.add([p0, p0 + e, p1 + e, p1], U, tint=GREY)
                m.add([p1, p1 + e, p0 + e, p0], U, tint=DARK)
                k = offset(wall, -0.012)(u, q - 0.034)
                m.add([k, k + e, p0 + e, p0], U, tint=GREY)
            for q in (lo - 0.05,):
                # The hinges at the lower edge
                for y in (u + 0.10, v - 0.10):
                    p = offset(wall, 0.012)(y, q)
                    m.box(p - V(0.012, 0.02, 0.02), p + V(0.014, 0.02, 0.012), U, tint=DARK)
        if c is None:
            continue
        f = offset(wall, 0.006)
        m.surface(f, rect(c, f0, d, f1), U, holes=[rect(c + 0.035, f0 + 0.035, d - 0.035, f1 - 0.035)], step=(9, 0.16), tint=GREY)
        m.rim(f, rect(c, f0, d, f1), U, 0.02, tint=GREY, inward=False)
        rows = np.linspace(f0 + 0.03, f1 - 0.03, 5)
        P = np.array([[offset(wall, -0.004)(y, q) for q in rows] for y in (c + 0.03, d - 0.03)])
        uv = np.array([[(y * 10, q) for q in rows] for y in (c + 0.03, d - 0.03)])
        m.grid(P, "grille", uv=uv)


def outline(d=0.0, low=SOLE):
    """The cross-section, d smaller, as (x, z) from the lower right corner over the roof to the lower left one."""
    s = [low + d, *np.linspace(BEND, EDGE, 8), *np.linspace(EDGE, MID, 11)[1:]]
    pts = []
    for q in s:
        x, z = section(q)
        e = 1e-3
        (x0, z0), (x1, z1) = section(q - e), section(min(q + e, MID))
        n = unit(V(z1 - z0, x0 - x1)) if q < MID else V(0, 1)
        pts.append((x - n[0] * d, z - n[1] * d if q > low + d else z))
    return pts + [(-x, z) for x, z in pts[-2::-1]]


GANGWAY = 0.50, 1.28, 3.27  # half the width, z from, to: [2]


def end_wall(m):
    """At the rear, y = END. The other end of the coach is the same turned round."""
    big, small = outline(), outline(BEVEL)
    y = END - BEVEL
    for i in range(len(big) - 1):
        a, b, c, d = big[i], big[i + 1], small[i + 1], small[i]
        na, nb = (unit(V(p[0] - q[0], 0, p[1] - q[1]) if math.dist(p, q) > 1e-9 else V(1, 0, 0)) for p, q in ((a, d), (b, c)))
        back = V(0, 1, 0)
        m.add([V(a[0], y, a[1]), V(b[0], y, b[1]), V(c[0], END, c[1]), V(d[0], END, d[1])][::-1], "paint", [back, back, nb, na], isl="end")
    w, z0, z1 = GANGWAY
    # The corner of the wall is lower than the door, so the hole is a notch.
    face = [(-x, z) for x, z in small]
    hole = [(w, SOLE + BEVEL), (w, z1), (-w, z1), (-w, SOLE + BEVEL)]
    m.prism(clean(face + hole), "paint", (0, END - 0.002, 0), (-1, 0, 0), (0, 0, 1), 0.002, isl="end", back=False)
    # Way to the next coach: side walls, floor, and the door deep inside
    q = END - 0.34
    m.add([V(w, q, z0), V(w, q, z1), V(w, END, z1), V(w, END, z0)], "hood")
    m.add([V(-w, q, z0), V(-w, q, z1), V(-w, END, z1), V(-w, END, z0)][::-1], "hood")
    m.add([V(-w, q, z1), V(w, q, z1), V(w, END, z1), V(-w, END, z1)][::-1], "hood")
    m.add([V(-w, q, z0), V(w, q, z0), V(w, END, z0), V(-w, END, z0)], "feet")
    m.add([V(-w, END, SOLE), V(w, END, SOLE), V(w, END, z0), V(-w, END, z0)][::-1], U, tint=DARK)
    glass = rect(-0.20, 1.95, 0.20, 2.95, 0.05, 3)
    m.prism(rect(-w, z0, w, z1), "hood", (0, q, 0), (-1, 0, 0), (0, 0, 1), 0.03, holes=[glass], back=False)
    m.prism(glass, "glass", (0, q + 0.01, 0), (-1, 0, 0), (0, 0, 1), 0.004, back=False)
    m.box((0.30, q + 0.03, 1.95), (0.34, q + 0.055, 2.55), "trim", 0.0)
    # Rubber rolls around the passage: they press on those of the next coach. [2]
    for x in (-1, 1):
        m.lathe([(0.105, 0), (0.115, 0.03), (0.115, 1.98), (0.105, 2.0)], "rubber", (x * 0.665, END + 0.105, 1.29), (0, 0, 1), 14)
        a, b = sorted((x * 0.50, x * 0.60))
        m.box((a, END - 0.002, 1.28), (b, END + 0.12, 3.27), "rubber")
        m.add([V(x * 0.62, END + 0.004, 1.25), V(x * 0.80, END + 0.004, 1.25), V(x * 0.80, END + 0.004, 3.3), V(x * 0.62, END + 0.004, 3.3)][:: -x], "rubber")
    m.lathe([(0, -0.004), (0.090, 0), (0.105, 0.015), (0.105, 1.585), (0.090, 1.60), (0, 1.604)], "rubber", (-0.80, END + 0.105, 3.375), (1, 0, 0), 14)
    m.prism([(-0.86, 3.47), (0.86, 3.47), (0.72, 3.52), (-0.72, 3.52)][::-1], "paint", (0, END - 0.01, 0), (-1, 0, 0), (0, 0, 1), 0.16, isl="end", back=False)
    m.box((-0.52, END - 0.01, 1.215), (0.52, END + 0.19, 1.255), U, 0.008, tint=GREY)
    # The red lamps
    for x in (-1, 1):
        o = (x * 0.99, END - 0.001, 1.97)
        m.lathe([(0.105, 0), (0.105, 0.008), (0.085, 0.012), (0.080, 0.004)], "trim", o, (0, 1, 0), 18, 30)
        m.lathe([(0.082, 0.005), (0.05, 0.010), (0, 0.013)], "light_tail", o, (0, 1, 0), 18, 40)


def clean(p):
    return [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 1e-5]


# ---- Below

def below(m, front, slope):
    """x > 0: the tub with its sloping ends, and the floor above the bogies."""
    # [2] x, z of the tub from its upper edge to the middle
    tub = [(SIDE - 0.022, SILL + 0.03), (SIDE - 0.022, 0.475), (1.03, BELLY), (0.0, BELLY)]
    for (x0, z0), (x1, z1) in zip(tub, tub[1:]):
        m.add([V(x0, -TUB, z0), V(x0, TUB, z0), V(x1, TUB, z1), V(x1, -TUB, z1)][::-1], U, tint=DARK)
    for s in (-1, 1):
        # Towards the bogie: up along the line of the wall
        a, b, c = V(0, s * TUB, BELLY), V(0, s * (slope[0] + 0.02), SOLE + 0.02), SIDE - 0.022
        face = [a, V(1.03, a[1], a[2]), V(c, s * (slope[1] - 0.06), 0.475), V(c, b[1], b[2]), b]
        m.add(face if s < 0 else face[::-1], U, tint=DARK)
        gap = [V(c, s * TUB, SILL + 0.03), V(c, s * TUB, 0.475), V(1.03, s * TUB, BELLY), V(c, s * (slope[1] - 0.06), 0.475), V(c, s * (slope[1] + 0.03), SILL + 0.06)]
        m.add(gap if s > 0 else gap[::-1], U, tint=DARK)
        y0, y1 = sorted((s * (slope[0] + 0.02), s * (END - 0.02) if s > 0 else front))
        m.add([V(0, y0, SOLE + 0.02), V(c, y0, SOLE + 0.02), V(c, y1, SOLE + 0.02), V(0, y1, SOLE + 0.02)][::-1], U, tint=DARK)
        # The beam along the edge
        m.box((c - 0.09, y0, SOLE - 0.05), (c - 0.03, y1, SOLE + 0.02), U, tint=DARK, skip="+z")
    # Lids, a rail and steps in the side of the tub
    for y in (-4.2, -1.1, 0.9, 3.4):
        m.box((1.34, y - 0.33, 0.488), (SIDE - 0.018, y + 0.33, 0.518), U, tint=GREY, skip="-x")
