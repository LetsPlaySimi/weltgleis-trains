"""Tank wagon for mineral oil, type Zacns, 95 m3.

[1] Wascosa, data sheet "Euro tank car Za(c)ns", known only from an excerpt: 16.88 m over the buffers, outer axles 12.84 m apart, 24.2 t empty.
[2] Photo of such a wagon square to the side (flickr, "Wascosa Type Zacns Tank Car"), measured with the outer axles as scale: tank about 13.8 m
    long, six ribs 1.9 m apart, saddles, board, platforms, walkway. Good to about 5 cm, less in height because the camera was close.
[3] Tank ends as the usual shape "Korbbogenboden" (DIN 28013): crown radius 0.8 D, knuckle 0.154 D. With 3.02 m across and 13.9 m in length
    the tank holds 95 m3 within its wall; the diameter is calculated that way.
Everything else is an estimate after photos.
"""
import math
import re
import numpy as np
from shapes import *
import brakes
import ends
from ends import CAST, DARK, RED, STEEL, U, YELLOW, rail
from textures import LEFT, RIGHT, Layout, Relief

LENGTH, PIVOTS = 16.88, 11.04  # [1], and the wheelbase of 1.80 m
BEAM = LENGTH / 2 - ends.BUFFER_LENGTH
R, AXIS, HALF = 1.51, 2.65, 6.95  # [3] radius, height of the middle, half the length of the tank
CROWN, KNUCKLE = 1.6 * R, 0.308 * R  # [3]
TURNED = math.asin((R - KNUCKLE) / (CROWN - KNUCKLE))  # where the crown goes over into the knuckle
DEPTH = CROWN - (CROWN - KNUCKLE) * math.cos(TURNED)
STRAIGHT = HALF - DEPTH
RIBS = [-4.79, -2.87, -0.95, 0.95, 2.87, 4.79]  # [2]
BAND = -0.33  # the white band at the valves [2]
N = 36
ZINC, GREY = (0.34, 0.35, 0.36, 0.5), (0.058, 0.059, 0.062)
# The board with the writing, from the end towards the middle: y, z, and how far out [2]
BOARD_Y, BOARD_Z, BOARD_X = (4.55, 6.85), (1.02, 1.99), 1.42

# ---- Where faces lie in `paint`. The tank is unrolled: upwards is the way along its skin, with the height of its middle as zero point.
HEAD = [(CROWN * math.sin(t), CROWN * (1 - math.cos(t))) for t in np.linspace(0, TURNED, 4)]
HEAD += [(R - KNUCKLE + KNUCKLE * math.sin(t), DEPTH - KNUCKLE * math.cos(t)) for t in np.linspace(TURNED, math.pi / 2, 5)[1:]]
HEAD = np.array(HEAD)  # radius and depth behind the tip
_way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(HEAD, axis=0), axis=1))])


def skin(s):
    return lambda p: np.stack([s * p[:, 1], AXIS + R * np.arctan2(p[:, 2] - AXIS, s * p[:, 0])], 1)


def head(s):
    """The ends unrolled from their tip, s = -1 for the front."""
    def to(p):
        x, z = p[:, 0], p[:, 2] - AXIS
        r = np.hypot(x, z)
        k = np.interp(r + HALF - s * p[:, 1], HEAD.sum(1), _way) / np.maximum(r, 1e-9)
        return np.stack([-s * x * k, AXIS + z * k], 1)
    return to


LAYOUT = Layout(4096)
ARC = R * math.pi / 2 + 0.005
LAYOUT.add("left", 8, 8, 2 * STRAIGHT + 0.02, 2 * ARC, 285, -STRAIGHT - 0.01, AXIS + ARC, skin(1))
LAYOUT.add("right", 8, 1380, 2 * STRAIGHT + 0.02, 2 * ARC, 285, -STRAIGHT - 0.01, AXIS + ARC, skin(-1))
WAY = _way[-1] + 0.01
LAYOUT.add("front", 8, 2752, 2 * WAY, 2 * WAY, 250, -WAY, AXIS + WAY, head(-1))
LAYOUT.add("rear", 952, 2752, 2 * WAY, 2 * WAY, 250, -WAY, AXIS + WAY, head(1))
for i, (name, to) in enumerate((("board_left", LEFT), ("board_right", RIGHT))):
    LAYOUT.add(name, 1896, 2752 + 450 * i, 2.30, 0.97, 450, -6.85, 1.99, to)
