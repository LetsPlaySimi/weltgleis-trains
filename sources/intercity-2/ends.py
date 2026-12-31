"""Buffers, coupling, hoses and sockets at the ends, and what hangs below the body beside the bogies. Places from [2] and [3] in measures.py.

[5] https://commons.wikimedia.org/wiki/File:050.16a_Bf_Lr,_DBpbzf.jpg, a new driving trailer at the factory.
"""
import math
import numpy as np
from measures import *
from shapes import *
from shell import ALU, BLACK, DARK, GREY, STEEL, U

CAST = (0.055, 0.056, 0.058)
GREEN, WHITE = (0.05, 0.30, 0.08), (0.5, 0.5, 0.47)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
FRONT, PLATE = (0.115, 0.125, 0.130), (0.055, 0.057, 0.060)  # [5] cladding of the driving trailer and faces of its buffers
_FACE = [(-0.327, -0.172), (0.327, -0.172), (0.322, 0.120), (0.240, 0.145), (-0.155, 0.172)]  # [3] lower and wider towards the middle
HIGH, WIDTH = 1.06, 0.875  # places of the buffers: standard for the gauge of 1.435 m


def both(m, build, *args):
    a = Mesh()
    build(a, *args)
    m.extend(a)
    m.extend(a, MIRROR_X)


def bolt(m, p, axis, r=0.014, h=0.012, tint=STEEL):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


def bezier(p, n):
    p = np.array(p)
    t = np.linspace(0, 1, n + 1)[:, None]
    return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t**2 * (1 - t) * p[2] + t**3 * p[3]


def buffer(m, face, wall):
    """x > 0, pointing to -y. `face` and `wall` are positive distances from the middle."""
    x, z = WIDTH, HIGH
    m.prism(rect(-0.20, -0.17, 0.20, 0.17, 0.03, 2), U, (x, -wall + 0.02, z), (1, 0, 0), (0, 0, 1), 0.035, tint=GREY, back=False)
    # A round sleeve with its ring; the front of the driving trailer has the same [2], [3]
    m.lathe([(0.128, 0), (0.128, 0.05), (0.112, 0.055), (0.112, face - wall - 0.075), (0.122, face - wall - 0.070), (0.122, face - wall - 0.045), (0.09, face - wall - 0.040)], U, (x, -wall, z), (0, -1, 0), 18, 30, tint=CAST)
    m.lathe([(0.085, 0), (0.085, 0.14)], U, (x, -face + 0.16, z), (0, -1, 0), 12, tint=STEEL)
    head = rounded(_FACE, 0.045, 3)
    m.prism(head, U, (x, -face + 0.034, z), (1, 0, 0), (0, 0, 1), 0.033, 0.008, tint=PLATE, smooth=40)


def hoses(m, wall, socket=True):
    """x > 0: two brake pipes with their taps, and the cable for the train line."""
    for hx, c in ((0.52, RED), (0.38, RED)):
        o = V(hx, -wall - 0.02, 0.97)
        m.cyl(o + V(0, 0.10, 0), o + V(0, -0.03, 0), 0.030, U, 8, tint=CAST)
        m.cyl(o + V(0, -0.02, 0.05), o + V(0, -0.045, -0.09), 0.026, U, 8, tint=CAST)
        m.box(o + V(-0.052, -0.035, -0.03), o + V(-0.042, -0.015, 0.12), U, tint=c)
        path = bezier([o + V(0, -0.045, -0.08), o + V(0.03, -0.15, -0.33), o + V(-0.02, -0.14, -0.62), o + V(-0.12, -0.02, -0.50)], 8)
        m.tube(path, 0.0205, "rubber", 6, caps=False)
        e = path[-1]
        m.box(e + V(-0.06, -0.022, -0.02), e + V(0.02, 0.03, 0.05), U, 0.007, tint=CAST)
    if not socket:
        return
    # Socket on its holder
    m.box((1.09, -wall + 0.04, 0.74), (1.16, -wall + 0.06, 0.98), U, tint=DARK)
    m.box((1.06, -wall - 0.06, 0.60), (1.19, -wall + 0.14, 0.76), U, 0.012, tint=DARK)
    m.add([V(1.10, -wall - 0.061, 0.65), V(1.15, -wall - 0.061, 0.65), V(1.125, -wall - 0.061, 0.70)], U, tint=YELLOW)


