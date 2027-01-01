"""The bogie Y25 with its wheelsets, which all wagons share. The origin is the pivot at the top of the rails.

[1] https://de.wikipedia.org/wiki/Drehgestell_Bauart_Y_25 (read 2027-01-01): wheelbase 1.80 m, wheels 0.92 m, two pairs of coil springs at
each bearing. This is the newer form without beams at the ends and with blocks on one side of the wheels only, as in [2].
[2] Photos of the types Ls-C and Lsso(f)-D on Wikimedia Commons, one of them square to the side: the outline is measured there with the
wheelbase as scale, good to about 2 cm. What lies between the wheels is an estimate.
"""
import math
import numpy as np
from shapes import *

WHEELBASE, WHEEL = 1.80, 0.46  # [1] radius of the wheel
FRAME, CAST, COIL = (0.060, 0.060, 0.061), (0.050, 0.050, 0.050), (0.042, 0.042, 0.042)
BOLT, STEEL, RIM = (0.16, 0.14, 0.12, 0.5), (0.42, 0.41, 0.40, 1.0), (0.115, 0.085, 0.062)
BLOCK = (0.10, 0.075, 0.055)
U = "underframe"


def wheelset(m):
    """Along X, with its origin in the middle. Whole wheels without brake discs."""
    r, half, ax = WHEEL, Mesh(), (1, 0, 0)
    # Inner side, flange, tread, outer side, web, hub
    half.lathe([(0.10, 0.665), (0.15, 0.71), (r - 0.06, 0.695), (r - 0.045, 0.684), (r + 0.026, 0.690), (r, 0.722)], U, (0, 0, 0), ax, 24, 40, tint=RIM)
    half.lathe([(r, 0.722), (r - 0.004, 0.815)], U, (0, 0, 0), ax, 24, 30, tint=STEEL)
    half.lathe([(r - 0.004, 0.815), (r - 0.06, 0.815), (r - 0.07, 0.79), (0.14, 0.775), (0.12, 0.83), (0.07, 0.83)], U, (0, 0, 0), ax, 24, 40, tint=RIM)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-0.68, 0, 0), (0.68, 0, 0), 0.085, U, 8, caps=False, tint=RIM)


