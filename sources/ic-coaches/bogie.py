"""The bogies: Minden-Deutz 523 with coil springs below the coach, SIG 725 with air springs below the driving trailer [1].

Shapes after photos [3]; sizes come from the wheelbase of 2.500 m and the wheels of 0.920 m. The origin is the pivot at the top of the
rails. One side is built (x > 0), the other one is the same turned round. Both bogies share the wheelset.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.070, 0.072, 0.074), (0.060, 0.061, 0.062), (0.075, 0.074, 0.072)
DISC, STEEL, BOLT = (0.16, 0.135, 0.11, 0.7), (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
RIM = (0.17, 0.15, 0.13, 0.7)
ALU, BLACK, RUBBER = (0.35, 0.35, 0.34, 0.5), (0.012, 0.012, 0.012), (0.018, 0.018, 0.019)
U = "underframe"


def wheelset(m):
    """Along X, with its origin in the middle: two wheels, and two brake discs on the axle."""
    r = WHEEL
    half = Mesh()
    ax = (1, 0, 0)
    # Heights are x. Inner side, flange, tread, outer side, web, hub
    half.lathe([(0.10, 0.655), (0.13, 0.655), (0.15, 0.715), (r - 0.06, 0.70), (r - 0.045, 0.685), (r + 0.026, 0.688), (r + 0.026, 0.704), (r, 0.728)], U, (0, 0, 0), ax, 32, 30, tint=RIM)
    half.lathe([(r, 0.728), (r - 0.003, 0.815)], U, (0, 0, 0), ax, 32, 30, tint=STEEL)
    half.lathe([(r - 0.003, 0.815), (r - 0.012, 0.822), (r - 0.050, 0.822), (r - 0.062, 0.800), (0.27, 0.765), (0.15, 0.80), (0.13, 0.845), (0.095, 0.845)], U, (0, 0, 0), ax, 32, 30, tint=RIM)
    # Brake disc with its hub
    half.lathe([(0.09, 0.20), (0.14, 0.21), (0.16, 0.245)], U, (0, 0, 0), ax, 14, 30, tint=CAST)
    half.lathe([(0.16, 0.245), (0.305, 0.245), (0.305, 0.285), (0.305, 0.315), (0.305, 0.355), (0.16, 0.355)], U, (0, 0, 0), ax, 24, 30, tint=DISC)
    half.lathe([(0.16, 0.355), (0.14, 0.39), (0.09, 0.40)], U, (0, 0, 0), ax, 14, 30, tint=CAST)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.02, 0, 0), (1.02, 0, 0), 0.085, U, 12, tint=CAST)


def turned(m):
    """Adds the same again for the other side."""
    c = Mesh()
    c.faces = list(m.faces)
    m.extend(c, TURN)


def bolt(m, p, axis, r=0.013, h=0.012, tint=BOLT):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


def helix(m, x, y, z, h, R, r, turns, seg=9, n=5):
    m.spring((x, y, z), h, R, r, turns, U, seg, n, tint=COIL)


def damper(m, a, b, r=0.036):
    """From a to b, with an eye at both ends."""
    a, b = V(*a), V(*b)
    d = unit(b - a)
    m.cyl(a, a + (b - a) * 0.55, r, U, 10, tint=CAST)
    m.cyl(a + (b - a) * 0.50, a + (b - a) * 0.93, r * 1.25, U, 10, tint=CAST)
    for p in (a, b):
        m.cyl(p - V(0.035, 0, 0), p + V(0.035, 0, 0), r * 1.05, U, 10, tint=BOLT)


def axle_end(m, a, s, cap=0.125):
    """The bearing of the axle at y = a with its round cover."""
    z = WHEEL
    m.lathe([(0.17, 0), (0.17, 0.15), (0.155, 0.165), (cap + 0.012, 0.17), (cap + 0.012, 0.185), (cap, 0.20), (0.0, 0.205)], U, (0.90, a, z), (1, 0, 0), 18, 32, tint=CAST)
    for i in range(6):
        b = 2 * math.pi * (i + 0.5) / 6
        bolt(m, (1.095, a + 0.095 * math.cos(b), z + 0.095 * math.sin(b)), (1, 0, 0), 0.011)


def magnet(m):
    """The brake that is lowered onto the rail."""
    m.box((0.70, -0.62, 0.10), (0.83, 0.62, 0.20), U, 0.012, tint=CAST)
    for y in np.linspace(-0.50, 0.50, 5):
        m.box((0.695, y - 0.09, 0.075), (0.835, y + 0.09, 0.105), U, tint=(0.16, 0.12, 0.09, 0.4))
    for y in (-0.42, 0.42):
        m.cyl((0.765, y, 0.20), (0.765, y, 0.52), 0.038, U, 10, caps=False, tint=CAST)
        m.box((0.70, y - 0.06, 0.20), (0.83, y + 0.06, 0.24), U, tint=FRAME)
    for y in (-0.66, 0.66):
        m.box((0.72, y - 0.05, 0.14), (0.81, y + 0.05, 0.19), U, tint=FRAME)


def calipers(m):
    """The brakes of the discs, x > 0, both axles."""
    for a in (-1, 1):
        y = a * WHEELBASE / 2
        for x in (0.30,):
            for d in (-0.062, 0.062):
                m.box((x + d - 0.014, y - a * 0.20, 0.40), (x + d + 0.014, y - a * 0.34, 0.60), U, tint=CAST)
                m.box((x + d - 0.018, y - a * 0.32, 0.47), (x + d + 0.018, y - a * 0.62, 0.53), U, tint=CAST)
            m.cyl((x - 0.13, y - a * 0.60, 0.50), (x + 0.13, y - a * 0.60, 0.50), 0.085, U, 12, tint=CAST, bevel=0.012)
            m.box((x - 0.06, y - a * 0.50, 0.55), (x + 0.06, y - a * 0.68, 0.74), U, tint=FRAME)


def md523(m):
    """Minden-Deutz: the wheelsets are guided by pairs of thin plate springs, two coil springs on each side carry the body."""
    beam = rounded([(-1.62, 0.86), (-1.30, 0.86), (-0.78, 0.80), (-0.62, 0.66), (0.62, 0.66), (0.78, 0.80), (1.30, 0.86), (1.62, 0.86), (1.62, 0.96), (1.20, 0.97), (0.72, 0.93), (0.55, 0.86), (-0.55, 0.86), (-0.72, 0.93), (-1.20, 0.97), (-1.62, 0.96)],
                   [0.02, 0.1, 0.1, 0.12, 0.12, 0.1, 0.1, 0.02, 0.03, 0.1, 0.1, 0.12, 0.12, 0.1, 0.1, 0.03], 3)
    m.prism(beam, U, (0.90, 0, 0), (0, 1, 0), (0, 0, 1), 0.16, tint=FRAME, smooth=35)
    # The cradle that the springs stand in, hanging on the frame, with its two cheeks
    m.box((0.96, -0.60, 0.44), (1.27, 0.60, 0.475), U, tint=FRAME)
    m.box((1.235, -0.60, 0.40), (1.265, 0.60, 0.535), U, tint=FRAME)
    m.box((0.96, -0.56, 0.36), (1.20, 0.56, 0.44), U, 0.012, tint=FRAME)
    for s in (-1, 1):
        cheek = rounded([(s * 0.56, 0.38), (s * 0.70, 0.42), (s * 0.70, 0.86), (s * 0.62, 0.94), (s * 0.58, 0.94)], [0, 0.03, 0.04, 0, 0], 2)
        m.prism(cheek, U, (1.05, 0, 0), (0, 1, 0), (0, 0, 1), 0.215, tint=FRAME)
        for z in (0.50, 0.62, 0.74):
            bolt(m, (1.265, s * 0.635, z), (1, 0, 0), 0.014)
        y = s * 0.275
        m.cyl((1.115, y, 0.475), (1.115, y, 0.545), 0.155, U, 16, tint=RUBBER, bevel=0.010)
        helix(m, 1.115, y, 0.540, 0.44, 0.124, 0.0235, 6.4, 10)
        m.cyl((1.115, y, 0.975), (1.115, y, 1.03), 0.155, U, 16, tint=CAST, bevel=0.010)
        a = s * WHEELBASE / 2
        axle_end(m, a, s)
        # The arm of the bearing with the spring of the wheelset on it, towards the end of the bogie and towards the middle
        for d in (-0.235, 0.235):
            m.cyl((0.97, a + d, 0.43), (0.97, a + d, 0.465), 0.10, U, 12, tint=CAST)
            # The spring stands in a pot of rubber and steel
            m.lathe([(0.088, 0.465), (0.088, 0.56), (0.074, 0.575), (0.074, 0.70), (0.092, 0.715), (0.092, 0.86)], U, (0.97, a + d, 0), (0, 0, 1), 14, 30, tint=CAST)
            m.box((0.93, min(a, a + d), 0.36), (1.07, max(a, a + d) + 0.0, 0.43), U, 0.012, tint=CAST)
        # Two thin plate springs guide it
        for z in (0.405, 0.535):
            m.box((0.955, s * 0.66, z - 0.006), (1.075, a - s * 0.15, z + 0.006), U, tint=BOLT)
            m.box((0.94, a - s * 0.24, z - 0.022), (1.09, a - s * 0.12, z + 0.022), U, tint=CAST)
        m.box((0.94, s * 0.62, 0.36), (1.09, s * 0.72, 0.60), U, 0.01, tint=FRAME)
        # The damper of the wheelset, upright at the end of the beam
        damper(m, (1.13, a + s * 0.33, 0.50), (1.13, a + s * 0.33, 0.93), 0.030)
        m.box((1.03, a + s * 0.27, 0.90), (1.14, a + s * 0.39, 0.95), U, tint=FRAME)
        m.box((1.0, a + s * 0.20, 0.44), (1.13, a + s * 0.37, 0.49), U, tint=CAST)
        # The cable of the sensor on the cover
        m.cable([(1.10, a, 0.40), (1.16, a + s * 0.03, 0.30), (1.15, a - s * 0.12, 0.27), (1.09, a - s * 0.27, 0.42), (1.08, a - s * 0.38, 0.72)], 0.010, "rubber", 4, 8)
    damper(m, (1.255, 0.07, 0.50), (1.22, -0.05, 1.02), 0.036)
    magnet(m)
    calipers(m)
    # The damper against hunting between bogie and body
    damper(m, (1.18, 0.72, 0.83), (1.30, 1.42, 0.86), 0.040)
    turned(m)
    for s in (-1, 1):
        m.box((-0.95, s * 0.36, 0.60), (0.95, s * 0.56, 0.80), U, 0.02, tint=FRAME)
        m.box((-0.92, s * 1.56, 0.87), (0.92, s * 1.62, 0.95), U, tint=FRAME)
    m.box((-1.10, -0.16, 0.86), (1.10, 0.16, 1.0), U, 0.02, tint=CAST)
    m.cyl((0, 0, 0.60), (0, 0, 1.02), 0.16, U, 14, tint=CAST)


def sig725(m):
    """SIG: strong swing arms at the bearings, an air spring in the middle, the damper against hunting low outside."""
    beam = rounded([(-1.28, 0.74), (-0.95, 0.74), (-0.52, 0.40), (0.52, 0.40), (0.95, 0.74), (1.28, 0.74), (1.36, 0.80), (1.36, 0.90), (0.90, 0.92), (0.44, 0.56), (-0.44, 0.56), (-0.90, 0.92), (-1.36, 0.90), (-1.36, 0.80)],
                   [0.03, 0.1, 0.12, 0.12, 0.1, 0.03, 0.03, 0.03, 0.12, 0.12, 0.12, 0.12, 0.03, 0.03], 3)
    m.prism(beam, U, (0.86, 0, 0), (0, 1, 0), (0, 0, 1), 0.22, tint=FRAME, smooth=35)
    # The air spring on its base
    m.box((0.80, -0.30, 0.545), (1.24, 0.30, 0.585), U, 0.012, tint=FRAME)
    m.lathe([(0.20, 0), (0.20, 0.06), (0.245, 0.075), (0.268, 0.115), (0.268, 0.145), (0.245, 0.18), (0.20, 0.195)], U, (1.02, 0, 0.585), (0, 0, 1), 20, 60, tint=RUBBER)
    m.lathe([(0.20, 0.0), (0.275, 0.0), (0.275, 0.05), (0.24, 0.065), (0.24, 0.16)], U, (1.02, 0, 0.78), (0, 0, 1), 20, 30, tint=CAST)
    for s in (-1, 1):
        a = s * WHEELBASE / 2
        axle_end(m, a, s, 0.13)
        arm = rounded([(a + s * 0.20, 0.34), (a + s * 0.24, 0.50), (a + s * 0.14, 0.66), (a - s * 0.14, 0.64), (a - s * 0.42, 0.56), (a - s * 0.62, 0.55), (a - s * 0.62, 0.42), (a - s * 0.30, 0.36), (a - s * 0.05, 0.26)],
                      [0.08, 0.08, 0.08, 0.08, 0.1, 0.05, 0.05, 0.1, 0.1], 3)
        m.prism(arm, U, (0.95, 0, 0), (0, 1, 0), (0, 0, 1), 0.10, tint=CAST, smooth=40)
        m.cyl((0.93, a - s * 0.56, 0.485), (1.09, a - s * 0.56, 0.485), 0.070, U, 14, tint=CAST, bevel=0.01)
        m.box((0.92, a - s * 0.50, 0.40), (1.08, a - s * 0.64, 0.62), U, 0.01, tint=FRAME)
        # The spring above the bearing, half hidden in the beam
        m.cyl((1.0, a, 0.635), (1.0, a, 0.665), 0.125, U, 14, tint=CAST)
        helix(m, 1.0, a, 0.66, 0.17, 0.098, 0.021, 2.6, 9, 5)
        m.cyl((1.0, a, 0.82), (1.0, a, 0.88), 0.135, U, 14, tint=FRAME)
        damper(m, (1.13, a + s * 0.19, 0.46), (1.13, a + s * 0.10, 0.90), 0.032)
        m.box((1.05, a + s * 0.04, 0.86), (1.16, a + s * 0.16, 0.93), U, tint=FRAME)
        # A box with cables at the end, as in [3]
        m.cable([(1.10, a, 0.40), (1.16, a + s * 0.05, 0.30), (1.14, a + s * 0.20, 0.34), (1.08, a + s * 0.28, 0.60), (1.05, a + s * 0.24, 0.86)], 0.011, "rubber", 4, 8)
    m.box((1.05, -1.72, 0.52), (1.22, -1.46, 0.80), U, 0.02, tint=FRAME)
    damper(m, (1.17, 0.26, 0.42), (1.17, 0.22, 0.95), 0.034)
    # The long damper against hunting: from the arm of the frame to the body
    a, b = V(1.27, -0.10, 0.50), V(1.27, 0.86, 0.60)
    m.cyl(a, a + (b - a) * 0.62, 0.058, U, 12, tint=CAST, bevel=0.008)
    m.cyl(a + (b - a) * 0.60, b, 0.040, U, 10, tint=ALU)
    m.box((1.05, -0.17, 0.44), (1.30, -0.05, 0.56), U, 0.012, tint=FRAME)
    m.prism([(0.78, 0.53), (0.94, 0.53), (1.02, 1.0), (0.70, 1.0)], U, (1.23, 0, 0), (0, 1, 0), (0, 0, 1), 0.06, tint=FRAME)
    magnet(m)
    calipers(m)
    turned(m)
    for s in (-1, 1):
        m.box((-0.90, s * 0.34, 0.44), (0.90, s * 0.56, 0.62), U, 0.02, tint=FRAME)
    m.box((-0.90, -0.34, 0.46), (0.90, 0.34, 0.58), U, tint=FRAME)
    m.cyl((0, 0, 0.60), (0, 0, 1.02), 0.16, U, 14, tint=CAST)