for i, (name, to) in enumerate((("frame_left", LEFT), ("frame_right", RIGHT))):
    LAYOUT.add(name, 8, 3696 + 200 * i, 15.66, 0.74, 260, -7.83, 1.64, to)


def face(m, pts, normals, mat, isl=None, tint=None):
    """A face whose corners are put into the right order for its normals."""
    pts, normals = np.array(pts, float), np.array(normals, float)
    if newell(pts) @ normals.mean(0) < 0:
        pts, normals = pts[::-1], normals[::-1]
    m.add(pts, mat, normals, isl, tint)


def around(m, line, normals, isl=None):
    """A line of (radius, y) turned about the middle of the tank. Without a name faces belong to the side they are on."""
    a = np.arange(N + 1) * 2 * math.pi / N
    at = lambda q, t: V(q[0] * math.cos(t), q[1], AXIS + q[0] * math.sin(t))
    n = lambda q, t: V(q[0] * math.cos(t), q[1], q[0] * math.sin(t))
    for (p, q), (np_, nq) in zip(zip(line, line[1:]), zip(normals, normals[1:])):
        for t0, t1 in zip(a, a[1:]):
            c = [(p, np_, t0), (p, np_, t1), (q, nq, t1), (q, nq, t0)]
            if p[0] < 1e-9:
                c = c[1:]
            face(m, [at(x, t) for x, _, t in c], [n(y, t) for _, y, t in c], "paint", isl or ("left" if math.cos((t0 + t1) / 2) > 0 else "right"))


def shell(m):
    w, h = 0.060, 0.042
    edges = [-STRAIGHT] + [y + s * w for y in RIBS for s in (-1, 1)] + [STRAIGHT]
    for y0, y1 in zip(edges[::2], edges[1::2]):
        around(m, [(R, y0), (R, y1)], [(1, 0), (1, 0)])
    k = math.sqrt(0.5)
    for y in RIBS:
        around(m, [(R, y - w), (R + h, y - w * 0.45), (R + h, y + w * 0.45), (R, y + w)], [(k, -k), (0.94, -0.34), (0.94, 0.34), (k, k)])
    turn = [(math.sin(t), -math.cos(t)) for t in [*np.linspace(0, TURNED, 4), *np.linspace(TURNED, math.pi / 2, 5)[1:]]]
    for s, name in ((-1, "front"), (1, "rear")):
        around(m, [(r, s * (HALF - d)) for r, d in HEAD], [(r, -s * y) for r, y in turn], name)


def tank_x(z):
    return math.sqrt(max(R * R - (z - AXIS) ** 2, 0))