def coupling(m, wall):
    """Hook and screw coupling. The part to hang in is hung up."""
    m.box((-0.24, -wall - 0.005, 0.90), (0.24, -wall + 0.10, 1.20), U, 0.008, tint=CAST)
    hook = rounded([(0.0, 1.10), (-0.17, 1.10), (-0.23, 1.16), (-0.275, 1.16), (-0.305, 1.08), (-0.26, 1.00), (-0.15, 0.975), (0.0, 0.995)], [0, 0.03, 0.02, 0.03, 0.05, 0.05, 0.05, 0], 2)
    m.prism([(-wall + p[0], p[1]) for p in hook], U, (-0.027, 0, 0), (0, 1, 0), (0, 0, 1), 0.054, tint=CAST, smooth=50)
    y = -wall - 0.18
    m.cyl((-0.085, y, 1.035), (0.085, y, 1.035), 0.026, U, 8, tint=CAST)
    for s in (-1, 1):
        m.box((s * 0.07 - 0.012, y - 0.028, 0.62), (s * 0.07 + 0.012, y + 0.028, 1.06), U, 0.007, tint=CAST)
    m.cyl((-0.12, y, 0.645), (0.13, y, 0.645), 0.030, U, 8, tint=CAST)
    m.tube([(0.115, y, 0.63), (0.12, y, 0.40), (0.07, y, 0.30), (0.0, y, 0.28), (-0.07, y, 0.30), (-0.12, y, 0.40), (-0.115, y, 0.63)], 0.021, U, 6, tint=CAST)
    m.box((-0.012, y - 0.015, 0.40), (0.012, y + 0.012, 0.64), U, tint=CAST)


def sockets(m, wall, z=1.32):
    """x > 0: boxes for the cables between the coaches, with handrail and step for the shunter."""
    m.box((0.93, -wall - 0.075, z + 0.02), (1.09, -wall, z + 0.27), U, 0.012, tint=GREY)
    m.box((0.95, -wall - 0.088, z + 0.05), (1.07, -wall - 0.074, z + 0.15), U, 0.007, tint=DARK)
    m.cable([(1.01, -wall - 0.06, z + 0.03), (1.02, -wall - 0.11, z - 0.10), (0.90, -wall - 0.10, z - 0.28), (0.72, -wall - 0.03, z - 0.24)], 0.014, "rubber", 5, 7)
    m.tube([(1.24, -wall, z + 0.62), (1.24, -wall - 0.07, z + 0.60), (1.24, -wall - 0.07, z + 0.08), (1.24, -wall, z + 0.06)], 0.014, U, 6, tint=GREY)


def shunter(m, wall):
    """x > 0: step and handle at the corner."""
    x = 1.26
    for y in (-wall + 0.06, -wall + 0.30):
        m.box((x - 0.02, y, 0.47), (x + 0.02, y + 0.018, SOLE), U, tint=GREY)
    m.box((x - 0.16, -wall + 0.05, 0.455), (x + 0.03, -wall + 0.33, 0.475), U, tint=ALU)
    m.tube([(1.30, -wall + 0.60, SOLE), (1.30, -wall + 0.60, 0.84), (1.30, -wall + 0.84, 0.84), (1.30, -wall + 0.84, SOLE)], 0.013, U, 6, tint=ALU)


def coach_end(m):
    """The end at -y of a coach."""
    wall = END
    m.box((-1.33, -wall + 0.02, 0.86), (1.33, -wall + 0.30, SOLE + 0.02), U, 0.012, tint=GREY)
    m.box((-1.20, -wall - 0.012, 0.88), (1.20, -wall + 0.03, 1.21), U, 0.010, tint=GREY)
    both(m, buffer, BUFFER, wall)
    both(m, hoses, wall)
    both(m, sockets, wall)
    both(m, shunter, wall)
    coupling(m, wall)


def trailer_front(m):
    """In the opening of the hood: the end of the frame with its beams, sockets and hoses. [3]"""
    wall = 13.22
    m.box((-0.66, -wall + 0.015, 0.58), (0.66, -wall + 0.40, 1.40), U, tint=DARK)
    m.box((-0.66, -12.90, 0.36), (0.66, -12.60, 0.60), U, tint=DARK)
    # The sides and the ceiling of the opening
    for x in (-1, 1):
        a, b = sorted((x * 0.612, x * 0.66))
        m.box((a, -13.46, 0.60), (b, -wall + 0.02, 1.30), U, tint=DARK)
    m.box((-0.64, -13.37, 1.345), (0.64, -wall + 0.02, 1.40), U, tint=DARK)
    for z0, z1 in ((1.105, 1.175), (0.945, 1.005)):
        m.box((-0.285, -wall - 0.05, z0), (0.285, -wall + 0.03, z1), U, 0.008, tint=GREY)
        for x in (-0.23, 0.23):
            bolt(m, (x, -wall - 0.05, (z0 + z1) / 2), (0, -1, 0), 0.014, 0.010)
    for x in (-0.30, 0.30):
        m.box((x - 0.03, -wall - 0.02, 0.50), (x + 0.03, -wall + 0.03, 1.33), U, 0.006, tint=GREY)
    for x in (-1, 1):
        a, b = sorted((x * 0.335, x * 0.535))
        m.box((a, -wall - 0.06, 0.92), (b, -wall + 0.02, 1.29), U, 0.010, tint=GREY)
        for c, t in ((0.382, YELLOW), (0.480, WHITE)):
            # Sockets with their lids
            m.prism(rounded([(-0.037, 1.115), (0.037, 1.115), (0.040, 1.250), (-0.040, 1.250)], [0.022, 0.022, 0.006, 0.006], 2), U, (x * c, -wall - 0.060, 0), (1, 0, 0), (0, 0, 1), 0.050, 0.006, tint=t)
            m.cyl((x * c - 0.030, -wall - 0.085, 1.258), (x * c + 0.030, -wall - 0.085, 1.258), 0.009, U, 6, tint=STEEL)
        m.add([V(x * 0.480 - 0.026, -wall - 0.1105, 1.165), V(x * 0.480 + 0.026, -wall - 0.1105, 1.165), V(x * 0.480 + 0.026, -wall - 0.1105, 1.180), V(x * 0.480 - 0.026, -wall - 0.1105, 1.180)], U, tint=RED)
    both(m, buffer, FRONT_BUFFER, 13.44)
    both(m, hoses, wall + 0.05, False)
    coupling(m, wall + 0.02)


