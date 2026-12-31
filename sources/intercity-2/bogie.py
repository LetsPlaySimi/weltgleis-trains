"""Bogie of the type Görlitz IX, with disc brakes and magnetic brakes on the rails. The origin is the pivot at the top of the rails.
Lighter than that of a locomotive, because a train has many of them.

[6] Photos of the bogies of an Intercity 2 on https://commons.wikimedia.org ("J24 220 DBpbzfa 668.2, Enddrehgestell", "Bombardier IC
    Doppelstockwagen (Radsatz 1)" to "(Radsatz 3)"): seen from the side, frame, springs, arms and dampers are those of the older bogie in [4]
    to a few centimetres. The third brake disc is new.
[4] Görlitz VIII, https://commons.wikimedia.org/wiki/File:G%C3%B6rlitz_VIII_Drehgestell.JPG, a photo exactly from the side: the places are measured in
    it, with the wheelbase for the scale. What lies behind, and how deep everything is, are estimates.
"""
import math
import numpy as np
from measures import *
from shapes import *

FRAME, CAST, COIL = (0.030, 0.031, 0.032), (0.026, 0.0265, 0.027), (0.020, 0.0205, 0.021)  # nearly black [6]
DISC, STEEL, BOLT = (0.16, 0.135, 0.11, 0.7), (0.42, 0.41, 0.40, 1.0), (0.20, 0.19, 0.17, 0.6)
DAMPER, ARM = (0.024, 0.024, 0.025), (0.034, 0.035, 0.036)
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
    # The third brake disc is in the middle [6]
    m.lathe([(0.17, -0.055), (0.305, -0.055), (0.305, 0.055), (0.17, 0.055)], U, (0, 0, 0), (1, 0, 0), 24, 30, tint=DISC)
    m.cyl((-1.05, 0, 0), (1.05, 0, 0), 0.080, U, 12, tint=CAST)


def along(a, b):
    return tuple(sorted((a, b)))


def side_frame(m):
    """x > 0: high above the axles, low in the middle where the air spring stands. [4]"""
    half = [(0, 0.56), (0.26, 0.56), (0.70, 0.778), (1.62, 0.778), (1.62, 0.667), (0.80, 0.667), (0.575, 0.505), (0.45, 0.465), (0.22, 0.365), (0, 0.365)]
    line = [(-y, z) for y, z in half[::-1]][1:-1] + half
    m.prism(line, U, (MID - 0.08, 0, 0), (0, 1, 0), (0, 0, 1), 0.16, tint=FRAME, smooth=20)
    for s in (-1, 1):
        # The flanges stand out, and the lower one is longer.
        for z0, z1, y0, y1 in ((0.770, 0.785, 0.70, 1.62), (0.658, 0.672, 0.80, 1.68)):
            a, b = along(s * y0, s * y1)
            m.box((MID - 0.115, a, z0), (MID + 0.115, b, z1), U, tint=FRAME)
        # Plates on the web
        for y, w in ((0.76, 0.045), (1.24, 0.060)):
            m.prism(rect(-w, -0.026, w, 0.026, 0.024, 3), U, (MID + 0.079, s * y, 0.722), (0, 1, 0), (0, 0, 1), 0.016, tint=CAST, back=False)