def saddle(m):
    """What carries the tank above the bogie at +Y: a sheet from the skin down to a short side sill, and plates across."""
    top = 1.56
    for s, isl in ((1, "frame_left"), (-1, "frame_right")):
        # From the tip towards the end: y, height at the tank, foot of the sheet (x, z)
        low = [(3.20, 1.50, tank_x(1.44), 1.44), (4.70, top, 1.30, 1.15), (STRAIGHT, top, 1.30, 1.15), (6.55, 1.45, 1.30, 1.15), (6.98, 1.24, 1.30, 1.15)]
        up = [V(s * (tank_x(z) - 0.005 if y < 6.9 else 1.10), y, z) for y, z, _, _ in low]
        up[3] = V(s * 1.0, 6.55, 1.45)
        down = [V(s * x, y, z) for y, _, x, z in low]
        for i in range(4):
            for tri in ((up[i], down[i], down[i + 1]), (up[i], down[i + 1], up[i + 1])):
                n = unit(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
                n = n * np.sign(n[0] * s)
                face(m, tri, [n] * 3, "paint", isl)
                face(m, [p - n * 0.012 for p in tri], [-n] * 3, U, tint=GREY)
        # The short sill, a channel that is open to the inside
        m.box((s * 1.285, 4.70, 0.93), (s * 1.30, BEAM, 1.15), "paint", isl=isl)
        m.box((s * 1.20, 4.70, 0.93), (s * 1.285, BEAM, 0.945), U, tint=GREY)
        m.box((s * 1.10, 6.98, 1.135), (s * 1.285, BEAM, 1.15), U, tint=GREY)
        for y in (5.15, 5.85):
            m.box((s * 1.30, y - 0.006, 0.935), (s * 1.335, y + 0.006, 1.145), "paint", isl=isl + "*")
        ends.tow_hook(m, s, 5.50, 1.30, 0.99)
    # Plates across, cut out round the tank
    for y, half in ((4.70, 1.285), (5.52, 1.285), (6.16, 1.285)):
        t = np.linspace(-math.asin(1.0 / R), math.asin(1.0 / R), 13)
        arc = [(-(R - 0.006) * math.sin(a), AXIS - (R - 0.006) * math.cos(a)) for a in t]
        m.prism([(-half, 0.99), (half, 0.99), (half, 1.145), *arc, (-half, 1.145)], U, (0, y + 0.008, 0), (1, 0, 0), (0, 0, 1), 0.016, tint=GREY)
    m.box((-1.285, 4.70, 0.99), (1.285, BEAM, 1.005), U, tint=GREY)
    m.box((-0.95, PIVOTS / 2 - 0.28, 0.93), (0.95, PIVOTS / 2 + 0.28, 0.99), U, tint=GREY)
    for s in (-1, 1):  # the beams that take the pull of the coupling
        m.box((s * 0.18, 6.16, 1.005), (s * 0.30, BEAM, 1.16), U, tint=GREY)


def middle(m):
    """Two long channels between the saddles, with small feet below the ribs."""
    for s in (-1, 1):
        m.box((s * 1.035, -4.70, 0.92), (s * 1.05, 4.70, 1.13), U, tint=GREY)
        for z in (0.92, 1.115):
            m.box((s * 0.96, -4.70, z), (s * 1.035, 4.70, z + 0.015), U, tint=GREY)
        for y in RIBS[1:5]:
            p = rounded([(-0.13, 1.13), (0.13, 1.13), (0.07, 1.32), (0.17, 1.55), (-0.17, 1.55), (-0.07, 1.32)], [0, 0, 0.12, 0, 0, 0.12], 2)
            m.prism([(y + a, b) for a, b in p], "paint", (0.965 if s > 0 else -1.045, 0, 0), (0, 1, 0), (0, 0, 1), 0.08, isl=("frame_left" if s > 0 else "frame_right"), smooth=40)
    for y in (-3.6, -2.3, -1.0, 0.9, 1.85, 2.95, 3.75):
        m.box((-1.035, y - 0.04, 0.95), (1.035, y + 0.04, 1.09), U, tint=GREY)
    # What the parts of the brake hang on
    for x, y, z in ((-0.55, 0.95, 0.88), (-0.55, 1.85, 0.88), (0.62, 2.95, 0.85), (0.05, 1.10, 0.88), (0.60, 1.85, 0.83), (0.05, 2.95, 0.73)):
        m.box((x - 0.03, y - 0.025, z), (x + 0.03, y + 0.025, 0.96), U, tint=GREY)
    for s in (-1, 1):  # changeover levers, see brakes.equipment
        y = BRAKE - s * 0.9
        m.box((s * 1.03, y - 0.10, 0.84), (s * 1.185, y + 0.10, 0.93), U, tint=GREY)


BRAKE = 2.10  # the middle of the brake, beside the valves [2]


def valves(m):
    """Outlets at both sides below the white band: the pipe for the oil and a thinner one for the gas that comes back."""
    y = BAND
    m.cyl((0, y, 0.74), (0, y, AXIS - R + 0.02), 0.13, U, 10, tint=GREY)
    m.cyl((0, y, 1.06), (0, y, 1.10), 0.20, U, 10, tint=CAST)
    m.cyl((-1.06, y, 0.70), (1.06, y, 0.70), 0.065, U, 8, caps=False, tint=GREY)
    m.cyl((-1.06, y + 0.42, 0.74), (1.06, y + 0.42, 0.74), 0.035, U, 6, caps=False, tint=GREY)
    m.cyl((0.45, y + 0.42, 0.74), (0.45, y + 0.42, AXIS - R * math.cos(0.3) + 0.02), 0.035, U, 6, caps=False, tint=GREY)
    for s in (-1, 1):
        e = (s, 0, 0)
        # Valve with its flange, and the cap with two ears
        m.lathe([(0.065, 0), (0.115, 0), (0.115, 0.05), (0.075, 0.055), (0.085, 0.10), (0.10, 0.10), (0.10, 0.155), (0.06, 0.18), (0, 0.18)], U, (s * 1.04, y, 0.70), e, 9, 30, tint=ZINC)
        m.box((s * 1.155, y - 0.135, 0.685), (s * 1.18, y + 0.135, 0.715), U, tint=STEEL)
        m.lathe([(0.035, 0), (0.07, 0), (0.07, 0.04), (0.055, 0.045), (0.055, 0.11), (0, 0.12)], U, (s * 1.05, y + 0.42, 0.74), e, 9, 30, tint=ZINC)
        m.box((s * 1.075, y - 0.012, 0.80), (s * 1.10, y + 0.20, 0.825), U, tint=RED)
        m.box((s * 1.075, y - 0.012, 0.80), (s * 1.10, y + 0.012, 0.76), U, tint=RED)
        # The frame that carries both
        for a in (y - 0.20, y + 0.60):
            m.box((s * 0.985, a - 0.025, 0.60), (s * 1.035, a + 0.025, 0.93), U, tint=GREY)
        m.box((s * 0.985, y - 0.20, 0.575), (s * 1.035, y + 0.60, 0.605), U, tint=GREY)
        # Straps up to the tank at both sides of the white band, and the wheel that opens the valve at the bottom of the tank
        c = V(s * 1.15, y - 0.55, 0.84)
        m.tube([c + V(0, 0.09 * math.cos(t), 0.09 * math.sin(t)) for t in np.arange(8) * math.pi / 4], 0.009, U, 4, closed=True, tint=RED)
        m.cyl(c - V(0, 0.09, 0), c + V(0, 0.09, 0), 0.007, U, 5, caps=False, tint=RED)
        m.cyl((s * 1.00, y - 0.55, 0.84), (s * 1.16, y - 0.55, 0.84), 0.014, U, 6, tint=STEEL)
        m.box((s * 0.985, y - 0.58, 0.80), (s * 1.035, y - 0.52, 0.93), U, tint=GREY)


def grating(m, x0, x1, y0, y1, z, tint=ZINC, edge=True):
    """Strips of punched steel along X with gaps, in a frame. z is its top."""
    k = max(1, round((y1 - y0) / 0.10))
    for i in range(k):
        a = y0 + (y1 - y0) * (i + 0.25) / k
        m.box((x0, a, z - 0.018), (x1, a + 0.052, z), U, tint=tint, skip="-x+x-z")
    if edge:
        for x in (x0, x1 - 0.012):
            m.box((x, y0, z - 0.035), (x + 0.012, y1, z + 0.006), U, tint=tint)
        for y in (y0, y1 - 0.012):
            m.box((x0, y, z - 0.035), (x1, y + 0.012, z + 0.006), U, tint=tint)


def roof(m):
    """Walkway from the ladder at the front end to the platform round the manhole [2]. Nothing is higher than 4.28 m, as in the gauge G1."""
    z = 4.235
    grating(m, -0.31, 0.31, -6.42, -1.05, z)
    a, b = (-1.05, -0.48), (0.48, 1.90)
    for y0, y1 in (a, b):
        grating(m, -0.62, 0.62, y0, y1, z)
    for x0, x1 in ((-0.62, -0.36), (0.36, 0.62)):
        grating(m, x0, x1, -0.48, 0.48, z)
    for y, w in ((-6.1, 0.30), (-4.3, 0.30), (-3.4, 0.30), (-1.9, 0.30), (-1.0, 0.60), (-0.45, 0.60), (0.45, 0.60), (1.30, 0.60), (1.85, 0.60)):
        foot = AXIS + tank_x(AXIS + w) - 0.01
        m.box((-w, y - 0.02, 4.185), (w, y + 0.02, 4.205), U, tint=GREY)
        for s in (-1, 1):
            m.box((s * (w - 0.04), y - 0.02, foot), (s * w, y + 0.02, 4.20), U, tint=GREY)
    for s in (-1, 1):  # a low bar to hold on to along the edge
        rail(m, [(s * 0.60, -1.0, z), (s * 0.60, -1.0, 4.268), (s * 0.60, 1.85, 4.268), (s * 0.60, 1.85, z)], 0.010, ZINC, 0.03)
    # Manhole with its lid and clamps, and two valves for air
    m.lathe([(0.29, 0), (0.29, 0.07), (0.32, 0.07), (0.32, 0.095), (0.20, 0.115), (0, 0.120)], U, (0, 0, AXIS + R - 0.03), (0, 0, 1), 16, 40, tint=GREY)
    for i in range(6):
        t = math.pi * (i + 0.5) / 3
        c = V(0.325 * math.cos(t), 0.325 * math.sin(t), 4.16)
        m.cyl(c, c + V(0, 0, 0.09), 0.016, U, 5, tint=STEEL)
    for x, y in ((0.0, 0.62), (0.0, -0.75)):
        m.cyl((x, y, 4.14), (x, y, 4.208), 0.07, U, 10, tint=GREY)


def ladder(m):
    """At the front end, from the platform up to the walkway, with a bent handrail at each side."""
    # Its line, a little in front of the tank: (y, z)
    line = [(-7.13, 1.24), (-7.13, 3.05), (-6.90, 3.72), (-6.42, 4.215)]
    for s in (-1, 1):
        x = s * 0.20
        m.tube(ends.path([(x, y, z) for y, z in line], 0.25), 0.020, U, 6, tint=ZINC)
        rail(m, [(s * 0.29, -7.13, 1.95), (s * 0.29, -7.33, 2.05), (s * 0.29, -7.33, 3.10), (s * 0.29, -7.08, 3.88), (s * 0.29, -6.60, 4.262), (s * 0.29, -6.10, 4.262), (s * 0.29, -6.05, 4.23)], 0.014, ZINC, 0.16)
        m.box((min(s * 0.20, s * 0.30), -7.14, 1.94), (max(s * 0.20, s * 0.30), -7.12, 1.96), U, tint=ZINC)
        m.cyl((s * 0.29, -7.33, 3.02), (s * 0.20, -7.13, 3.02), 0.010, U, 5, tint=ZINC)
        for z, y, tip in ((2.15, -7.13, 0.09), (3.45, -6.99, 0.40)):  # holders on the tank
            m.cyl((x, y, z), (x, -HALF + tip, z), 0.016, U, 6, tint=ZINC)
    d = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(line, line[1:])])])
    for t in np.arange(0.28, d[-1] - 0.05, 0.285):
        y, z = (np.interp(t, d, [p[i] for p in line]) for i in (0, 1))
        m.box((-0.20, y - 0.02, z - 0.012), (0.20, y + 0.02, z + 0.012), U, tint=ZINC, skip="-x+x")


