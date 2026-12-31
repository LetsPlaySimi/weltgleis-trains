"""Bogie and wheelset. Shape and places from the drawing [2] and photos [3], see measures.py; what the frame hides is an estimate.

The origin is the pivot at the top of the rails.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.070, 0.072, 0.074), (0.060, 0.061, 0.062), (0.050, 0.051, 0.052)
DISC, STEEL, BOLT = (0.16, 0.135, 0.11, 0.7), (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
RIM = (0.17, 0.15, 0.13, 0.7)
ALU, BLACK = (0.35, 0.35, 0.34, 0.5), (0.012, 0.012, 0.012)
U = "underframe"


def wheelset(m):
    """Along X, with its origin in the middle."""
    r = WHEEL
    half = Mesh()
    # Heights are x. Tread, flange, the web, and the brake disc bolted to it
    prof = [(0.09, 0.66), (0.155, 0.66), (0.17, 0.70), (0.52, 0.71), (0.545, 0.685), (r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728), (r - 0.003, 0.815), (r - 0.012, 0.822), (0.585, 0.822)]
    half.lathe(prof[:5], U, (0, 0, 0), (1, 0, 0), 24, 30, tint=CAST)
    # Only where it runs on the rail is it bright.
    half.lathe(prof[4:8], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=RIM)
    half.lathe(prof[7:9], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=STEEL)
    half.lathe(prof[8:], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=RIM)
    half.lathe([(0.585, 0.822), (0.58, 0.806), (0.572, 0.806), (0.572, 0.832), (0.385, 0.832), (0.385, 0.80)], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=DISC)
    half.lathe([(0.385, 0.80), (0.20, 0.79), (0.17, 0.86), (0.09, 0.86)], U, (0, 0, 0), (1, 0, 0), 28, 30, tint=CAST)
    for i in range(18):
        a = 2 * math.pi * (i + 0.5) / 18
        c = V(0.832, 0.468 * math.cos(a), 0.468 * math.sin(a))
        half.add([c + V(0.002, 0.013 * math.cos(b), 0.013 * math.sin(b)) for b in np.arange(6) * math.pi / 3], U, tint=BLACK)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.0, 0, 0), (1.0, 0, 0), 0.09, U, 14, tint=CAST)
    # The large gear wheel of the hollow shaft drive
    m.cyl((0.42, 0, 0), (0.58, 0, 0), 0.36, U, 20, tint=CAST, bevel=0.02)


def ribbon(m, path, x0, x1, t, tint):
    """A plate that follows a line of (y, z), t thick towards the right of its way."""
    p = np.array(path, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    q = p + n * t
    f = lambda x, c: V(x, c[0], c[1])
    m.grid([[f(x0, a) for a in p], [f(x1, a) for a in p]], U, tint=tint)
    m.grid([[f(x0, a) for a in q], [f(x1, a) for a in q]], U, tint=tint, flip=True)
    for i in range(len(p) - 1):
        m.add([f(x1, p[i]), f(x1, q[i]), f(x1, q[i + 1]), f(x1, p[i + 1])][::-1], U, tint=tint)
        m.add([f(x0, p[i]), f(x0, q[i]), f(x0, q[i + 1]), f(x0, p[i + 1])], U, tint=tint)
    m.add([f(x0, p[0]), f(x1, p[0]), f(x1, q[0]), f(x0, q[0])][::-1], U, tint=tint)
    m.add([f(x0, p[-1]), f(x1, p[-1]), f(x1, q[-1]), f(x0, q[-1])], U, tint=tint)


def side_frame(m):
    """x > 0"""
    top = rounded([(0, 0.80), (0.37, 0.80), (0.46, 0.855), (0.66, 1.17), (0.84, 1.17), (2.16, 1.08)], [0, 0.12, 0.10, 0.10, 0.3, 0], 4)
    low = rounded([(2.16, 0.91), (0.94, 0.91), (0.76, 0.72), (0.66, 0.470), (0, 0.470)], [0, 0.16, 0.25, 0.12, 0], 5)
    half = top + low
    outline = [(-y, z) for y, z in half[::-1]][:-1] + half
    clean = [p for i, p in enumerate(outline) if math.dist(p, outline[i - 1]) > 1e-4]
    # Extruded towards +x: the plane is (y, z)
    m.prism(clean, U, (0.915, 0, 0), (0, 1, 0), (0, 0, 1), 0.26, tint=FRAME, smooth=30)
    whole = [(-y, z) for y, z in top[::-1]][:-1] + top
    ribbon(m, whole, 0.885, 1.21, 0.018, FRAME)
    lower = [(-y, z) for y, z in low]
    ribbon(m, low + lower[::-1][1:], 0.885, 1.21, 0.018, FRAME)


def helix(m, x, y, z, h, R, r, turns, seg=10):
    m.spring((x, y, z), h, R, r, turns, U, seg, 5, tint=COIL)


def axle_box(m, s):
    """x > 0, for the axle at y = s * 1.5. `s` is also the direction away from the pivot."""
    a, z = s * WHEELBASE / 2, WHEEL
    yy = lambda d: a + s * d  # d > 0: towards the end of the bogie
    m.box((0.97, a - 0.15, 0.50), (1.27, a + 0.15, 0.80), U, 0.03, tint=CAST)
    m.lathe([(0.165, 0), (0.165, 0.035), (0.155, 0.05), (0.0, 0.055)], U, (1.27, a, z), (1, 0, 0), 20, 30, tint=CAST)
    for i in range(6):
        b = 2 * math.pi * (i + 0.5) / 6
        m.lathe([(0.013, 0.045), (0.013, 0.062), (0.0, 0.062)], U, (1.27, a + 0.135 * math.cos(b), z + 0.135 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    # Two springs, with their plates, on the arms of the box
    for d in (-0.275, 0.275):
        y = yy(d)
        m.cyl((1.05, y, 0.70), (1.05, y, 0.735), 0.15, U, 18, tint=CAST, bevel=0.008)
        helix(m, 1.05, y, 0.735, 0.195, 0.115, 0.0235, 2.9)
        m.box((0.99, min(a, y), 0.60), (1.13, max(a, y), 0.70), U, 0.02, tint=CAST)
    # The arm outside is a strong casting that gets narrower
    m.prism([(yy(0.10), 0.47), (yy(0.24), 0.52), (yy(0.40), 0.68), (yy(0.40), 0.71), (yy(0.10), 0.71)], U, (1.10, 0, 0), (0, 1, 0), (0, 0, 1), 0.12, 0.008, tint=CAST)
    # The link that guides the wheelset, towards the pivot
    m.box((1.03, min(yy(-0.14), yy(-0.60)), 0.585), (1.17, max(yy(-0.14), yy(-0.60)), 0.655), U, 0.015, tint=CAST)
    for d in (-0.30, -0.60):
        m.cyl((1.10, yy(d), 0.555), (1.10, yy(d), 0.685), 0.062, U, 14, tint=CAST, bevel=0.01)
        m.cyl((1.10, yy(d), 0.54), (1.10, yy(d), 0.70), 0.022, U, 6, tint=BOLT)
    m.box((1.05, min(yy(-0.57), yy(-0.74)), 0.66), (1.19, max(yy(-0.57), yy(-0.74)), 0.70), U, 0.008, tint=FRAME)
    m.box((1.05, min(yy(-0.57), yy(-0.74)), 0.54), (1.19, max(yy(-0.57), yy(-0.74)), 0.58), U, 0.008, tint=FRAME)
    # The damper above the box
    for dy in (-0.075, 0.06):
        m.box((1.15, a + dy, 0.78), (1.26, a + dy + 0.018, 0.91), U, 0.004, tint=CAST)
    m.cyl((1.205, a - 0.085, 0.875), (1.205, a + 0.085, 0.875), 0.02, U, 8, tint=BOLT)
    m.cyl((1.205, a, 0.85), (1.205, a, 0.97), 0.043, U, 12, tint=CAST)
    m.cyl((1.205, a, 0.97), (1.205, a, 1.13), 0.054, U, 12, tint=CAST)
    m.box((1.19, a - 0.07, 1.10), (1.26, a + 0.07, 1.15), U, 0.008, tint=FRAME)
    # Cables of the box
    m.cable([(1.31, a + 0.10 * s, 0.56), (1.34, yy(0.20), 0.50), (1.30, yy(0.34), 0.52), (1.24, yy(0.45), 0.66), (1.22, yy(0.47), 0.84), (1.19, yy(0.46), 0.95)], 0.012, "rubber")
    m.cable([(1.31, a - 0.10 * s, 0.56), (1.35, yy(-0.26), 0.44), (1.33, yy(-0.40), 0.45), (1.27, yy(-0.52), 0.60), (1.24, yy(-0.55), 0.80), (1.20, yy(-0.62), 0.98)], 0.012, "rubber")
    # Brake: calipers with their cylinder at the end of the wheel
    m.box((0.86, min(yy(0.44), yy(0.74)), 0.52), (1.0, max(yy(0.44), yy(0.74)), 0.84), U, 0.035, tint=CAST)
    m.cyl((1.0, yy(0.66), 0.68), (1.09, yy(0.66), 0.68), 0.10, U, 14, tint=CAST, bevel=0.015)


def guard(m):
    """x > 0: in front of the wheel a strong post down to the rail, with the nozzle for sand. Only at the outer end of the bogie; at the inner end
    there is a pipe. [4]"""
    y = -(WHEELBASE / 2 + 0.71)
    m.box((0.925, y - 0.075, 0.24), (1.035, y + 0.075, 0.95), U, 0.012, tint=FRAME)
    m.box((0.70, y - 0.09, 0.915), (1.05, y + 0.09, 0.935), U, 0.004, tint=FRAME)
    m.cable([(0.78, y + 0.02, 0.50), (0.78, y + 0.09, 0.30), (0.77, y + 0.20, 0.15), (0.76, y + 0.30, 0.10)], 0.017, "rubber", 6, 6)
    m.cable([(1.10, 2.12, 1.00), (1.10, 2.10, 0.70), (1.07, 2.02, 0.48), (0.98, 1.84, 0.36), (0.90, 1.66, 0.30)], 0.055, U, 10, 8)


def flank(m):
    """Everything outside at x > 0. The other side is this one turned round."""
    side_frame(m)
    for s in (-1, 1):
        axle_box(m, s)
    # Two springs beside each other carry the body
    for x in (1.17, 0.87):
        m.cyl((x, 0, 0.80), (x, 0, 0.835), 0.165, U, 18, tint=CAST, bevel=0.01)
        helix(m, x, 0, 0.835, 0.46, 0.125, 0.027, 4.4, 11)
    m.box((0.98, -0.42, 0.79), (1.24, 0.42, 0.81), U, 0.004, tint=FRAME)
    # The damper against hunting, over the axle box towards the middle of the vehicle, and what holds it. Places from [4]
    a, b = V(1.36, 0.29, 0.73), V(1.36, 1.05, 0.73)
    d = unit(b - a)
    m.cyl(a + d * 0.12, a + d * 0.42, 0.062, U, 16, tint=CAST, bevel=0.008)
    m.cyl(a + d * 0.42, a + d * 0.72, 0.070, U, 18, tint=CAST, bevel=0.008)
    m.cyl(a + d * 0.70, b, 0.028, U, 10, tint=CAST)
    m.box((1.427, 0.80, 0.710), (1.432, 0.86, 0.750), U, tint=(0.40, 0.32, 0.12))
    m.box((1.325, 0.27, 0.690), (1.395, 0.42, 0.770), U, 0.012, tint=CAST)
    m.cyl(a - V(0, 0, 0.075), a + V(0, 0, 0.075), 0.036, U, 12, tint=CAST, bevel=0.006)
    m.cyl(a - V(0, 0, 0.10), a + V(0, 0, 0.10), 0.016, U, 6, tint=BOLT)
    arm = rounded([(1.03, 1.02), (1.03, 0.955), (1.13, 0.90), (1.22, 0.78), (1.27, 0.625), (1.42, 0.655), (1.47, 1.02)], [0, 0.02, 0.10, 0.10, 0.03, 0.03, 0], 4)
    m.prism(arm[::-1], U, (1.26, 0, 0), (0, 1, 0), (0, 0, 1), 0.07, 0.006, tint=FRAME)
    m.box((1.30, 1.03, 0.66), (1.40, 1.09, 0.80), U, 0.010, tint=CAST)
    # The front end hangs in a fork of the body, with the link of the roll bar below
    fork = rounded([(0.06, 1.02), (0.06, 0.82), (0.13, 0.76), (0.27, 0.79), (0.35, 0.90), (0.35, 1.02)], [0, 0.06, 0.03, 0.03, 0.05, 0], 4)
    for x in (1.24, 1.325):
        m.prism(fork[::-1], U, (x, 0, 0), (0, 1, 0), (0, 0, 1), 0.022, 0.0, tint=FRAME)
    m.cyl((1.29, 0.17, 0.80), (1.29, 0.17, 0.60), 0.026, U, 10, tint=CAST)
    for z in (0.79, 0.61):
        m.cyl((1.245, 0.17, z), (1.375, 0.17, z), 0.045, U, 12, tint=CAST, bevel=0.008)
        m.cyl((1.375, 0.17, z), (1.392, 0.17, z), 0.020, U, 6, tint=BOLT)
    # The stop that carries the bogie when the body is lifted, and the two arms that hold it
    m.box((1.08, -0.52, 0.600), (1.34, -0.10, 0.760), U, 0.015, tint=FRAME)
    m.box((1.335, -0.525, 0.585), (1.350, -0.385, 0.775), U, 0.0, tint=CAST)
    for y, z in ((-0.495, 0.62), (-0.495, 0.74), (-0.415, 0.62), (-0.415, 0.74)):
        m.lathe([(0.012, 0), (0.012, 0.010), (0, 0.010)], U, (1.350, y, z), (1, 0, 0), 6, tint=BOLT)
    m.prism([(-0.40, 0.75), (-0.22, 0.75), (-0.15, 1.02), (-0.32, 1.02)], U, (1.20, 0, 0), (0, 1, 0), (0, 0, 1), 0.12, 0.008, tint=FRAME)
    m.prism(rounded([(-0.12, 0.59), (0.00, 0.58), (0.05, 0.70), (0.10, 1.02), (-0.10, 1.02), (-0.12, 0.78)], [0.01, 0.03, 0.05, 0, 0, 0.02], 3), U, (1.17, 0, 0), (0, 1, 0), (0, 0, 1), 0.13, 0.0, tint=FRAME)
    # Cable along the frame
    m.cable([(1.19, -0.90, 1.08), (1.215, -0.80, 0.95), (1.215, -0.66, 0.70), (1.215, -0.55, 0.52), (1.215, -0.44, 0.47)], 0.011, "rubber")
    m.cable([(1.19, 0.30, 0.95), (1.24, 0.40, 0.90), (1.24, 0.55, 0.93), (1.19, 0.66, 1.02)], 0.014, "rubber")


def magnet(m):
    """Of the train protection, only on the right: a light casting with ribs just above the rail [3]"""
    c = (0.27, 0.27, 0.265)
    m.box((-1.18, -0.40, 0.135), (-0.98, 0.34, 0.215), U, 0.012, tint=c)
    m.box((-1.16, -0.22, 0.215), (-1.00, 0.20, 0.300), U, 0.015, tint=c)
    for y in (-0.33, -0.27, 0.25, 0.30):
        m.box((-1.175, y - 0.008, 0.215), (-0.985, y + 0.008, 0.262), U, tint=c)
    for y in (-0.16, 0.0, 0.14):
        m.box((-1.172, y - 0.010, 0.215), (-0.99, y + 0.010, 0.308), U, tint=c)
    for y in (-0.14, 0.12):
        m.box((-1.12, y - 0.05, 0.30), (-1.04, y + 0.05, 0.42), U, tint=FRAME)
    m.cable([(-1.12, 0.22, 0.27), (-1.18, 0.33, 0.33), (-1.20, 0.44, 0.50), (-1.19, 0.47, 0.72)], 0.014, "rubber")


def frame(m):
    flank(m)
    m.extend(m_copy(m), TURN)
    a = Mesh()
    guard(a)
    m.extend(a)
    m.extend(a, MIRROR_X)
    magnet(m)
    # Between the sides
    m.box((-0.92, -0.42, 0.44), (0.92, 0.42, 0.79), U, 0.03, tint=FRAME)
    m.box((-0.90, -0.52, 0.79), (0.90, 0.52, 1.20), U, 0.0, tint=FRAME)
    for s in (-1, 1):
        m.box((-1.21, s * 2.05, 0.925), (1.21, s * 2.16, 1.07), U, 0.01, tint=FRAME)
        # Motor and gearbox
        m.cyl((-0.56, s * 0.66, 0.66), (0.40, s * 0.66, 0.66), 0.33, U, 16, tint=CAST, bevel=0.04)
        m.box((-0.50, s * 0.48, 0.36), (0.34, s * 0.84, 0.60), U, 0.05, tint=CAST)
        m.box((0.40, min(s * 0.50, s * 1.42), 0.42), (0.60, max(s * 0.50, s * 1.42), 0.86), U, 0.08, tint=CAST)


def m_copy(m):
    c = Mesh()
    c.faces = list(m.faces)
    return c
