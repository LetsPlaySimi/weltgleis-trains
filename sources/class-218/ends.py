"""Buffers, coupling, hoses, steps and plough at the ends, and what hangs below the body. Places from [3] and [4] in measures.py."""
import math
import numpy as np
from body import both, front_y, width
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.060, 0.061, 0.063), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
CAST, STEEL, ALU = (0.050, 0.051, 0.053), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
SKIN = (0.045, 0.046, 0.048)
PLANE = -7.640  # the front of the frame
FRAME = (0.065, 0.075, 0.082)  # about the grey of the painted frame


def bolt(m, p, axis, r=0.014, h=0.012, tint=STEEL):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


def grating(m, a, b, z, fields, saws, pitch=(0.044, 0.036), r=0.016):
    """Sheet to step on, from corner a to corner b (x, y), top at z. Its holes are pressed upwards and have teeth, so that no shoe slips.

    fields: (x0, y0, x1, y1), each filled with rows of holes, every second row moved by half a hole.
    saws: lines ((x, y), (x, y)) along which the edge of the sheet stands up as a saw. Sizes from [3].
    """
    m.add([V(a[0], a[1], z), V(b[0], a[1], z), V(b[0], b[1], z), V(a[0], b[1], z)], "tread")
    turn = np.arange(6) * math.pi / 3
    for x0, y0, x1, y1 in fields:
        rows = max(1, int((y1 - y0) / pitch[1] + 1e-6))
        for j in range(rows):
            y = (y0 + y1) / 2 + (j - (rows - 1) / 2) * pitch[1]
            n = max(1, int((x1 - x0) / pitch[0] + 1e-6)) - j % 2
            for i in range(n):
                c = V((x0 + x1) / 2 + (i - (n - 1) / 2) * pitch[0], y, z)
                foot = [c + V(r * 1.18 * math.cos(t), r * 1.18 * math.sin(t), 0) for t in turn]
                rim = [c + V(r * math.cos(t), r * math.sin(t), 0.0065 if k % 2 else 0.002) for k, t in enumerate(turn)]
                for k in range(6):
                    q = (k + 1) % 6
                    m.add([foot[k], foot[q], rim[q], rim[k]], "tread")
                m.add([V(p[0], p[1], z + 0.002) for p in rim], "hole")
    for p, q in saws:
        p, q = V(*p, z - 0.002), V(*q, z - 0.002)
        n = max(1, round(np.linalg.norm(q - p) / 0.015))
        for i in range(n):
            t = [p + (q - p) * i / n, p + (q - p) * (i + 1) / n, p + (q - p) * (i + 0.5) / n + V(0, 0, 0.0105)]
            m.add(t, "tread")
            m.add(t[::-1], "tread")


def hoses(m):
    """x > 0: main pipe and brake pipe with their taps"""
    # Yellow taps outside, red ones inside
    for hx, c in ((0.545, YELLOW), (0.405, RED)):
        o = V(hx, -9.10, 1.08)
        m.cyl(o + V(0, 0.06, 0), o + V(0, -0.03, 0), 0.032, U, 12, tint=DARK, bevel=0.006)
        m.cyl(o + V(0, -0.02, 0.05), o + V(0, -0.045, -0.09), 0.027, U, 12, tint=DARK, bevel=0.005)
        m.cyl(o + V(-0.045, -0.02, 0), o + V(0.045, -0.02, 0), 0.022, U, 10, tint=DARK, bevel=0.004)
        m.box(o + V(-0.066, -0.035, -0.05), o + V(-0.056, -0.015, 0.125), U, 0.002, tint=c)
        m.cyl(o + V(0, -0.043, -0.085), o + V(0, -0.05, -0.12), 0.025, U, 10, tint=ALU)
        path = bezier([o + V(0, -0.05, -0.11), o + V(0.01, -0.13, -0.32), o + V(-0.02, -0.10, -0.50), o + V(-0.09, -0.01, -0.45)], 12)
        m.tube(path, 0.0215, "rubber", 8, caps=False)
        e = path[-1]
        m.cyl(e, e + V(-0.05, 0.03, 0.015), 0.026, U, 9, tint=DARK, bevel=0.007)
        m.box(e + V(-0.074, 0.012, -0.012), e + V(-0.045, 0.040, 0.030), U, 0.007, tint=c)
    # Plate that carries the pipes, with pipes leading away from it
    m.box((0.30, -9.02, 0.855), (0.66, -8.96, 1.255), U, 0.008, tint=GREY)
    m.box((0.34, -9.035, 1.18), (0.66, -9.015, 1.24), U, 0.004, tint=GREY)
    for p in ((0.335, 1.20), (0.335, 0.90), (0.62, 0.90), (0.42, 1.21), (0.55, 1.21)):
        bolt(m, (p[0], -9.02 if p[1] < 1.2 or p[0] < 0.34 else -9.035, p[1]), (0, -1, 0), 0.017, 0.013)
    for d in (0.0, 0.055):
        m.tube(rounded_path([(0.55 - d, -8.99, 1.23), (0.55 - d, -8.99, 1.325 - d * 0.3), (0.10, -8.93, 1.325 - d * 0.3)], 0.07), 0.013, U, 8, tint=GREY)