def platform(m):
    """The end at +Y: beam, platform with handrails, steps at the corners."""
    m.box((-1.30, BEAM - 0.10, 0.91), (1.30, BEAM, 1.21), U, tint=GREY)
    grating(m, -1.27, 1.27, 7.00, BEAM + 0.03, 1.245)
    for x in (-1.2, -0.45, 0.45, 1.2):
        m.box((x - 0.025, 6.98, 1.15), (x + 0.025, BEAM, 1.215), U, tint=GREY)
    y = BEAM - 0.03
    rail(m, [(-1.23, y, 1.21), (-1.23, y, 2.22), (1.23, y, 2.22), (1.23, y, 1.21)], 0.019, DARK, 0.12)
    m.cyl((-1.23, y, 1.74), (1.23, y, 1.74), 0.014, U, 6, caps=False, tint=DARK)
    for s in (-1, 1):
        m.cyl((s * 0.42, y, 1.21), (s * 0.42, y, 2.22), 0.016, U, 6, caps=False, tint=DARK)
        rail(m, [(s * 1.25, 7.02, 1.14), (s * 1.25, 7.02, 2.14), (s * 0.98, 7.02, 2.14), (s * 0.98, 7.02, 1.21)], 0.016, YELLOW, 0.10)
        # A second step above the one of ends.corner, both with a yellow edge
        m.box((s * 0.97, BEAM - 0.24, 0.72), (s * 1.30, BEAM - 0.02, 0.745), U, tint=ZINC)
        for z in (0.498, 0.718):
            m.box((s * 1.30, BEAM - 0.24, z), (s * 1.306, BEAM - 0.02, z + 0.029), U, tint=YELLOW)