def axle_box(m, s):
    """x > 0, for the axle at y = s * 1.25. `s` is also the direction away from the pivot. [4]"""
    a, z = s * WHEELBASE / 2, WHEEL
    yy = lambda d: a + s * d
    x0, x1 = 0.94, 1.12
    # The arm: a bush at the frame, the box of the bearing, and a wing with the outer spring
    arm = [(-0.60, 0.50), (-0.54, 0.550), (-0.30, 0.590), (-0.115, 0.615), (0.115, 0.610), (0.21, 0.55), (0.24, 0.47), (0.38, 0.47),
           (0.38, 0.425), (0.17, 0.395), (0.12, 0.36), (-0.12, 0.36), (-0.17, 0.39), (-0.42, 0.395), (-0.54, 0.370), (-0.60, 0.41)]
    m.prism([(yy(d), q) for d, q in arm], U, (x0, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0, 0.010, tint=CAST)
    # Its upper rib is wider.
    rib = [(-0.40, 0.575), (-0.16, 0.622), (0.12, 0.618), (0.24, 0.560)]
    for (d0, q0), (d1, q1) in zip(rib, rib[1:]):
        m.prism([(yy(d0), q0), (yy(d1), q1), (yy(d1), q1 + 0.014), (yy(d0), q0 + 0.014)], U, (x0, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0 + 0.05, tint=CAST)
    m.lathe([(0.150, 0), (0.150, 0.045), (0.138, 0.055), (0.112, 0.060)], U, (x1, a, z), (1, 0, 0), 18, 30, tint=CAST)
    # The cover of the outer axles is light. [3]
    m.lathe([(0.112, 0.060), (0.104, 0.095), (0.085, 0.112), (0, 0.122)], U, (x1, a, z), (1, 0, 0), 18, 30, tint=(0.42, 0.43, 0.42) if s < 0 else CAST)
    for i in range(6):
        b = 2 * math.pi * (i + 0.5) / 6
        m.lathe([(0.015, 0.05), (0.015, 0.072), (0, 0.072)], U, (x1, a + 0.130 * math.cos(b), z + 0.130 * math.sin(b)), (1, 0, 0), 6, tint=BOLT)
    # The bush, in a fork below the frame
    m.lathe([(0.095, 0), (0.095, 0.03), (0.075, 0.034), (0.070, 0.015), (0, 0.015)], U, (x1, yy(-0.60), 0.458), (1, 0, 0), 16, 30, tint=CAST)
    u, v = along(yy(-0.545), yy(-0.655))
    m.box((x1 + 0.016, u, 0.40), (x1 + 0.045, v, 0.53), U, 0.006, tint=CAST)
    m.box((x0 + 0.02, u, 0.50), (x1 + 0.045, v, 0.64), U, tint=FRAME)
    # Two springs between the arm and the frame, before and behind the axle
    for d, low in ((0.285, 0.470), (-0.27, 0.590)):
        n = (0.660 - low) / 0.060
        m.spring((1.03, yy(d), low + 0.012), 0.660 - low - 0.024, 0.088, 0.019, n, U, 10, 5, tint=COIL)
    m.cyl((1.03, yy(0.285), 0.462), (1.03, yy(0.285), 0.480), 0.108, U, 14, tint=CAST)
    m.cyl((1.03, a, 0.61), (1.03, a, 0.66), 0.040, U, 10, tint=CAST)
    # The upright damper outside, between a fork at the wing and one at the frame
    y, x = yy(0.225), 1.185
    u, v = along(y - 0.055, y + 0.055)
    m.box((1.07, u, 0.745), (x + 0.03, v, 0.760), U, tint=FRAME)
    m.box((1.09, u, 0.375), (x + 0.045, v, 0.390), U, tint=CAST)
    for e in (-1, 1):
        u, v = along(y + e * 0.047, y + e * 0.060)
        m.box((1.09, u, 0.375), (x + 0.045, v, 0.485), U, tint=CAST)
    m.lathe([(0, 0.335), (0.012, 0.335), (0.012, 0.355), (0.034, 0.357), (0.034, 0.395), (0.036, 0.40), (0.036, 0.527), (0.043, 0.530), (0.043, 0.715), (0.030, 0.725),
             (0.040, 0.735), (0.040, 0.775), (0.012, 0.780), (0.012, 0.800), (0, 0.800)], U, (x, y, 0), (0, 0, 1), 12, 30, tint=CAST)
    m.box((x + 0.0425, y - 0.014, 0.600), (x + 0.0445, y + 0.014, 0.680), U, tint=WHITE)
    # Cable to the box
    m.cable([(1.18, yy(-0.09), 0.36), (1.23, yy(-0.19), 0.325), (1.23, yy(-0.265), 0.37), (1.20, yy(-0.27), 0.46), (1.13, yy(-0.20), 0.58), (1.09, yy(-0.19), 0.70)], 0.009, "rubber", 5, 9)
    # Brake calipers in front of the discs
    u, v = along(yy(-0.62), yy(-0.30))
    m.box((0.24, u, 0.42), (0.47, v, 0.62), U, 0.03, tint=CAST)


def flank(m):
    """Everything outside at x > 0; the other side is its mirror image. +y is towards the middle of the coach. [4]"""
    side_frame(m)
    for s in (-1, 1):
        axle_box(m, s)
    # Air spring: a wide and flat bellows of rubber between two plates, on the low part of the frame
    m.cyl((MID, 0, 0.56), (MID, 0, 0.64), 0.17, U, 18, tint=CAST)
    m.lathe([(0.17, 0.640), (0.27, 0.642), (0.305, 0.665), (0.322, 0.715), (0.312, 0.770), (0.280, 0.800), (0.20, 0.812)], "rubber", (MID, 0, 0), (0, 0, 1), 24, 60)
    m.cyl((MID, 0, 0.810), (MID, 0, 0.99), 0.24, U, 16, tint=CAST)
    # The long damper against hunting, from an arm of the body to the frame. It lies outside.
    a, b = V(1.31, 0.53, 0.580), V(1.31, -0.46, 0.500)
    d, n = unit(b - a), float(np.linalg.norm(b - a))
    m.lathe([(0, 0.02), (0.022, 0.02), (0.022, 0.13), (0.050, 0.135), (0.053, 0.145), (0.053, 0.555), (0.041, 0.565), (0.041, 0.865), (0.022, 0.87), (0.022, n - 0.02), (0, n - 0.02)], U, a, d, 14, 30, tint=DAMPER)
    for p in (a, b):
        m.lathe([(0, -0.050), (0.040, -0.050), (0.040, 0.050), (0, 0.050)], U, p, (0, 0, 1), 10, tint=CAST)
    arm = [(-0.08, 0.985), (-0.08, 0.857), (0.18, 0.857), (0.239, 0.818), (0.357, 0.694), (0.468, 0.628), (0.500, 0.510), (0.588, 0.510), (0.594, 0.687), (0.522, 0.772), (0.522, 0.985)]
    m.prism(arm[::-1], U, (1.225, 0, 0), (0, 1, 0), (0, 0, 1), 0.030, tint=ARM)
    m.box((1.24, 0.47, 0.520), (1.35, 0.585, 0.534), U, tint=ARM)
    m.box((1.24, 0.47, 0.626), (1.35, 0.585, 0.640), U, tint=ARM)
    m.box((1.10, 0.10, 0.93), (1.23, 0.52, 0.985), U, tint=ARM)
    # Its holder at the frame
    m.box((1.07, -0.53, 0.40), (1.35, -0.505, 0.66), U, tint=FRAME)
    for z in (0.438, 0.548):
        m.box((1.07, -0.52, z), (1.35, -0.42, z + 0.014), U, tint=FRAME)
    # Hose from the body to the frame, a cable, and a thin pipe along the lower edge
    m.box((1.17, -0.235, 0.875), (1.25, -0.155, 0.925), U, 0.006, tint=CAST)
    m.cable([(1.21, -0.20, 0.88), (1.33, -0.175, 0.72), (1.375, -0.166, 0.52), (1.36, -0.25, 0.40), (1.27, -0.42, 0.375), (1.15, -0.51, 0.40), (1.08, -0.535, 0.55)], 0.013, "rubber", 6, 14)
    m.cable([(1.12, 0.83, 0.93), (1.13, 0.80, 0.66), (1.13, 0.835, 0.585), (1.13, 0.87, 0.62), (1.09, 0.875, 0.72)], 0.009, "rubber", 5, 9)
    m.tube([(1.115, 0.48, 0.468), (1.115, 0.337, 0.385), (1.115, 0.232, 0.338), (1.115, -0.303, 0.345)], 0.008, U, 5, tint=CAST)
    # Magnetic brake above the rail: a row of poles between two wedges, hanging from cylinders
    for i in range(8):
        m.box((0.700, -0.396 + 0.1 * i, 0.100), (0.800, -0.304 + 0.1 * i, 0.225), U, tint=CAST)
    m.box((0.712, -0.40, 0.112), (0.788, 0.40, 0.238), U, tint=FRAME)
    for s in (-1, 1):
        wedge = [(0.40, 0.100), (0.63, 0.142), (0.63, 0.152), (0.54, 0.185), (0.54, 0.238), (0.40, 0.238)]
        m.prism([(s * y, z) for y, z in wedge], U, (0.705, 0, 0), (0, 1, 0), (0, 0, 1), 0.090, tint=CAST)
        m.lathe([(0.030, 0.24), (0.042, 0.27), (0.030, 0.335), (0.042, 0.345), (0.034, 0.36), (0.034, 0.46)], U, (0.75, s * 0.474, 0), (0, 0, 1), 10, 30, tint=CAST)


def frame(m):
    flank(m)
    c = Mesh()
    c.faces = list(m.faces)
    m.extend(c, MIRROR_X)
    # Beams across between the wheels, and the pivot
    for s in (-1, 1):
        y0, y1 = along(s * 0.18, s * 0.40)
        m.box((-0.92, y0, 0.40), (0.92, y1, 0.555), U, 0.02, tint=FRAME)
    m.box((-0.30, -0.20, 0.45), (0.30, 0.20, 0.70), U, 0.02, tint=CAST)
    m.cyl((0, 0, 0.70), (0, 0, 1.0), 0.11, U, 12, tint=CAST)


def grease(m):
    """Only at the first axle of the driving trailer, on both sides: what greases the flanges of the wheels. Places from [6], from the pivot."""
    half = Mesh()
    line = [(-1.95, 0.785), (-1.95, 0.560), (-1.86, 0.455), (-1.60, 0.455), (-1.47, 0.560), (-1.47, 0.785)]
    half.prism(line, U, (0.98, 0, 0), (0, 1, 0), (0, 0, 1), 0.24, 0.015, tint=(0.018, 0.018, 0.019))
    half.lathe([(0.045, 0), (0.045, 0.03), (0.036, 0.04), (0, 0.04)], U, (1.09, -1.80, 0.785), (0, 0, 1), 12, tint=(0.10, 0.10, 0.10))
    # The tank of the grease
    silver = (0.50, 0.50, 0.49, 0.9)
    half.lathe([(0, 0), (0.060, 0.005), (0.080, 0.03), (0.080, 0.36), (0.060, 0.385), (0, 0.39)], U, (1.235, -1.15, 0.580), (0, 1, 0), 18, 40, tint=silver)
    for d in (0.05, 0.33):
        half.lathe([(0.083, 0), (0.086, 0.004), (0.086, 0.020), (0.083, 0.024)], U, (1.235, -1.15 + d, 0.580), (0, 1, 0), 18, 40, tint=(0.25, 0.25, 0.25, 0.8))
    half.box((1.09, -1.10, 0.49), (1.20, -0.82, 0.52), U, 0.004, tint=FRAME)
    half.box((1.10, -0.98, 0.655), (1.24, -0.90, 0.690), U, 0.004, tint=(0.35, 0.22, 0.05, 0.6))
    half.tube([(1.17, -0.94, 0.68), (1.17, -0.94, 0.74), (1.17, -1.18, 0.75), (1.17, -1.28, 0.62)], 0.007, U, 5, tint=silver)
    half.cable([(1.24, -1.15, 0.58), (1.26, -1.22, 0.52), (1.24, -1.26, 0.44)], 0.010, "rubber", 5, 7)
    # A box for the cables, with a warning sign
    box = [(-0.74, 0.545), (-0.63, 0.495), (-0.52, 0.700), (-0.63, 0.755)]
    half.prism(box, U, (1.10, 0, 0), (0, 1, 0), (0, 0, 1), 0.13, 0.008, tint=(0.018, 0.018, 0.019))
    half.add([V(1.2306, -0.680, 0.585), V(1.2306, -0.585, 0.605), V(1.2306, -0.645, 0.680)], U, tint=(0.70, 0.36, 0.01))
    m.extend(half)
    m.extend(half, MIRROR_X)
