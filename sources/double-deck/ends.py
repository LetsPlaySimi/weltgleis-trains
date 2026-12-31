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
FRONT, PLATE = (0.135, 0.150, 0.165), (0.26, 0.275, 0.29)  # [5] cladding of the driving trailer and faces of its buffers
_FACE = [(-0.30, -0.17), (0.30, -0.17), (0.30, 0.17), (-0.13, 0.17)]  # [5] lower and wider towards the middle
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


def buffer(m, face, wall, cover):
    """x > 0, pointing to -y. `face` and `wall` are positive distances from the middle. `cover`: with the plastic hood of the driving trailer."""
    x, z = WIDTH, HIGH
    m.prism(rect(-0.20, -0.17, 0.20, 0.17, 0.03, 2), U, (x, -wall + 0.02, z), (1, 0, 0), (0, 0, 1), 0.035, tint=GREY, back=False)
    if cover:
        # A box around the buffer, of the shape of its face [5]
        big, small = (np.array(rounded([(p[0] * k, p[1] * k) for p in _FACE], 0.045, 3)) for k in (1.05, 1.0))
        rings = [[V(x + p[0], -y, z + p[1]) for p in q] for q, y in ((big, wall - 0.35), (big, wall + 0.08), (small, face - 0.055), (small * 0.93, face - 0.048))]
        m.grid(np.array(rings), U, closed_v=True, flip=True, tint=FRONT)
        m.add(rings[-1][::1], "hole")
    else:
        m.lathe([(0.115, 0), (0.115, 0.07), (0.092, 0.075), (0.092, 0.15)], U, (x, -wall, z), (0, -1, 0), 14, 30, tint=CAST)
    m.lathe([(0.085, 0), (0.085, 0.14)], U, (x, -face + 0.16, z), (0, -1, 0), 12, tint=STEEL)
    head = rounded(_FACE, 0.045, 4) if cover else rect(-0.225, -0.17, 0.225, 0.17, 0.07, 4)
    m.prism(head, U, (x, -face + 0.034, z), (1, 0, 0), (0, 0, 1), 0.033, 0.008, tint=PLATE if cover else CAST, smooth=40)


def faces(m, face):
    """What other buffers have rubbed bright: a picture of its own."""
    w = 0.215
    line = ccw(rect(-w, -0.16, w, 0.16, 0.057, 4))
    for s, half in ((1, 0.0), (-1, 0.5)):
        m.add([V(s * WIDTH + q[0], -face, HIGH + q[1]) for q in line], "buffer", uv=[(half + (q[0] + w) / (2 * w) / 2, (q[1] + 0.16) / 0.32) for q in line])


def hoses(m, wall):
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
    both(m, buffer, BUFFER, wall, False)
    faces(m, BUFFER)
    both(m, hoses, wall)
    both(m, sockets, wall)
    both(m, shunter, wall)
    coupling(m, wall)


def trailer_front(m):
    wall = 13.33
    m.box((-0.64, -wall + 0.015, 0.50), (0.64, -wall + 0.40, 1.33), U, tint=DARK)
    m.box((-0.64, -wall + 0.12, 0.40), (0.64, -wall + 0.40, 0.51), U, tint=DARK)  # behind the joint above the plough
    m.box((-0.62, -wall - 0.012, 1.10), (0.62, -wall + 0.03, 1.215), U, 0.008, tint=GREY)
    m.box((-0.62, -wall - 0.012, 0.86), (0.62, -wall + 0.03, 0.96), U, 0.008, tint=GREY)
    for x in (-0.47, 0.47):
        m.box((x - 0.03, -wall - 0.02, 1.12), (x + 0.03, -wall - 0.010, 1.22), U, tint=(0.5, 0.5, 0.47))
    both(m, buffer, FRONT_BUFFER, wall - 0.05, True)
    both(m, hoses, wall)
    coupling(m, wall)


def boxes(m, s):
    """What hangs beside the bogies, at the end s. [2], [3]"""
    # A box as wide as the coach behind the bogie, with doors at both sides, and two air tanks across
    if s > 0:
        m.box((-1.31, 11.77, 0.225), (1.31, 12.57, 0.95), U, 0.025, tint=GREY)
        for x in (-1, 1):
            a, b = sorted((x * 1.31, x * 1.328))
            m.box((a, 11.92, 0.42), (b, 12.24, 0.86), U, 0.008, tint=GREY)
            m.box((a, 12.32, 0.50), (b, 12.50, 0.80), U, 0.008, tint=DARK)
            for y in (11.95, 12.21):
                bolt(m, (x * 1.328, y, 0.64), (x, 0, 0), 0.012, 0.008)
            m.add([V(x * 1.3285, 12.02, 0.62), V(x * 1.3285, 12.14, 0.62), V(x * 1.3285, 12.08, 0.72)][::x], U, tint=YELLOW)
    else:
        for y, r in ((-12.10, 0.20), (-12.58, 0.16)):
            m.lathe([(0, 0), (r * 0.7, 0.01), (r, 0.08), (r, 2.12), (r * 0.7, 2.19), (0, 2.20)], U, (-1.10, y, 0.62), (1, 0, 0), 16, 40, tint=GREY)
            for x in (-0.7, 0.7):
                m.box((x - 0.02, y - r - 0.01, 0.62), (x + 0.02, y + r + 0.01, SOLE), U, tint=DARK)
        # Beside them the levers of the brake with its signs, red or green, and a handle [4]
        for x in (-1, 1):
            a, b = sorted((x * 1.18, x * 1.315))
            m.box((a, -12.36, 0.765), (b, -11.77, 0.965), U, 0.008, tint=GREY)
            a, b = sorted((x * 1.315, x * 1.322))
            m.box((a, -12.34, 0.78), (b, -12.13, 0.955), U, tint=DARK)
            for y, z, c in ((-12.19, 0.905, GREEN), (-12.28, 0.905, WHITE), (-12.235, 0.825, RED)):
                m.lathe([(0.022, 0), (0.022, 0.005), (0, 0.005)], U, (x * 1.322, y, z), (x, 0, 0), 10, tint=c)
            m.lathe([(0.026, 0), (0.026, 0.02), (0.012, 0.024), (0, 0.024)], U, (x * 1.315, -11.98, 0.865), (x, 0, 0), 10, tint=ALU)
    # Pipes along the coach above the bogie
    for x, z, r in ((0.95, 0.93, 0.02), (0.88, 0.94, 0.014), (-0.95, 0.93, 0.02)):
        y0, y1 = sorted((s * 8.3, s * 12.9))
        m.cyl((x, y0, z), (x, y1, z), r, U, 6, tint=DARK, caps=False)