def board(m, s):
    """The board with the writing. It stands at the left of each side as one looks at it [2]."""
    isl = "board_left" if s > 0 else "board_right"
    y0, y1 = sorted((-s * BOARD_Y[0], -s * BOARD_Y[1]))
    x = s * BOARD_X
    m.add([V(x, a, b) for a, b in ((y0, BOARD_Z[0]), (y1, BOARD_Z[0]), (y1, BOARD_Z[1]), (y0, BOARD_Z[1]))][::s], "paint", isl=isl)
    m.box((x - s * 0.014, y0, BOARD_Z[0]), (x, y1, BOARD_Z[1]), U, tint=GREY, skip="+x" if s > 0 else "-x")
    for y in (y0 + 0.35, y1 - 0.35):  # posts behind it, on brackets of the sill
        m.box((s * 1.365, y - 0.03, 0.96), (s * (BOARD_X - 0.014), y + 0.03, 1.90), U, tint=GREY)
        m.box((s * 1.30, y - 0.03, 0.96), (s * 1.365, y + 0.03, 1.12), U, tint=GREY)


def body(m):
    ends.both(m, lambda e: (ends.end(e, LENGTH), platform(e)))
    one = Mesh()
    saddle(one)
    m.extend(one)
    # Turned to the other end, left is right
    other = {"left": "right", "right": "left"}
    one.faces = [(*f[:3], f[3] and re.sub("left|right", lambda k: other[k[0]], f[3]), *f[4:]) for f in one.faces]
    m.extend(one, TURN)
    shell(m)
    middle(m)
    valves(m)
    brakes.equipment(m, LENGTH, y=BRAKE)
    roof(m)
    ladder(m)
    for s in (-1, 1):
        board(m, s)
        brakes.handwheel(m, s, s * 4.98, x=1.40, z=1.04)


