"""Bogie and wheelset, after the side view [3] in measures.py and photos [4]. The origin is the pivot at the top of the rails.

The skirts of the body hide everything above 0.62 m, so what is up there is simple.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.070, 0.072, 0.074), (0.060, 0.061, 0.062), (0.050, 0.051, 0.052)
STEEL, BOLT = (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
RIM, WEB = (0.17, 0.15, 0.13, 0.7), (0.085, 0.080, 0.074)
DISC, BLACK = (0.16, 0.135, 0.11, 0.7), (0.012, 0.012, 0.012)
U = "underframe"


def wheelset(m):
    """Along X, with its origin in the middle. The web of the wheels is plain; the brake discs are on the hollow shaft [1]."""
    r = WHEEL
    half = Mesh()
    inner = [(0.10, 0.655), (0.16, 0.655), (0.19, 0.70), (0.50, 0.735), (0.545, 0.70), (r + 0.024, 0.683), (r + 0.028, 0.692), (r + 0.024, 0.704), (r, 0.724)]
    half.lathe(inner[:5], U, (0, 0, 0), (1, 0, 0), 28, 40, tint=WEB)
    half.lathe(inner[4:], U, (0, 0, 0), (1, 0, 0), 44, 30, tint=RIM)
    # Only where it runs on the rail is it bright.
    half.lathe([(r, 0.724), (r - 0.002, 0.80), (r - 0.010, 0.819)], U, (0, 0, 0), (1, 0, 0), 44, 30, tint=STEEL)
    half.lathe([(r - 0.010, 0.819), (r - 0.018, 0.823), (0.560, 0.823), (0.548, 0.818)], U, (0, 0, 0), (1, 0, 0), 44, 30, tint=RIM)
    half.lathe([(0.548, 0.818), (0.525, 0.795), (0.36, 0.780), (0.20, 0.800), (0.165, 0.845), (0.10, 0.850)], U, (0, 0, 0), (1, 0, 0), 36, 45, tint=WEB)
    # The groove that shows how far the tyre may wear
    half.lathe([(0.588, 0.8235), (0.584, 0.8205), (0.580, 0.8235)], U, (0, 0, 0), (1, 0, 0), 36, 5, tint=BLACK)
    for i in range(3):
        a = 2 * math.pi * i / 3
        half.cyl((0.785, 0.27 * math.cos(a), 0.27 * math.sin(a)), (0.797, 0.27 * math.cos(a), 0.27 * math.sin(a)), 0.030, U, 8, tint=CAST)
    m.extend(half)
    m.extend(half, MIRROR_X)
    m.cyl((-1.02, 0, 0), (1.02, 0, 0), 0.10, U, 16, tint=CAST)
    for x in (-0.33, -0.10):
        m.lathe([(0.17, -0.05), (0.41, -0.05), (0.41, 0.05), (0.17, 0.05)], U, (x, 0, 0), (1, 0, 0), 28, 30, tint=DISC)
    m.cyl((-0.48, 0, 0), (0.45, 0, 0), 0.17, U, 18, tint=CAST)
    m.cyl((0.40, 0, 0), (0.56, 0, 0), 0.40, U, 24, tint=CAST, bevel=0.02)


def bolt(m, p, axis, r=0.014, h=0.012, tint=BOLT):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


def axle_box(m, s):
    """x > 0, for the axle at y = s * 1.325. `s` is also the direction away from the pivot."""
    a, z = s * WHEELBASE / 2, WHEEL
    yy = lambda d: a + s * d  # d > 0: towards the end of the bogie
    # The box with its cover
    m.box((0.93, a - 0.17, 0.47), (1.13, a + 0.17, 0.80), U, 0.03, tint=CAST)
    m.lathe([(0.150, 0), (0.150, 0.05), (0.138, 0.065), (0.085, 0.07), (0.080, 0.105), (0.0, 0.110)], U, (1.13, a, z), (1, 0, 0), 24, 30, tint=CAST)
    for i in range(8):
        b = 2 * math.pi * (i + 0.5) / 8
        bolt(m, (1.185, a + 0.118 * math.cos(b), z + 0.118 * math.sin(b)), (1, 0, 0), 0.012, 0.016)
    # The bracket below it, with two slots [4]
    tri = rounded([(a - 0.36, 0.66), (a - 0.135, 0.395), (a + 0.135, 0.395), (a + 0.36, 0.66), (a + 0.27, 0.66), (a + 0.12, 0.485), (a - 0.12, 0.485), (a - 0.27, 0.66)], [0, 0.04, 0.04, 0, 0, 0.03, 0.03, 0], 3)
    slots = [rect(a + q - 0.038, 0.425, a + q + 0.038, 0.460, 0.017, 3) for q in (-0.07, 0.07)]
    m.prism(tri, U, (1.09, 0, 0), (0, 1, 0), (0, 0, 1), 0.035, 0.0, holes=slots, tint=FRAME)
    for q in (-0.145, 0.145):
        m.cyl((1.06, a + q, 0.50), (1.16, a + q, 0.50), 0.045, U, 12, tint=CAST, bevel=0.008)
    # Springs on the box, and the link that guides the wheelset
    for d in (-0.25, 0.25):
        m.cyl((1.03, yy(d), 0.66), (1.03, yy(d), 0.69), 0.12, U, 14, tint=CAST)
        m.spring((1.03, yy(d), 0.69), 0.20, 0.09, 0.02, 2.6, U, 9, 5, tint=COIL)
    m.box((0.98, min(yy(-0.15), yy(-0.62)), 0.585), (1.10, max(yy(-0.15), yy(-0.62)), 0.665), U, 0.015, tint=CAST)
    m.cyl((0.96, yy(-0.62), 0.625), (1.12, yy(-0.62), 0.625), 0.07, U, 14, tint=CAST, bevel=0.01)
    # Cables in loops [4]
    m.cable([(1.225, yy(0.02), 0.60), (1.27, yy(0.07), 0.48), (1.27, yy(0.22), 0.38), (1.24, yy(0.36), 0.42), (1.20, yy(0.43), 0.60), (1.15, yy(0.43), 0.80)], 0.013, "rubber", 6, 14)
    m.cable([(1.10, yy(-0.52), 0.85), (1.22, yy(-0.50), 0.62), (1.23, yy(-0.52), 0.38), (1.21, yy(-0.60), 0.25), (1.18, yy(-0.78), 0.215), (1.14, yy(-0.94), 0.215)], 0.017, "rubber", 6, 14)
    # Rail guard at both ends of the bogie: a strong angle down to the rail, with a plate and the pipe for sand
    p = lambda d: a + s * d
    guard = [(p(0.93), 0.80), (p(0.93), 0.34), (p(0.88), 0.265), (p(0.58), 0.185), (p(0.56), 0.10), (p(0.60), 0.085), (p(0.96), 0.17), (p(1.035), 0.27), (p(1.035), 0.80)]
    m.prism(rounded(guard, [0, 0.05, 0.03, 0.01, 0.01, 0.01, 0.05, 0.05, 0], 3), U, (0.735, 0, 0), (0, 1, 0), (0, 0, 1), 0.05, 0.0, tint=FRAME)
    m.box((0.70, min(p(0.70), p(0.92)), 0.36), (0.79, max(p(0.70), p(0.92)), 0.45), U, 0.008, tint=CAST)
    m.box((0.68, min(p(0.80), p(1.06)), 0.60), (0.82, max(p(0.80), p(1.06)), 0.64), U, 0.006, tint=FRAME)
    for z in (0.40, 0.50):
        bolt(m, (0.785, p(0.985), z), (1, 0, 0), 0.016, 0.014)
    m.cyl((0.76, p(0.60), 0.135), (0.76, p(0.47), 0.095), 0.017, U, 8, tint=STEEL)
    m.cable([(0.80, p(1.0), 0.75), (0.83, p(0.98), 0.45), (0.82, p(0.90), 0.26), (0.78, p(0.62), 0.15)], 0.014, "rubber", 6, 8)


def flank(m):
    """Everything outside at x > 0. The other side is this one turned round."""
    # The beam of the frame, hidden above the skirt but for its lower edge
    top = [(0, 0.55), (0.42, 0.55), (0.62, 0.74), (2.20, 0.74), (2.20, 0.98), (0.60, 0.98), (0.40, 0.90), (0, 0.90)]
    half = rounded(top, [0, 0.08, 0.10, 0, 0, 0.1, 0.1, 0], 3)
    line = half + [(-y, z) for y, z in half[::-1]][1:-1]
    m.prism(line, U, (0.93, 0, 0), (0, 1, 0), (0, 0, 1), 0.20, tint=FRAME, smooth=30)
    for s in (-1, 1):
        axle_box(m, s)
    # The case in the middle with the springs that carry the body [4]: a frame of plates, open, with a tank below it
    x0, x1 = 0.93, 1.23
    w = 0.32
    outer = [(-w, 0.24), (w, 0.24), (w, 0.72), (-w, 0.72)]
    holes = [rounded([(-0.21, 0.455), (0.21, 0.455), (0.25, 0.58), (0.23, 0.70), (-0.23, 0.70), (-0.25, 0.58)], 0.06, 3), rect(-0.20, 0.345, 0.20, 0.405, 0.028, 3)]
    m.prism(rounded(outer, 0.015, 2), U, (x1 - 0.015, 0, 0), (0, 1, 0), (0, 0, 1), 0.015, holes=holes, tint=FRAME)
    m.box((x0, -w, 0.415), (x1 + 0.02, w, 0.437), U, 0.0, tint=FRAME)
    for y in (-w, w - 0.014):
        m.box((x0, y, 0.24), (x1 + 0.012, y + 0.014, 0.76), U, 0.0, tint=FRAME)
    for y in (-0.15, 0.15):
        m.cyl((1.06, y, 0.437), (1.06, y, 0.46), 0.115, U, 16, tint=CAST)
        m.spring((1.06, y, 0.46), 0.42, 0.095, 0.021, 4.6, U, 10, 5, tint=COIL)
    m.lathe([(0.055, 0), (0.055, 0.40), (0.045, 0.42), (0.0, 0.42)], U, (1.15, -0.21, 0.185), (0, 1, 0), 14, 40, tint=CAST)
    for y in (-0.255, 0.225):
        m.box((1.06, y, 0.15), (1.24, y + 0.03, 0.26), U, 0.006, tint=FRAME)
    m.cyl((1.235, 0, 0.30), (1.235, 0, 0.47), 0.013, U, 8, tint=BOLT)
    m.prism([(-0.07, 0.30), (0.07, 0.30), (0.045, 0.25), (-0.045, 0.25)], U, (1.215, 0, 0), (0, 1, 0), (0, 0, 1), 0.035, 0.004, tint=FRAME)
    for y in (-0.27, 0.27):
        for z in (0.30, 0.425):
            bolt(m, (x1, y, z), (1, 0, 0), 0.013, 0.010)
    # Dampers beside it, only their lower ends are seen
    for y in (-0.47, 0.47):
        m.cyl((1.17, y, 0.50), (1.17, y, 0.70), 0.045, U, 14, tint=CAST, bevel=0.006)
        m.cyl((1.17, y, 0.70), (1.17, y, 0.95), 0.056, U, 14, tint=CAST, bevel=0.006)
        m.box((1.0, y - 0.05, 0.47), (1.22, y + 0.05, 0.50), U, 0.004, tint=FRAME)


def frame(m):
    flank(m)
    c = Mesh()
    c.faces = list(m.faces)
    m.extend(c, TURN)
    # Between the sides: cross beam, motors with their gears, brake cylinders
    m.box((-0.93, -0.34, 0.40), (0.93, 0.34, 0.80), U, 0.03, tint=FRAME)
    for s in (-1, 1):
        m.box((-1.13, s * 2.10, 0.74), (1.13, s * 2.20, 0.95), U, 0.01, tint=FRAME)
        m.cyl((-0.58, s * 0.72, 0.62), (0.40, s * 0.72, 0.62), 0.36, U, 18, tint=CAST, bevel=0.04)
        m.box((0.38, min(s * 0.52, s * 1.62), 0.36), (0.60, max(s * 0.52, s * 1.62), 0.90), U, 0.10, tint=CAST)
        for x in (-0.33, -0.10):
            m.box((x - 0.10, min(s * 1.55, s * 1.95), 0.50), (x + 0.10, max(s * 1.55, s * 1.95), 0.74), U, 0.03, tint=CAST)
    # The low rod that pulls and pushes the body, towards the transformer [1], [4]
    m.cyl((0, -0.30, 0.26), (0, 0.30, 0.26), 0.13, U, 18, tint=CAST, bevel=0.02)
