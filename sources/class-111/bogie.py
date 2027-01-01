"""Bogie and wheelset. Shape and places from the photo [3], see measures.py; what the frame hides is an estimate.

The origin is the pivot at the top of the rails.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.070, 0.072, 0.074), (0.060, 0.061, 0.062), (0.050, 0.051, 0.052)
STEEL, BOLT = (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
RIM = (0.17, 0.15, 0.13, 0.7)
ALU, BLACK = (0.35, 0.35, 0.34, 0.5), (0.012, 0.012, 0.012)
U = "underframe"
A = WHEELBASE / 2


def wheelset(m):
    """Along X, with its origin in the middle. Solid wheels, braked by blocks on their tread, so that it is bright."""
    r = WHEEL
    half = Mesh()
    half.lathe([(0.10, 0.655), (0.150, 0.655), (0.170, 0.70), (0.47, 0.735), (0.530, 0.685), (r + 0.026, 0.688)], U, (0, 0, 0), (1, 0, 0), 28, 30, tint=CAST)
    half.lathe([(r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728)], U, (0, 0, 0), (1, 0, 0), 52, 30, tint=RIM)
    half.lathe([(r, 0.728), (r - 0.003, 0.815)], U, (0, 0, 0), (1, 0, 0), 52, 30, tint=STEEL)
    half.lathe([(r - 0.003, 0.815), (r - 0.012, 0.822), (0.545, 0.822), (0.520, 0.79), (0.19, 0.775), (0.170, 0.85), (0.09, 0.85)], U, (0, 0, 0), (1, 0, 0), 40, 30, tint=RIM)
    # Bolts of the tyre
    for i in range(12):
        t = 2 * math.pi * i / 12
        half.lathe([(0.013, 0), (0.013, 0.010), (0, 0.010)], U, (0.805, 0.50 * math.cos(t), 0.50 * math.sin(t)), (1, 0, 0), 6, tint=CAST)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.05, 0, 0), (1.05, 0, 0), 0.095, U, 14, tint=CAST)
    # The large gear on one side
    m.cyl((0.42, 0, 0), (0.56, 0, 0), 0.43, U, 24, tint=CAST, bevel=0.01)


def side_frame(m):
    """x > 0: a welded box that is low in the middle and goes over the axles in an arch [3]"""
    half = [(0.0, 0.66), (0.66, 0.66), (0.90, 0.46), (1.06, 0.46), (1.20, 0.70), (1.38, 0.86), (2.02, 0.86), (2.16, 0.74), (2.30, 0.56), (2.44, 0.56), (2.46, 0.92), (2.34, 1.02), (1.10, 1.02), (0.62, 0.86), (0.0, 0.86)]
    line = half[:-1] + [half[-1]] + [(-y, z) for y, z in half[-2:0:-1]]
    line = [p for i, p in enumerate(line) if i == 0 or math.dist(p, line[i - 1]) > 1e-4]
    r = [0.0 if abs(p[0]) < 0.01 else 0.05 for p in line]
    m.prism(rounded(line, r, 2), U, (0.975, 0, 0), (0, 1, 0), (0, 0, 1), 0.190, tint=FRAME, smooth=30)


def axle_box(m, s):
    """The round box between its two springs, on a cradle that carries them"""
    a, z = s * A, WHEEL
    m.lathe([(0.205, -0.20), (0.205, 0.0), (0.195, 0.018), (0.150, 0.026), (0.150, 0.045), (0.140, 0.055), (0.0, 0.060)], U, (1.205, a, z), (1, 0, 0), 26, 35, tint=CAST)
    for i in range(8):
        b = 2 * math.pi * (i + 0.5) / 8
        m.lathe([(0.013, 0.016), (0.013, 0.034), (0.0, 0.034)], U, (1.205, a + 0.172 * math.cos(b), z + 0.172 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    # The end of the axle with the cable for the slide protection, or the contact for the return current
    m.box((1.255, a - 0.060, z - 0.085), (1.315, a + 0.060, z + 0.030), U, 0.012, tint=CAST)
    cradle = [(a - 0.44, 0.285), (a - 0.20, 0.185), (a + 0.20, 0.185), (a + 0.44, 0.285), (a + 0.44, 0.325), (a + 0.19, 0.325), (a + 0.16, 0.52), (a - 0.16, 0.52), (a - 0.19, 0.325), (a - 0.44, 0.325)]
    m.prism(cradle, U, (1.03, 0, 0), (0, 1, 0), (0, 0, 1), 0.165, tint=CAST)
    for d in (-1, 1):
        y = a + d * 0.325
        m.cyl((1.11, y, 0.325), (1.11, y, 0.345), 0.110, U, 16, tint=CAST)
        m.spring((1.11, y, 0.340), 0.475, 0.084, 0.0205, 6.0, U, 11, 6, tint=COIL)
        m.cyl((1.11, y, 0.345), (1.11, y, 0.82), 0.045, U, 10, tint=COIL)
        m.cyl((1.11, y, 0.805), (1.11, y, 0.870), 0.108, U, 16, tint=CAST)
    # The links that lead the box: one above, one below on the other side
    for d, h in ((1, 0.80), (-1, 0.235)):
        y0, y1 = a + d * 0.06, a + d * (0.64 if d * s < 0 or h > 0.5 else 0.60)
        m.cyl((1.225, y0, h - 0.01), (1.225, y1, h + 0.015), 0.026, U, 8, tint=CAST)
        for y in (y0, y1):
            m.cyl((1.195, y, h), (1.262, y, h), 0.046, U, 12, tint=CAST)
    m.cable([(1.31, a, 0.56), (1.33, a - s * 0.10, 0.42), (1.29, a - s * 0.20, 0.50), (1.26, a - s * 0.24, 0.78), (1.20, a - s * 0.20, 1.00)], 0.012, "rubber")
    # Blocks of the brake on both sides of the wheel, with their hangers
    for d in (-1, 1):
        arc = [(a + d * r * math.cos(b), z + r * math.sin(b)) for r, bs in ((0.630, np.linspace(-0.36, 0.30, 7)), (0.690, np.linspace(0.30, -0.36, 7))) for b in bs]
        arc = arc if d > 0 else arc[::-1]
        m.prism(arc, U, (0.70, 0, 0), (0, 1, 0), (0, 0, 1), 0.085, tint=(0.11, 0.075, 0.055))
        m.box((0.715, a + d * 0.715 - 0.02, 0.42), (0.770, a + d * 0.715 + 0.02, 1.02), U, 0.0, tint=CAST)
        m.box((0.60, a + d * 0.700 - 0.03, 0.40), (0.88, a + d * 0.700 + 0.03, 0.46), U, 0.0, tint=CAST)


def sand(m, s):
    """x > 0: a box for sand at the end of the frame, with its lid and the pipe to the rail [3]"""
    y = s * 2.36
    m.box((1.17, y - 0.165, 0.585), (1.42, y + 0.165, 0.880), U, 0.018, tint=CAST)
    m.box((1.18, y - 0.15, 0.878), (1.41, y + 0.15, 0.925), U, 0.012, tint=CAST)
    m.tube([(1.425, y - 0.05, 0.84), (1.445, y - 0.05, 0.86), (1.445, y + 0.05, 0.86), (1.425, y + 0.05, 0.84)], 0.007, U, 6, tint=DULL)
    m.add([V(1.4225, y - 0.02, 0.70), V(1.4225, y + 0.05, 0.70), V(1.4225, y + 0.05, 0.77), V(1.4225, y - 0.02, 0.77)], U, tint=(0.34, 0.10, 0.05))
    m.cable([(1.28, y, 0.60), (1.22, y + s * 0.01, 0.42), (1.00, y - s * 0.02, 0.26), (0.79, y - s * 0.06, 0.11)], 0.020, "rubber", 6, 8)
    m.box((1.00, y - 0.05, 0.28), (1.06, y + 0.05, 0.60), U, 0.0, tint=FRAME)


DULL = (0.16, 0.16, 0.155)


def magnet(m):
    """Of the train protection, only on the right, just above the rail"""
    c = (0.07, 0.068, 0.062)
    m.box((-1.24, -0.36, 0.135), (-1.04, 0.36, 0.215), U, 0.012, tint=c)
    m.box((-1.22, -0.20, 0.215), (-1.06, 0.20, 0.290), U, 0.015, tint=c)
    for y in (-0.30, 0.30):
        m.box((-1.16, y - 0.02, 0.21), (-1.10, y + 0.02, 0.46), U, 0.0, tint=c)


def flank(m):
    side_frame(m)
    # The trough in the middle that carries the body on two large springs [3]
    for s in (-1, 1):
        axle_box(m, s)
        sand(m, s)
        y = s * 0.250
        trough = [(y - 0.20, 0.66), (y - 0.17, 0.455), (y - 0.06, 0.425), (y + 0.06, 0.425), (y + 0.17, 0.455), (y + 0.20, 0.66)]
        m.prism(trough, U, (1.10, 0, 0), (0, 1, 0), (0, 0, 1), 0.32, 0.0, tint=FRAME, smooth=50)
        m.cyl((1.26, y, 0.655), (1.26, y, 0.680), 0.155, U, 20, tint=CAST)
        m.spring((1.26, y, 0.680), 0.400, 0.112, 0.0240, 5.4, U, 13, 7, tint=COIL)
        m.cyl((1.26, y, 1.075), (1.26, y, BOTTOM + 0.045), 0.150, U, 20, tint=CAST)
        m.cyl((1.26, y, 0.67), (1.26, y, 1.08), 0.06, U, 12, tint=COIL)
        # Dampers beside them, each with a light label
        y = s * 0.520
        m.cyl((1.335, y, 0.56), (1.335, y, 0.80), 0.032, U, 12, tint=CAST)
        m.cyl((1.335, y, 0.77), (1.335, y, 1.02), 0.046, U, 14, tint=CAST, bevel=0.007)
        for h in (0.545, 1.060):
            m.cyl((1.285, y, h), (1.385, y, h), 0.040, U, 12, tint=CAST)
        m.add([V(1.3835, y - 0.014, 0.88), V(1.3835, y + 0.014, 0.88), V(1.3835, y + 0.014, 0.935), V(1.3835, y - 0.014, 0.935)], U, tint=(0.5, 0.5, 0.48))
        m.box((1.16, y - 0.05, 0.50), (1.30, y + 0.05, 0.60), U, 0.0, tint=FRAME)
        m.box((1.16, y - 0.05, 1.03), (1.30, y + 0.05, BOTTOM + 0.04), U, 0.0, tint=FRAME)
        # Cables and pipes that hang between body and bogie
        m.cable([(1.30, s * 0.86, 1.08), (1.40, s * 0.95, 0.84), (1.36, s * 0.84, 0.60), (1.24, s * 0.66, 0.56)], 0.024, "rubber", 6, 9)
        m.box((1.22, s * 0.82 - 0.14, 0.93), (1.40, s * 0.82 + 0.14, 1.08), U, 0.010, tint=CAST)
        m.tube([(1.19, s * 0.95, 0.98), (1.19, s * 1.15, 1.045), (1.19, s * 2.20, 1.045), (1.19, s * 2.42, 0.96)], 0.014, U, 7, tint=DULL)
    for z in (0.500, 0.625):
        m.box((1.30, -0.12, z - 0.012), (1.40, 0.12, z + 0.012), U, 0.0, tint=FRAME)
    m.box((1.12, -0.085, 0.66), (1.30, 0.085, 1.06), U, 0.0, tint=FRAME)


def frame(m):
    flank(m)
    c = Mesh()
    c.faces = list(m.faces)
    m.extend(c, TURN)
    magnet(m)
    m.box((-0.99, -0.36, 0.40), (0.99, 0.36, 0.84), U, 0.03, tint=FRAME)
    m.box((-0.80, -0.60, 0.84), (0.80, 0.60, 1.10), U, 0.0, tint=BLACK)
    for s in (-1, 1):
        m.box((-1.0, s * 2.44 - 0.05, 0.70), (1.0, s * 2.44 + 0.05, 0.92), U, 0.0, tint=FRAME)
        # The motors, which hang on the axles
        m.cyl((-0.50, s * 1.02, 0.66), (0.40, s * 1.02, 0.66), 0.46, U, 20, tint=CAST, bevel=0.03)
        m.box((-0.46, s * 1.02 - 0.34, 0.95), (0.36, s * 1.02 + 0.34, 1.10), U, 0.0, tint=DULL)
        # Guards in front of the wheels
        m.box((s * 0.76 - 0.06, -2.52, 0.13), (s * 0.76 + 0.06, -2.49, 0.72), U, 0.0, tint=FRAME)
        m.box((s * 0.76 - 0.06, 2.49, 0.13), (s * 0.76 + 0.06, 2.52, 0.72), U, 0.0, tint=FRAME)