def bezier(p, n):
    p = np.array(p)
    t = np.linspace(0, 1, n + 1)[:, None]
    return (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t**2 * (1 - t) * p[2] + t**3 * p[3]


def rounded_path(points, r, n=3):
    """A path in space with round corners."""
    P = [np.array(p, float) for p in points]
    out = [P[0]]
    for a, p, b in zip(P, P[1:], P[2:]):
        u, v = unit(a - p), unit(b - p)
        k = min(r, np.linalg.norm(a - p) * 0.49, np.linalg.norm(b - p) * 0.49)
        for t in np.linspace(0, 1, n + 1):
            out.append((1 - t) ** 2 * (p + u * k) + 2 * t * (1 - t) * p + t * t * (p + v * k))
    return out + [P[-1]]


def middle(m):
    # Hook
    hook = rounded([(-8.95, 1.09), (-9.14, 1.09), (-9.20, 1.15), (-9.245, 1.15), (-9.275, 1.07), (-9.23, 0.99), (-9.12, 0.965), (-8.95, 0.985)], [0, 0.03, 0.02, 0.03, 0.05, 0.05, 0.05, 0], 3)
    m.prism(hook, U, (-0.027, 0, 0), (0, 1, 0), (0, 0, 1), 0.054, 0.008, tint=CAST, smooth=50)
    # Screw coupling, hung up
    y = -9.165
    m.cyl((-0.085, y, 1.035), (0.085, y, 1.035), 0.026, U, 12, tint=CAST, bevel=0.005)
    for s in (-1, 1):
        link = rounded([(-0.036, 0.0), (0.036, 0.0), (0.028, 0.10), (0.024, 0.36), (0.040, 0.46), (-0.040, 0.46), (-0.024, 0.36), (-0.028, 0.10)], [0.03, 0.03, 0.03, 0.03, 0.035, 0.035, 0.03, 0.03], 3)
        m.prism(link, U, (s * 0.07 - 0.012, y - 0.0, 0.61), (0, 1, 0), (0, 0, 1), 0.024, 0.005, tint=CAST, smooth=50)
    m.cyl((-0.12, y, 0.645), (0.13, y, 0.645), 0.027, U, 12, tint=STEEL)
    m.cyl((-0.10, y, 0.645), (-0.045, y, 0.645), 0.042, U, 12, tint=CAST, bevel=0.006)
    m.cyl((0.045, y, 0.645), (0.10, y, 0.645), 0.042, U, 12, tint=CAST, bevel=0.006)
    m.tube(rounded_path([(0.115, y, 0.645), (0.135, y - 0.02, 0.80), (0.15, y - 0.01, 0.97), (0.225, y + 0.02, 0.97), (0.235, y + 0.01, 0.80), (0.21, y, 0.63)], 0.05), 0.022, U, 9, tint=CAST)
    m.box((-0.012, y - 0.015, 0.36), (0.012, y + 0.012, 0.64), U, 0.005, tint=CAST)


def hook_plate(m):
    """The strong plate with bolts that the hook comes out of [4]"""
    y = PLANE
    line = rounded([(-0.20, 0.93), (0.20, 0.93), (0.24, 1.02), (0.24, 1.21), (0.12, 1.25), (-0.12, 1.25), (-0.24, 1.21), (-0.24, 1.02)], 0.02, 2)
    m.prism(line, U, (0, y + 0.02, 0), (1, 0, 0), (0, 0, 1), 0.05, 0.0, tint=CAST)
    for s in (-1, 1):
        for z in (1.00, 1.06, 1.12, 1.19):
            bolt(m, (s * 0.195, y - 0.03, z), (0, -1, 0), 0.020, 0.016, CAST)


def platform(m):
    """x > 0: the narrow step along the front above the buffers, with the post for a flag at its end [3], [4]"""
    xs = np.linspace(0, 1.26, 9)
    z = 1.500
    a = [V(x, front_y(x, 1.45) + 0.01, z) for x in xs] + [V(1.36, -7.36, z), V(1.395, -7.22, z)]
    b = [V(x, front_y(x, 1.45) - 0.20, z) for x in xs] + [V(1.49, -7.58, z), V(1.53, -7.22, z)]
    low = V(0, 0, -0.050)
    for i in range(len(a) - 1):
        m.add([b[i], b[i + 1], a[i + 1], a[i]], "tread")
        m.add([b[i] + low, b[i + 1] + low, b[i + 1], b[i]], U, tint=FRAME)
        m.add([a[i] + low, a[i + 1] + low, b[i + 1] + low, b[i] + low], U, tint=DARK)
    m.add([b[-1] + low, a[-1] + low, a[-1], b[-1]], U, tint=FRAME)
    for x0, x1 in ((0.03, 0.60), (0.64, 1.22)):
        y = front_y(x1, 1.45) - 0.17
        grating(m, (x0, y), (x1, y + 0.13), z + 0.002, [(x0 + 0.01, y + 0.01, x1 - 0.01, y + 0.13)], [], pitch=(0.050, 0.050))
    for x in (0.30, 0.90):
        y = front_y(x, 1.35)
        m.prism([(y - 0.17, z - 0.05), (y, z - 0.05), (y, z - 0.19)], U, (x, 0, 0), (0, 1, 0), (0, 0, 1), 0.012, tint=FRAME)
    m.cyl((1.455, -7.50, z), (1.455, -7.50, z + 0.17), 0.010, U, 8, tint=DARK)
    m.box((1.425, -7.53, z + 0.16), (1.485, -7.47, z + 0.24), U, 0.007, tint=(0.35, 0.33, 0.30))
    # Holders of tail signals
    c = V(0.52, front_y(0.52, 1.37), 1.36)
    m.box(c + V(-0.03, -0.035, -0.05), c + V(0.03, 0.02, 0.06), U, 0.008, tint=(0.50, 0.50, 0.48))


def buffer(m):
    """x > 0: round buffers, with a step on top"""
    x, z, e = 0.875, BUFFER_Z, -LENGTH / 2
    p = PLANE + 0.03
    m.prism(rect(-0.19, -0.17, 0.19, 0.17, 0.03, 3), U, (x, p, z), (1, 0, 0), (0, 0, 1), 0.055, 0.0, tint=FRAME, back=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(m, (x + sx * 0.155, p - 0.055, z + sz * 0.135), (0, -1, 0), 0.017, 0.016)
    d = p - 0.055 - e
    m.lathe([(0.125, 0), (0.125, 0.03), (0.112, 0.045), (0.112, d * 0.62), (0.118, d * 0.64), (0.118, d * 0.68), (0.090, d * 0.70), (0.090, d - 0.06), (0.13, d - 0.046), (0.215, d - 0.034), (0.225, d - 0.028), (0.225, d - 0.010), (0.215, d - 0.002)], U, (x, p - 0.055, z), (0, -1, 0), 30, 30, tint=CAST)
    # Step above it and the bracket for the coupling of a neighbour
    zt = z + 0.245
    yf = PLANE - 0.005
    m.box((x - 0.19, yf - 0.20, zt), (x + 0.19, yf, zt + 0.020), U, 0.0, tint=FRAME)
    m.box((x - 0.19, yf - 0.204, zt - 0.005), (x + 0.19, yf - 0.198, zt + 0.022), U, 0.0, tint=(0.50, 0.28, 0.01))
    for sx in (-0.18, 0.17):
        m.box((x + sx, yf - 0.19, zt - 0.05), (x + sx + 0.012, yf, zt), U, 0.0, tint=FRAME)
    # Socket of the train line, outside, with its thick cable that hangs down to the inside
    m.box((1.20, yf - 0.20, 1.16), (1.36, yf + 0.04, 1.33), U, 0.015, tint=DARK)
    m.cyl((1.28, yf - 0.10, 1.17), (1.28, yf - 0.12, 1.04), 0.060, U, 14, tint=CAST, bevel=0.01)
    m.cable([(1.28, yf - 0.12, 1.05), (1.30, yf - 0.16, 0.78), (1.24, yf - 0.20, 0.52), (1.08, yf - 0.20, 0.42), (0.90, yf - 0.16, 0.50), (0.78, yf - 0.06, 0.74), (0.74, yf + 0.02, 0.90)], 0.030, "rubber", 8, 18)


def corner_steps(m):
    """x > 0: the steps of the shunter below the corner [3]"""
    for z, x0, x1 in ((0.800, 1.12, 1.42), (0.430, 1.12, 1.46)):
        m.box((x0, -7.72, z - 0.030), (x1, -7.42, z), U, 0.0, tint=SKIN)
        m.box((x1 - 0.001, -7.72, z - 0.032), (x1 + 0.004, -7.42, z + 0.003), "metal")
        grating(m, (x0, -7.72), (x1, -7.42), z + 0.0015, [(x0 + 0.03, -7.70, x1 - 0.015, -7.44)], [((x1, -7.72), (x1, -7.42))], pitch=(0.046, 0.048))
    for y in (-7.705, -7.445):
        m.box((1.14, y - 0.012, 0.41), (1.19, y + 0.012, 0.95), U, 0.0, tint=SKIN)


def plough(m):
    """x > 0: the blade in front of the wheels, which comes to a point in the middle [4]"""
    us = np.linspace(0, 1, 8)
    lo = lambda u, d: V(1.20 * u, -7.62 + 0.42 * u**1.6 + d, 0.155 + 0.03 * max(0, u - 0.8) * 5)
    hi = lambda u, d: V(1.20 * u, -7.44 + 0.36 * u**1.6 + d, 0.520 - 0.05 * u)
    at = lambda u, v, d=0.0: lo(u, d) + (hi(u, d) - lo(u, d)) * v + V(0, 0.05 * math.sin(math.pi * v), 0)
    vs = np.linspace(0, 1, 5)
    m.grid([[at(u, v) for v in vs] for u in us], U, tint=SKIN)
    m.grid([[at(u, v, 0.014) for v in vs] for u in us], U, tint=SKIN, flip=True)
    m.grid([[at(u, 1.0), at(u, 1.0, 0.014)] for u in us], U, tint=SKIN)
    m.grid([[at(1.0, v), at(1.0, v, 0.014)] for v in vs], U, tint=SKIN, flip=True)
    for x in (0.18, 0.80):
        m.box((x, -7.42, 0.40), (x + 0.05, -7.25, 0.95), U, 0.0, tint=GREY)


def ladder(m, y0, y1):
    """x > 0: the steps below a door, in front of the springs of the bogie [3]"""
    w = SIDE - 0.02
    for y in (y0, y1):
        m.box((w - 0.055, y - 0.012, 0.525), (w - 0.005, y + 0.012, BOTTOM + 0.06), U, 0.0, tint=SKIN)
    for z in (0.960, 0.545):
        m.box((w - 0.20, y0, z - 0.026), (w - 0.002, y1, z), U, 0.0, tint=SKIN)
        m.box((w - 0.002, y0 + 0.01, z - 0.028), (w + 0.002, y1 - 0.01, z + 0.002), "metal")
        grating(m, (w - 0.19, y0 + 0.01), (w - 0.002, y1 - 0.01), z + 0.0015, [(w - 0.18, y0 + 0.02, w - 0.01, y1 - 0.02)], [], pitch=(0.048, 0.050))


def below(m):
    """Between the bogies: the tank for the fuel with the batteries, and an air tank that lies across [3]"""
    sec = [(0.0, 0.215), (1.02, 0.215), (1.20, 0.270), (1.40, 0.420), (1.44, 0.60), (1.44, 1.10), (0.0, 1.10)]
    line = [(-x, z) for x, z in sec[-2:0:-1]] + sec[1:-1]
    m.prism(line, U, (0, 1.685, 0), (1, 0, 0), (0, 0, 1), 2.566, 0.0, tint=GREY)
    for y in (1.690, 0.42, -0.872):
        m.prism([(x * 1.006, z - (0.005 if z < 0.5 else 0)) for x, z in line], U, (0, y, 0), (1, 0, 0), (0, 0, 1), 0.016, tint=GREY)
    for s in (1, -1):
        a = Mesh()
        # The lid of the batteries in the upper half of the side
        a.box((1.438, -0.84, 0.62), (1.452, 1.62, 1.085), U, 0.0, tint=(0.052, 0.053, 0.055))
        for y in (-0.70, 1.48):
            a.cyl((1.450, y, 1.02), (1.464, y, 1.02), 0.030, U, 14, tint=CAST)
        for y in (-0.55, 0.30, 1.10):
            a.box((1.450, y, 0.64), (1.466, y + 0.10, 0.665), U, tint=ALU)
        a.lathe([(0.385, 0.0), (0.385, 0.90), (0.36, 0.96), (0.28, 1.015), (0.14, 1.045), (0.0, 1.05)], U, (0.30, -1.363, 0.725), (1, 0, 0), 30, 40, tint=DARK)
        a.box((1.12, -1.53, 0.98), (1.30, -1.20, BOTTOM + 0.04), U, 0.01, tint=DARK)
        a.cyl((1.0, -1.363, 0.36), (1.0, -1.363, 0.27), 0.022, U, 8, tint=RED)
        for z, x, r in ((1.10, 1.30, 0.022), (1.06, 1.33, 0.014)):
            a.tube([(x, -2.0, z), (x, -0.9, z)], r, U, 7, tint=DARK)
            a.tube([(x, 1.7, z), (x, 2.3, z)], r, U, 7, tint=DARK)
        ladder(a, -5.985, -5.500)
        ladder(a, 4.110, 4.740)
        # Machines under the floor, half hidden: gearbox and shafts
        m.extend(a, None if s > 0 else TURN)
    m.box((-0.55, -1.95, 0.50), (0.55, -0.95, BOTTOM), U, 0.05, tint=DARK)
    m.box((-0.50, 1.70, 0.55), (0.50, 2.05, BOTTOM), U, 0.05, tint=DARK)
    for y0, y1 in ((-4.0, -1.9), (2.0, 4.0)):
        m.cyl((0, y0, 0.56), (0, y1, 0.60), 0.085, U, 14, tint=CAST)


def buffer_faces(m):
    """What other buffers have rubbed bright: a picture of its own, a half for each side."""
    for s, half in ((1, 0.0), (-1, 0.5)):
        ring = circle(0, 0, 0.215, 30)
        m.add([V(s * 0.875 + p[0], -LENGTH / 2, BUFFER_Z + p[1]) for p in ring], "buffer",
              uv=[(half + (p[0] + 0.225) / 0.45 / 2, (p[1] + 0.225) / 0.45) for p in ring])


def end(m):
    """One end, y < 0"""
    for part in (platform, corner_steps, buffer, plough):
        both(m, part)
    buffer_faces(m)
    hook_plate(m)
    a = Mesh()
    both(a, hoses)
    middle(a)
    m.extend(a, move(y=1.315))
