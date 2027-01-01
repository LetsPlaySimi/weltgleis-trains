"""Bogie and wheelset. Shape and places from the photo [3], see measures.py; what the frame hides is an estimate.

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
    """Along X, with its origin in the middle. Solid wheels, braked by blocks on their tread, so that it is bright."""
    r = WHEEL
    half = Mesh()
    half.lathe([(0.10, 0.655), (0.145, 0.655), (0.155, 0.70), (0.38, 0.735), (0.415, 0.685), (r + 0.026, 0.688)], U, (0, 0, 0), (1, 0, 0), 24, 30, tint=CAST)
    half.lathe([(r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728)], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=RIM)
    half.lathe([(r, 0.728), (r - 0.003, 0.815)], U, (0, 0, 0), (1, 0, 0), 48, 30, tint=STEEL)
    half.lathe([(r - 0.003, 0.815), (r - 0.012, 0.822), (0.425, 0.822), (0.40, 0.79), (0.155, 0.775), (0.145, 0.85), (0.09, 0.85)], U, (0, 0, 0), (1, 0, 0), 36, 30, tint=RIM)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.16, 0, 0), (1.16, 0, 0), 0.085, U, 14, tint=CAST)


def profile(m, pts, x0, t, tint, radii=0.0):
    """A plate that stands along the vehicle: a shape of (y, z), t thick towards +x from x0."""
    m.prism(rounded(pts, radii, 3) if np.any(radii) else pts, U, (x0, 0, 0), (0, 1, 0), (0, 0, 1), t, 0.0, tint=tint, smooth=30)


def side_frame(m):
    """x > 0: a welded beam, low in the middle for the large springs and arched over the axles [3]"""
    half = [(0.0, 0.33), (1.05, 0.33), (1.20, 0.27), (2.02, 0.27), (2.12, 0.45), (2.12, 0.93), (2.02, 1.00), (0.98, 1.00), (0.80, 0.86), (0.72, 0.54), (0.0, 0.54)]
    line = half[:-1] + [half[-1]] + [(-y, z) for y, z in half[-2:0:-1]]
    line = [p for i, p in enumerate(line) if i == 0 or math.dist(p, line[i - 1]) > 1e-4]
    r = [0.0 if abs(p[0]) < 0.01 else 0.07 for p in line]
    holes = [circle(s * y, 0.72, 0.075, 14) for s in (-1, 1) for y in (0.92,)]
    m.prism(rounded(line, r, 3), U, (0.985, 0, 0), (0, 1, 0), (0, 0, 1), 0.025, holes=holes, tint=FRAME, smooth=30)
    m.prism(rounded(line, r, 3), U, (1.185, 0, 0), (0, 1, 0), (0, 0, 1), 0.025, holes=holes, tint=FRAME, smooth=30)
    # The flanges between and beside the two plates
    m.box((0.96, -0.74, 0.53), (1.25, 0.74, 0.555), U, 0.0, tint=FRAME)
    m.box((0.96, -1.10, 0.315), (1.25, 1.10, 0.340), U, 0.0, tint=FRAME)
    for s in (-1, 1):
        m.box((0.96, min(s * 0.98, s * 2.06), 0.985), (1.25, max(s * 0.98, s * 2.06), 1.005), U, 0.0, tint=FRAME)
        m.box((0.96, min(s * 1.16, s * 2.05), 0.262), (1.25, max(s * 1.16, s * 2.05), 0.280), U, 0.0, tint=FRAME)
        m.box((0.985, s * 2.11 - 0.01, 0.45), (1.21, s * 2.11 + 0.01, 0.93), U, 0.0, tint=FRAME)
        q = [(s * 0.735, 0.555), (s * 0.80, 0.86)]
        p = [V(0.96, q[0][0], q[0][1]), V(1.25, q[0][0], q[0][1]), V(1.25, q[1][0], q[1][1]), V(0.96, q[1][0], q[1][1])]
        m.add(p, U, tint=FRAME)
        m.add([a + V(0, s * 0.01, 0) for a in p[::-1]], U, tint=FRAME)


def axle_box(m, s):
    a, z = s * WHEELBASE / 2, WHEEL
    m.box((1.16, a - 0.17, 0.32), (1.285, a + 0.17, 0.68), U, 0.03, tint=CAST)
    m.lathe([(0.145, 0), (0.145, 0.05), (0.132, 0.07), (0.07, 0.078), (0.07, 0.10), (0.0, 0.105)], U, (1.285, a, z), (1, 0, 0), 22, 35, tint=CAST)
    for i in range(8):
        b = 2 * math.pi * (i + 0.5) / 8
        m.lathe([(0.012, 0.060), (0.012, 0.078), (0.0, 0.078)], U, (1.285, a + 0.110 * math.cos(b), z + 0.110 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    # Packs of rubber springs lean against the box on both sides
    for d in (-1, 1):
        for i in range(6):
            y = a + d * (0.185 + 0.024 * i)
            p = [(y - 0.008, 0.34), (y + 0.008, 0.34), (y + 0.008 + d * 0.045, 0.70), (y - 0.008 + d * 0.045, 0.70)]
            m.prism(p if p else p, "rubber" if i % 2 else U, (1.06, 0, 0), (0, 1, 0), (0, 0, 1), 0.19 if i % 2 else 0.205, tint=CAST)
    # The damper above it
    m.box((1.215, a - 0.05, 0.66), (1.30, a + 0.05, 0.76), U, 0.008, tint=CAST)
    m.cyl((1.27, a, 0.72), (1.27, a, 0.90), 0.036, U, 12, tint=CAST)
    m.cyl((1.27, a, 0.89), (1.27, a, 1.09), 0.050, U, 14, tint=CAST, bevel=0.007)
    m.add([V(1.3215, a - 0.018, 0.94), V(1.3215, a + 0.018, 0.94), V(1.3215, a + 0.018, 0.98), V(1.3215, a - 0.018, 0.98)], U, tint=(0.5, 0.5, 0.48))
    m.box((1.20, a - 0.06, 1.06), (1.32, a + 0.06, 1.10), U, 0.0, tint=FRAME)
    # Cable of the box
    m.cable([(1.39, a, 0.50), (1.40, a - s * 0.14, 0.40), (1.34, a - s * 0.34, 0.37), (1.28, a - s * 0.52, 0.50), (1.25, a - s * 0.58, 0.80), (1.23, a - s * 0.56, 1.02)], 0.012, "rubber")
    # Blocks of the brake on both sides of the wheel, with their hangers
    for d in (-1, 1):
        arc = [(a + d * r * math.cos(b), z + r * math.sin(b)) for r, bs in ((0.505, np.linspace(-0.42, 0.36, 7)), (0.560, np.linspace(0.36, -0.42, 7))) for b in bs]
        arc = arc if d > 0 else arc[::-1]
        m.prism(arc, U, (0.70, 0, 0), (0, 1, 0), (0, 0, 1), 0.085, tint=(0.11, 0.075, 0.055))
        m.box((0.72, a + d * 0.585 - 0.02, 0.38), (0.765, a + d * 0.585 + 0.02, 1.00), U, 0.0, tint=CAST)
    m.box((0.66, a + s * 0.57, 0.33), (0.82, a + s * 0.62, 0.38), U, 0.0, tint=CAST)


def sand(m, s):
    """x > 0: the large boxes for sand at the ends of the frame, with their lids [3]"""
    y = s * 1.865
    line = rounded([(y - s * 0.235, 0.66), (y + s * 0.17, 0.58), (y + s * 0.265, 0.72), (y + s * 0.235, 1.07), (y - s * 0.235, 1.07)], 0.03, 2)
    m.prism(line, U, (1.20, 0, 0), (0, 1, 0), (0, 0, 1), 0.22, 0.010, tint=(0.050, 0.051, 0.053))
    m.box((1.418, y - 0.17, 0.985), (1.428, y + 0.15, 1.045), U, tint=CAST)
    m.tube([(1.425, y - 0.055, 0.985), (1.445, y - 0.055, 0.965), (1.445, y + 0.055, 0.965), (1.425, y + 0.055, 0.985)], 0.007, U, 6, tint=(0.45, 0.02, 0.02))
    m.box((1.419, y - 0.12, 0.84), (1.4225, y - 0.07, 0.89), U, tint=(0.5, 0.5, 0.46))
    m.cable([(1.30, y + s * 0.02, 0.62), (1.22, y + s * 0.02, 0.42), (1.0, y + s * 0.05, 0.28), (0.78, y - s * 0.02, 0.12)], 0.020, "rubber", 6, 8)


def magnet(m):
    """Of the train protection, only on the right, just above the rail"""
    c = (0.07, 0.068, 0.062)
    m.box((-1.18, 0.40, 0.135), (-0.98, 1.08, 0.215), U, 0.012, tint=c)
    m.box((-1.16, 0.56, 0.215), (-1.00, 0.92, 0.290), U, 0.015, tint=c)


def flank(m):
    side_frame(m)
    for s in (-1, 1):
        axle_box(m, s)
        sand(m, s)
        # The large springs that carry the body
        y = s * 0.285
        m.cyl((1.10, y, 0.555), (1.10, y, 0.60), 0.175, U, 20, tint=CAST, bevel=0.01)
        m.spring((1.10, y, 0.60), 0.485, 0.135, 0.0285, 5.2, U, 12, 6, tint=COIL)
        m.cyl((1.10, y, 1.085), (1.10, y, 1.13), 0.175, U, 20, tint=CAST, bevel=0.01)
        m.cyl((1.10, y, 0.60), (1.10, y, 1.09), 0.07, U, 12, tint=COIL)
        m.box((1.19, s * 0.535 - 0.014, 0.555), (1.27, s * 0.535 + 0.014, 0.93), U, 0.0, tint=FRAME)
    # Between them the damper and what it hangs on
    m.cyl((1.20, 0, 0.60), (1.20, 0, 0.82), 0.034, U, 12, tint=CAST)
    m.cyl((1.20, 0, 0.80), (1.20, 0, 1.06), 0.048, U, 14, tint=CAST, bevel=0.007)
    m.box((1.16, -0.07, 0.55), (1.28, 0.07, 0.62), U, 0.008, tint=CAST)
    m.box((0.98, -0.52, 1.12), (1.28, 0.52, 1.15), U, 0.0, tint=FRAME)


def frame(m):
    flank(m)
    m.extend(m_copy(m), TURN)
    magnet(m)
    m.box((-0.99, -0.34, 0.34), (0.99, 0.34, 0.62), U, 0.03, tint=FRAME)
    for s in (-1, 1):
        m.box((-1.0, s * 2.06 - 0.05, 0.70), (1.0, s * 2.06 + 0.05, 0.93), U, 0.0, tint=FRAME)
        # Gearboxes on the axles and the shaft between them
        m.box((-0.34, s * 1.4 - 0.27, 0.22), (0.34, s * 1.4 + 0.27, 0.80), U, 0.07, tint=CAST)
    m.cyl((0, -1.2, 0.56), (0, 1.2, 0.56), 0.075, U, 14, tint=CAST)
    # Guards in front of the wheels
    for s in (-1, 1):
        m.box((s * 0.76 - 0.05, -2.14, 0.14), (s * 0.76 + 0.05, -2.11, 0.80), U, 0.0, tint=FRAME)


def m_copy(m):
    c = Mesh()
    c.faces = list(m.faces)
    return c
