"""The bogie. The origin is the pivot at the top of the rails. The shape is from photos [3] of a bogie at the end of the train and from the
drawing [2], where only the wheels and the springs can be seen. The depth of most parts is an estimate.

-Y is the direction to the end of the car.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, RUBBER = (0.034, 0.035, 0.037), (0.028, 0.0285, 0.030), (0.016, 0.016, 0.017)
DISC, STEEL, BOLT = (0.10, 0.085, 0.07, 0.6), (0.34, 0.33, 0.32, 1.0), (0.20, 0.19, 0.17, 0.6)
DAMPER, RIM, WHITE, GOLD = (0.020, 0.024, 0.045), (0.060, 0.054, 0.048, 0.5), (0.5, 0.5, 0.47), (0.22, 0.18, 0.09, 0.6)
U = "underframe"
MID = 1.0  # x of the middle of the frame


def wheelset(m, powered):
    """Along X, the origin is in the middle. An axle with a gearbox has its brake discs on the wheels."""
    r = WHEEL
    half = Mesh()
    o, x = (0, 0, 0), (1, 0, 0)
    half.lathe([(0.085, 0.655), (0.12, 0.655), (0.14, 0.70), (0.305, 0.705), (0.325, 0.683)], U, o, x, 20, 30, tint=CAST)
    half.lathe([(0.325, 0.683), (r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728)], U, o, x, 30, 30, tint=RIM)
    half.lathe([(r, 0.728), (r - 0.003, 0.815)], U, o, x, 30, 30, tint=STEEL)
    half.lathe([(r - 0.003, 0.815), (r - 0.012, 0.822), (0.33, 0.822), (0.318, 0.800)], U, o, x, 30, 30, tint=RIM)
    half.lathe([(0.318, 0.800), (0.16, 0.790), (0.13, 0.845), (0.085, 0.845)], U, o, x, 20, 30, tint=DISC if powered else CAST)
    if not powered:
        half.lathe([(0.14, 0.30), (0.265, 0.30), (0.265, 0.40), (0.14, 0.40)], U, o, x, 24, 30, tint=DISC)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.05, 0, 0), (1.05, 0, 0), 0.078, U, 12, tint=CAST)
    if powered:
        m.lathe([(0.10, -0.20), (0.20, -0.17), (0.235, -0.08), (0.235, 0.08), (0.20, 0.17), (0.10, 0.20)], U, o, x, 16, 40, tint=CAST)


def side_frame(m):
    """x > 0: high above the axles, low in the middle."""
    half = [(0, 0.50), (0.30, 0.50), (0.56, 0.665), (1.30, 0.665), (1.36, 0.60), (1.36, 0.545), (0.66, 0.535), (0.42, 0.36), (0.30, 0.325), (0, 0.325)]
    line = [(-y, z) for y, z in half[::-1]][1:-1] + half
    m.prism(line, U, (MID - 0.085, 0, 0), (0, 1, 0), (0, 0, 1), 0.17, 0.008, tint=FRAME, smooth=20)
    for z0, z1, a, b in ((0.663, 0.678, 0.55, 1.32), (0.530, 0.545, 0.66, 1.37)):
        for s in (-1, 1):
            u, v = sorted((s * a, s * b))
            m.box((MID - 0.11, u, z0), (MID + 0.11, v, z1), U, tint=FRAME)


def axle_box(m, s):
    """x > 0, for the axle at y = s * 0.95."""
    a, z = s * WHEELBASE / 2, WHEEL
    yy = lambda d: a + s * d
    x0, x1 = 0.93, 1.13
    arm = [(-0.52, 0.42), (-0.46, 0.475), (-0.20, 0.505), (0.0, 0.525), (0.13, 0.50), (0.17, 0.40), (0.40, 0.365), (0.42, 0.300), (0.17, 0.275), (0.05, 0.245), (-0.10, 0.245), (-0.18, 0.290), (-0.46, 0.315), (-0.52, 0.36)]
    m.prism([(yy(d), q) for d, q in arm], U, (x0, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0, 0.010, tint=CAST)
    m.lathe([(0.135, 0), (0.135, 0.04), (0.115, 0.055), (0.095, 0.085), (0, 0.095)], U, (x1, a, z), (1, 0, 0), 18, 30, tint=CAST)
    for i in range(6):
        b = 2 * math.pi * (i + 0.5) / 6
        m.lathe([(0.012, 0.04), (0.012, 0.058), (0, 0.058)], U, (x1, a + 0.118 * math.cos(b), z + 0.118 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    m.lathe([(0.075, 0), (0.075, 0.025), (0.055, 0.030), (0.050, 0.012), (0, 0.012)], U, (x1, yy(-0.46), 0.395), (1, 0, 0), 14, 30, tint=CAST)
    # The spring at the outer end: a high cup with a spring of rubber below it [3]
    y = yy(0.285)
    m.lathe([(0.070, 0.365), (0.070, 0.43), (0.088, 0.435), (0.096, 0.47), (0.088, 0.505), (0.120, 0.515), (0.128, 0.56), (0.128, 0.79), (0.118, 0.815), (0, 0.820)], U, (1.03, y, 0), (0, 0, 1), 18, 40, tint=CAST)
    m.lathe([(0.072, 0.385), (0.072, 0.42)], U, (1.03, y, 0), (0, 0, 1), 18, 40, tint=GOLD)
    # The vertical damper beside it
    y, x = yy(0.115), 1.215
    m.lathe([(0, 0.27), (0.030, 0.275), (0.030, 0.315), (0.018, 0.32), (0.018, 0.345), (0.040, 0.35), (0.040, 0.60), (0.048, 0.605), (0.048, 0.79), (0.020, 0.80), (0.020, 0.835), (0, 0.84)], U, (x, y, 0), (0, 0, 1), 12, 30, tint=CAST)
    u, v = sorted((y - 0.05, y + 0.05))
    m.box((1.07, u, 0.262), (x + 0.04, v, 0.285), U, tint=CAST)
    m.box((1.03, u, 0.795), (x + 0.04, v, 0.815), U, tint=FRAME)
    m.box((1.03, u, 0.66), (1.09, v, 0.80), U, tint=FRAME)
    m.box((x + 0.046, y - 0.016, 0.62), (x + 0.0495, y + 0.016, 0.72), U, tint=WHITE)
    # Cable to the axle box
    m.cable([(1.17, yy(-0.05), 0.30), (1.24, yy(-0.16), 0.25), (1.24, yy(-0.26), 0.34), (1.19, yy(-0.28), 0.52), (1.10, yy(-0.24), 0.68)], 0.014, "rubber", 5, 9)
    # Brake caliper
    u, v = sorted((yy(-0.52), yy(-0.28)))
    m.box((0.27, u, 0.34), (0.43, v, 0.52), U, 0.02, tint=CAST)


def flank(m):
    side_frame(m)
    for s in (-1, 1):
        axle_box(m, s)
    # Air spring between the frame and the body
    m.cyl((MID - 0.02, 0, 0.50), (MID - 0.02, 0, 0.58), 0.17, U, 18, tint=CAST)
    m.lathe([(0.17, 0.580), (0.22, 0.585), (0.245, 0.62), (0.25, 0.68), (0.245, 0.74), (0.22, 0.775), (0.18, 0.785)], "rubber", (MID - 0.02, 0, 0), (0, 0, 1), 22, 60)
    m.cyl((MID - 0.02, 0, 0.785), (MID - 0.02, 0, 0.95), 0.22, U, 16, tint=CAST)
    # The long yaw damper from the bracket of the body to the frame [3]. The bracket is at +0.83 from the pivot.
    a, b = V(1.235, 0.80, 0.640), V(1.235, -0.12, 0.585)
    d, n = unit(b - a), float(np.linalg.norm(b - a))
    m.lathe([(0, 0.02), (0.020, 0.02), (0.020, 0.10), (0.046, 0.105), (0.046, 0.40), (0.056, 0.405), (0.056, 0.72), (0.022, 0.73), (0.022, n - 0.02), (0, n - 0.02)], U, a, d, 14, 30, tint=DAMPER)
    m.lathe([(0.058, 0.455), (0.058, 0.53)], U, a, d, 14, 30, tint=STEEL)
    for p in (a, b):
        m.lathe([(0, -0.045), (0.038, -0.045), (0.038, 0.045), (0, 0.045)], U, p, (1, 0, 0), 10, tint=CAST)
    m.prism([(-0.20, 0.47), (-0.04, 0.47), (-0.05, 0.65), (-0.19, 0.65)], U, (1.08, 0, 0), (0, 1, 0), (0, 0, 1), 0.10, tint=FRAME)
    # Diagonal strut and a small vertical damper in the middle
    m.tube([(1.16, -0.36, 0.84), (1.16, -0.08, 0.50)], 0.016, U, 6, tint=CAST)
    m.cyl((1.17, 0.14, 0.42), (1.17, 0.14, 0.70), 0.040, U, 12, tint=CAST)
    m.cyl((1.17, 0.14, 0.70), (1.17, 0.14, 0.93), 0.016, U, 8, tint=STEEL)
    # Hoses from the body to the frame
    for y, e, r, t in ((0.34, 0.50, 0.012, "rubber"), (0.42, 0.56, 0.010, "rubber"), (-0.44, -0.58, 0.012, "rubber")):
        m.cable([(1.08, y, 0.93), (1.19, y + 0.02, 0.78), (1.20, (y + e) / 2, 0.66), (1.10, e, 0.66)], r, t, 5, 8)
    # Magnetic brake above the rail
    m.box((0.705, -0.42, 0.095), (0.795, 0.42, 0.215), U, 0.0, tint=FRAME)
    for i in range(7):
        m.box((0.697, -0.40 + 0.116 * i, 0.088), (0.803, -0.30 + 0.116 * i, 0.19), U, tint=CAST)
    for s in (-1, 1):
        m.cyl((0.75, s * 0.33, 0.215), (0.75, s * 0.33, 0.42), 0.035, U, 10, tint=CAST)


def frame(m, powered, leading):
    """`powered`: with the gear shaft. `leading`: a bogie behind the front has guards and sand pipes."""
    side = Mesh()
    flank(side)
    if leading:
        # Guard in front of the wheel, and the pipe for the sand [3]
        side.prism([(-1.50, 0.10), (-1.42, 0.10), (-1.34, 0.56), (-1.48, 0.56)], U, (0.70, 0, 0), (0, 1, 0), (0, 0, 1), 0.11, 0.0, tint=FRAME)
        side.box((0.70, -1.48, 0.53), (1.06, -1.28, 0.62), U, tint=FRAME)
        side.tube([(0.98, -1.50, 0.90), (0.92, -1.50, 0.50), (0.84, -1.42, 0.24), (0.78, -1.36, 0.10)], 0.018, "rubber", 6, caps=False)
    m.extend(side)
    m.extend(side, MIRROR_X)
    for s in (-1, 1):
        y0, y1 = sorted((s * 0.16, s * 0.34))
        m.box((-0.92, y0, 0.36), (0.92, y1, 0.50), U, 0.02, tint=FRAME)
    m.box((-0.28, -0.18, 0.42), (0.28, 0.18, 0.64), U, 0.02, tint=CAST)
    m.cyl((0, 0, 0.64), (0, 0, 0.95), 0.10, U, 12, tint=CAST)
    if powered:
        m.cyl((0, -WHEELBASE / 2 + 0.2, WHEEL + 0.03), (0, WHEELBASE / 2 - 0.2, WHEEL + 0.03), 0.06, U, 12, tint=STEEL)
        m.cyl((0, WHEELBASE / 2 + 0.18, WHEEL + 0.05), (0, 1.95, 0.52), 0.06, U, 12, tint=STEEL)