def side(m):
    """Half of the bogie, x > 0."""
    # The box of the side frame, deep in the middle, with flanges that stand out above and below
    low = [(-1.21, 0.69), (-0.58, 0.69), (-0.30, 0.565), (0.30, 0.565), (0.58, 0.69), (1.21, 0.69)]
    top = [(1.21, 0.79), (0.80, 0.875), (-0.80, 0.875), (-1.21, 0.79)]
    m.prism(low + top, U, (0.945, 0, 0), (0, 1, 0), (0, 0, 1), 0.115, tint=FRAME)
    for line, t in ((low, 0.016), (top[::-1], 0.016)):
        P = np.array([[V(0.895, y, z), V(1.110, y, z), V(1.110, y, z + t), V(0.895, y, z + t)] for y, z in line])
        for i in range(len(P) - 1):
            for k in range(4):
                a, b = P[i], P[i + 1]
                m.add([a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]][::-1], U, tint=FRAME)
        m.add(P[0], U, tint=FRAME)
        m.add(P[-1][::-1], U, tint=FRAME)
    for s in (-1, 1):
        a = s * WHEELBASE / 2
        # The arm that carries the bearing, with a seat for a spring on each side
        arm = rounded([(a - 0.37, 0.345), (a - 0.27, 0.290), (a + 0.27, 0.290), (a + 0.37, 0.345), (a + 0.30, 0.375), (a + 0.165, 0.375), (a + 0.150, 0.60), (a + 0.08, 0.635), (a - 0.08, 0.635), (a - 0.150, 0.60), (a - 0.165, 0.375), (a - 0.30, 0.375)], [0, 0.04, 0.04, 0, 0, 0, 0.05, 0, 0, 0.05, 0, 0], 2)
        m.prism(arm, U, (0.925, 0, 0), (0, 1, 0), (0, 0, 1), 0.155, tint=CAST, smooth=40)
        m.lathe([(0.145, 0), (0.145, 0.03), (0.105, 0.04), (0.100, 0.065), (0, 0.072)], U, (1.08, a, WHEEL), (1, 0, 0), 14, 30, tint=CAST)
        for i in range(4):
            b = math.pi * (i + 0.5) / 2
            m.lathe([(0.018, 0), (0.014, 0.016), (0, 0.016)], U, (1.11, a + 0.122 * math.cos(b), WHEEL + 0.122 * math.sin(b)), (1, 0, 0), 5, tint=BOLT)
        # The tongue that keeps the bearing below the frame
        m.prism([(a - 0.025, 0.60), (a + 0.025, 0.60), (a + 0.025, 0.765), (a + 0.055, 0.790), (a - 0.055, 0.790), (a - 0.025, 0.765)], U, (1.062, 0, 0), (0, 1, 0), (0, 0, 1), 0.018, tint=CAST)
        for d in (-1, 1):
            y = a + d * 0.262
            m.lathe([(0.098, 0.345), (0.098, 0.378)], U, (1.0, y, 0), (0, 0, 1), 10, tint=CAST)
            m.spring((1.0, y, 0.375), 0.175, 0.082, 0.019, 3.7, U, 8, 3, tint=COIL)
            m.lathe([(0.045, 0.375), (0.045, 0.55)], U, (1.0, y, 0), (0, 0, 1), 6, tint=COIL)
            m.lathe([(0.080, 0.545), (0.100, 0.545), (0.100, 0.60), (0.088, 0.69)], U, (1.0, y, 0), (0, 0, 1), 10, 30, tint=CAST)
            # Guide of the bearing, and the link of the friction damper on the side towards the middle
            m.box((0.93, a + d * 0.155, 0.47), (1.07, a + d * 0.20, 0.69), U, tint=CAST)
            if d != s:
                m.prism(rounded([(y - 0.012, 0.50), (y + 0.055, 0.50), (y + 0.035, 0.635), (y - 0.032, 0.635)], 0.03, 2), U, (1.100, 0, 0), (0, 1, 0), (0, 0, 1), 0.020, tint=CAST)
        # A block at the side of the wheel towards the middle, on its hanger
        for d in (-s,):
            arc = [(a + d * r * math.cos(t), WHEEL + r * math.sin(t)) for r, ts in ((WHEEL + 0.004, (-0.42, -0.04, 0.34)), (WHEEL + 0.062, (0.34, -0.04, -0.42))) for t in ts]
            m.prism(arc, U, (0.728, 0, 0), (0, 1, 0), (0, 0, 1), 0.082, tint=BLOCK)
            y = a + d * (WHEEL + 0.075)
            m.box((0.745, y - 0.022, 0.34), (0.790, y + 0.022, 0.80), U, tint=CAST)


def frame(m):
    half = Mesh()
    side(half)
    m.extend(half)
    m.extend(half, TURN)
    # The cross beam with the pivot and the bearers at both sides, and the beams at the ends
    m.box((-0.95, -0.24, 0.57), (0.95, 0.24, 0.84), U, tint=FRAME, skip="-x+x")
    m.cyl((0, 0, 0.84), (0, 0, 0.93), 0.19, U, 14, tint=CAST)
    for s in (-1, 1):
        m.box((s * 0.79, -0.15, 0.84), (s * 0.91, 0.15, 0.93), U, tint=CAST)
        # Brake beam between the wheels, and the rod to it
        y = s * (WHEELBASE / 2 - WHEEL - 0.075)
        m.cyl((-0.75, y, 0.37), (0.75, y, 0.37), 0.028, U, 6, tint=CAST)
    m.box((-0.03, -0.55, 0.44), (0.03, 0.55, 0.50), U, tint=CAST)
