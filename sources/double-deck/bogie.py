"""Bogie of the type Görlitz VIII, with disc brakes and magnetic brakes on the rails. Its places are from the drawing [2] and from photos;
sizes that no source gives are estimates. The origin is the pivot at the top of the rails. Lighter than that of a locomotive, because a
train has many of them.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.070, 0.072, 0.074), (0.060, 0.061, 0.062), (0.045, 0.046, 0.047)
DISC, STEEL, BOLT = (0.16, 0.135, 0.11, 0.7), (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
RIM, BLACK, WHITE = (0.17, 0.15, 0.13, 0.7), (0.012, 0.012, 0.012), (0.5, 0.5, 0.47)
U = "underframe"
MID = 1.0  # x of the middle of the frame beside the wheels


def wheelset(m):
    """Along X, with its origin in the middle: two wheels and two brake discs on the axle."""
    r = WHEEL
    half = Mesh()
    half.lathe([(0.085, 0.655), (0.13, 0.655), (0.16, 0.70), (0.375, 0.705), (0.395, 0.683)], U, (0, 0, 0), (1, 0, 0), 20, 30, tint=CAST)
    half.lathe([(0.395, 0.683), (r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728)], U, (0, 0, 0), (1, 0, 0), 32, 30, tint=RIM)
    half.lathe([(r, 0.728), (r - 0.003, 0.815)], U, (0, 0, 0), (1, 0, 0), 32, 30, tint=STEEL)
    half.lathe([(r - 0.003, 0.815), (r - 0.012, 0.822), (0.40, 0.822), (0.385, 0.795)], U, (0, 0, 0), (1, 0, 0), 32, 30, tint=RIM)
    half.lathe([(0.385, 0.795), (0.18, 0.775), (0.15, 0.845), (0.085, 0.845)], U, (0, 0, 0), (1, 0, 0), 20, 30, tint=CAST)
    half.lathe([(0.17, 0.30), (0.305, 0.30), (0.305, 0.41), (0.17, 0.41)], U, (0, 0, 0), (1, 0, 0), 24, 30, tint=DISC)
    half.lathe([(0.12, 0.27), (0.17, 0.30)], U, (0, 0, 0), (1, 0, 0), 16, tint=CAST)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.05, 0, 0), (1.05, 0, 0), 0.080, U, 12, tint=CAST)


def side_frame(m):
    """x > 0: high above the axles, low in the middle where the air spring stands."""
    top = [(0, 0.60), (0.36, 0.60), (0.62, 0.875), (1.56, 0.875), (1.62, 0.84)]
    low = [(1.62, 0.72), (0.92, 0.70), (0.74, 0.66), (0.50, 0.40), (0, 0.40)]
    half = rounded(top + low, [0, 0.10, 0.12, 0.05, 0.03, 0.03, 0.10, 0.10, 0.10, 0], 3)
    line = [(-y, z) for y, z in half[::-1]][1:-1] + half
    line = [q for i, q in enumerate(line) if math.dist(q, line[i - 1]) > 1e-4]
    m.prism(line, U, (MID - 0.09, 0, 0), (0, 1, 0), (0, 0, 1), 0.18, tint=FRAME, smooth=30)
    # The flanges stand out a little.
    for z0, z1 in ((0.862, 0.880), (0.70, 0.716)):
        for s in (-1, 1):
            a, b = sorted((s * 0.80, s * 1.58))
            m.box((MID - 0.11, a, z0), (MID + 0.11, b, z1), U, tint=FRAME)


def axle_box(m, s):
    """x > 0, for the axle at y = s * 1.25. `s` is also the direction away from the pivot."""
    a, z = s * WHEELBASE / 2, WHEEL
    yy = lambda d: a + s * d
    x0, x1 = 0.93, 1.14
    # Box with its arm, which is held at the frame towards the middle and carries the spring at its other end
    arm = [(-0.52, 0.55), (-0.40, 0.60), (-0.15, 0.62), (0.13, 0.60), (0.20, 0.42), (0.42, 0.40), (0.42, 0.345), (0.10, 0.31), (-0.12, 0.32), (-0.40, 0.44), (-0.52, 0.47)]
    m.prism([(yy(d), q) for d, q in arm], U, (x0, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0, 0.012, tint=CAST)
    m.lathe([(0.150, 0), (0.150, 0.05), (0.135, 0.075), (0.120, 0.075), (0.115, 0.10), (0, 0.105)], U, (x1, a, z), (1, 0, 0), 16, 30, tint=CAST)
    for i in range(6):
        b = 2 * math.pi * (i + 0.5) / 6
        m.lathe([(0.013, 0.07), (0.013, 0.088), (0, 0.088)], U, (x1, a + 0.128 * math.cos(b), z + 0.128 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    m.cyl((x0 - 0.03, yy(-0.47), 0.51), (x1 + 0.03, yy(-0.47), 0.51), 0.060, U, 12, tint=CAST)
    m.box((x0 - 0.04, *sorted((yy(-0.56), yy(-0.38)))[:1], 0.51), (x0 - 0.01, sorted((yy(-0.56), yy(-0.38)))[1], 0.72), U, tint=FRAME)
    m.box((x1 + 0.01, *sorted((yy(-0.56), yy(-0.38)))[:1], 0.51), (x1 + 0.035, sorted((yy(-0.56), yy(-0.38)))[1], 0.72), U, tint=FRAME)
    # Spring between the arm and the frame
    y = yy(0.31)
    m.cyl((1.035, y, 0.39), (1.035, y, 0.425), 0.118, U, 14, tint=CAST)
    m.spring((1.035, y, 0.425), 0.29, 0.090, 0.021, 3.6, U, 10, 5, tint=COIL)
    m.cyl((1.035, y, 0.695), (1.035, y, 0.725), 0.118, U, 14, tint=CAST)
    # Upright damper beside it
    y = yy(0.135)
    m.box((1.09, y - 0.045, 0.815), (1.24, y + 0.045, 0.850), U, 0.007, tint=FRAME)
    m.cyl((1.20, y, 0.60), (1.20, y, 0.83), 0.040, U, 10, tint=CAST)
    m.cyl((1.20, y, 0.39), (1.20, y, 0.60), 0.031, U, 10, tint=CAST)
    m.box((1.13, y - 0.04, 0.345), (1.24, y + 0.04, 0.385), U, 0.007, tint=CAST)
    m.box((1.238, y - 0.018, 0.65), (1.243, y + 0.018, 0.74), U, tint=WHITE)
    # Cables hanging to the box
    m.cable([(1.23, a - 0.06 * s, 0.40), (1.27, yy(-0.20), 0.27), (1.24, yy(-0.33), 0.40), (1.14, yy(-0.38), 0.70)], 0.010, "rubber", 5, 7)
    # Brake calipers in front of the discs, and the guard before the wheel
    m.box((0.24, *sorted((yy(-0.62), yy(-0.30)))[:1], 0.42), (0.47, sorted((yy(-0.62), yy(-0.30)))[1], 0.62), U, 0.03, tint=CAST)
    m.box((0.70, *sorted((yy(0.50), yy(0.52)))[:1], 0.10), (0.83, sorted((yy(0.50), yy(0.52)))[1], 0.74), U, tint=FRAME)


def flank(m):
    """Everything outside at x > 0. The other side is this one turned round."""
    side_frame(m)
    for s in (-1, 1):
        axle_box(m, s)
    # Air spring: a bellows of rubber between two plates, on the low part of the frame
    m.cyl((MID, 0, 0.60), (MID, 0, 0.66), 0.20, U, 18, tint=CAST, bevel=0.012)
    m.lathe([(0.20, 0.66), (0.275, 0.71), (0.295, 0.78), (0.275, 0.85), (0.22, 0.895)], "rubber", (MID, 0, 0), (0, 0, 1), 20, 60)
    m.cyl((MID, 0, 0.89), (MID, 0, 0.99), 0.24, U, 18, tint=CAST)
    # The long damper against hunting, from an arm of the body to the frame. It lies outside.
    a, b = V(1.27, 0.62, 0.60), V(1.27, -0.52, 0.49)
    d = unit(b - a)
    m.cyl(a, a + d * 0.62, 0.055, U, 12, tint=(0.16, 0.16, 0.16), bevel=0.008)
    m.cyl(a + d * 0.60, b, 0.040, U, 12, tint=(0.16, 0.16, 0.16))
    for p in (a, b):
        m.lathe([(0, -0.055), (0.045, -0.055), (0.045, 0.055), (0, 0.055)], U, p, (0, 0, 1), 10, tint=CAST)
    arm = [(0.50, 0.985), (0.92, 0.985), (0.92, 0.80), (0.74, 0.52), (0.56, 0.52), (0.56, 0.80)]
    m.prism(arm, U, (1.20, 0, 0), (0, 1, 0), (0, 0, 1), 0.03, tint=FRAME)
    m.box((1.10, 0.54, 0.80), (1.23, 0.90, 0.83), U, tint=FRAME)
    m.box((1.09, -0.62, 0.42), (1.21, -0.42, 0.45), U, tint=FRAME)
    m.box((1.09, -0.62, 0.53), (1.31, -0.44, 0.56), U, tint=FRAME)
    m.prism([(-0.62, 0.40), (-0.58, 0.40), (-0.58, 0.72), (-0.62, 0.72)], U, (1.09, 0, 0), (0, 1, 0), (0, 0, 1), 0.22, tint=FRAME)
    # Magnetic brake above the rail
    m.box((0.70, -0.52, 0.075), (0.80, 0.52, 0.215), U, 0.012, tint=CAST)
    for y in (-0.60, 0.60):
        m.box((0.71, y - 0.09, 0.085), (0.79, y + 0.09, 0.16), U, tint=CAST)
    for y in (-0.36, 0.36):
        m.cyl((0.75, y, 0.21), (0.75, y, 0.42), 0.045, U, 10, tint=CAST)
    m.cable([(1.10, 0.35, 0.60), (1.16, 0.28, 0.52), (1.15, 0.05, 0.50), (1.10, -0.20, 0.60)], 0.012, "rubber", 5, 6)


def frame(m):
    flank(m)
    c = Mesh()
    c.faces = list(m.faces)
    m.extend(c, TURN)
    # Beams across between the wheels, and the pivot
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.18, s * 0.40))
        m.box((-0.92, y0, 0.42), (0.92, y1, 0.62), U, 0.02, tint=FRAME)
    m.box((-0.30, -0.20, 0.45), (0.30, 0.20, 0.70), U, 0.02, tint=CAST)
    m.cyl((0, 0, 0.70), (0, 0, 1.0), 0.11, U, 12, tint=CAST)