def box(m, wide=True):
    """At the rear, behind the bogie: a box as wide as the coach with lids on both sides, and what is to be read or turned there. [2], [3]"""
    m.box((-1.31, 11.80, 0.215), (1.31, 12.61, 0.80), U, 0.025, tint=GREY)
    m.box((-1.24, 11.62, 0.80), (1.24, 12.95, 0.95), U, 0.02, tint=DARK)
    for x in (-1, 1):
        a, b = sorted((x * 1.31, x * 1.328))
        m.box((a, 11.90, 0.36), (b, 12.24, 0.76), U, 0.008, tint=GREY)
        m.box((a, 12.32, 0.40), (b, 12.52, 0.72), U, 0.008, tint=DARK)
        for y in (11.93, 12.21):
            bolt(m, (x * 1.328, y, 0.56), (x, 0, 0), 0.012, 0.008)
        # The round lid of the hose for water, and a handle for the shunter
        m.lathe([(0.052, 0), (0.052, 0.03), (0.040, 0.036), (0, 0.036)], U, (x * 1.24, 11.70, 0.885), (x, 0, 0), 14, tint=ALU)
        m.tube([(x * 1.28, 12.44, SOLE), (x * 1.28, 12.44, 0.86), (x * 1.28, 12.66, 0.86), (x * 1.28, 12.66, SOLE)], 0.013, U, 6, tint=DARK)
    # The gauges of the brake: light plates with a dial, and signs in red and green
    for x in (-1, 1):
        for y0, y1 in ((11.82, 12.01), (12.03, 12.16)):
            a, b = sorted((x * 1.24, x * 1.318))
            m.box((a, y0, 0.795), (b, y1, 0.965), U, 0.006, tint=(0.40, 0.40, 0.40))
            c = (y0 + y1) / 2
            m.lathe([(0.036, 0), (0.036, 0.010), (0.030, 0.010), (0.030, 0.006), (0, 0.006)], U, (x * 1.318, c, 0.870), (x, 0, 0), 14, tint=WHITE)
            m.lathe([(0.006, 0.006), (0.006, 0.010), (0, 0.010)], U, (x * 1.318, c, 0.870), (x, 0, 0), 6, tint=BLACK)
        for y, z, c in ((11.85, 0.935, RED), (11.98, 0.935, GREEN), (11.85, 0.822, RED), (11.98, 0.822, RED)):
            m.lathe([(0.013, 0), (0.013, 0.004), (0, 0.004)], U, (x * 1.318, y, z), (x, 0, 0), 8, tint=c)


def boxes(m, s):
    """Pipes beside the bogie at the end s, and below the cab two air tanks across. [2], [3]"""
    if s < 0:
        for y, r in ((-12.10, 0.20), (-12.58, 0.16)):
            m.lathe([(0, 0), (r * 0.7, 0.01), (r, 0.08), (r, 2.12), (r * 0.7, 2.19), (0, 2.20)], U, (-1.10, y, 0.62), (1, 0, 0), 16, 40, tint=GREY)
            for x in (-0.7, 0.7):
                m.box((x - 0.02, y - r - 0.01, 0.62), (x + 0.02, y + r + 0.01, SOLE), U, tint=DARK)
    # Pipes along the coach above the bogie
    for x, z, r in ((0.95, 0.93, 0.02), (0.88, 0.94, 0.014), (-0.95, 0.93, 0.02)):
        y0, y1 = sorted((s * 8.3, s * 12.9))
        m.cyl((x, y0, z), (x, y1, z), r, U, 6, tint=DARK, caps=False)