def relief():
    """Welds of the tank, and the rivets along the upper edge of the saddles."""
    r = Relief(LAYOUT)
    seams = [-STRAIGHT + 0.03, -3.83, -1.91, 0.0, 1.91, 3.83, STRAIGHT - 0.03]
    for k, side in enumerate(("left", "right")):
        for y in seams:
            r.line(side, (y, AXIS - ARC), (y, AXIS + ARC), 0.012, 0.0022)
        for i, (a, b) in enumerate(zip(seams, seams[1:])):  # lengthwise, never in one line
            z = AXIS + (1.35 if (i + k) % 2 else 1.05)
            r.line(side, (a, z), (b, z), 0.010, 0.0018)
        low = AXIS - R * math.asin((AXIS - 1.56) / R)
        for s in (-1, 1):
            a, b = sorted((s * 3.3, s * 6.1))
            dots = lambda u, v, a=a, b=b: 0.006 * np.clip(1.4 - np.hypot((u - a) % 0.12 - 0.06, v - low - 0.045) / 0.011, 0, 1) * (u > a) * (u < b)
            r.field(side, dots)
            r.line(side, (a, low + 0.09), (b, low + 0.09), 0.008, -0.003)
    return r


MODELS = {"tank-wagon": body}
VEHICLES = ["tank-wagon", "tank-wagon-empty"]
from schemes import LIVERIES  # noqa: E402  needs the layout above
