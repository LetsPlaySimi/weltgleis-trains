"""Buffers, coupling, hoses, steps and plough at the ends, and what hangs below the body. Places from [2] and [3] in measures.py."""
import math
import numpy as np
from body import both, face, on_slope, s_of, width
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
CAST, STEEL, ALU = (0.055, 0.056, 0.058), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
SKIN = (0.045, 0.046, 0.048)
DECK = 1.366  # upper edge of the gratings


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


def deck(m):
    """x > 0: the gratings to stand on in front of the lamps and around the corner [2], [3]"""
    x0, y0, x1, y1 = 0.500, -9.280, 1.200, -8.975
    xe = 1.310
    for a, b in (((x0, y0), (x1, y1)), ((x1, -9.195), (xe, -8.560))):
        m.box((a[0], a[1], DECK - 0.040), (b[0], b[1], DECK - 0.001), U, 0.0, tint=SKIN)
    grating(m, (x0, y0), (x1, y1), DECK, [(x0 + 0.02, y0 + 0.02, x1 - 0.01, y1 - 0.02)], [((x0, y0 + 0.001), (x1, y0 + 0.001)), ((x0 + 0.001, y0), (x0 + 0.001, y1))], pitch=(0.044, 0.044))
    grating(m, (x1, -9.195), (xe, -8.560), DECK, [(x1 + 0.005, -9.18, xe - 0.010, -8.60)], [((xe - 0.001, -9.195), (xe - 0.001, -8.560)), ((x1, -9.194), (xe, -9.194))], pitch=(0.044, 0.044))
    # Holder of a tail signal that hangs below the deck
    m.box((0.265, -9.02, 1.205), (0.325, -8.97, 1.325), U, 0.010, tint=(0.50, 0.50, 0.48))
    m.box((0.275, -9.028, 1.225), (0.315, -9.018, 1.285), U, tint=(0.35, 0.35, 0.34))
    # Brackets below
    for x in (0.56, 0.86, 1.15):
        m.prism([(-9.25, 1.327), (-8.96, 1.327), (-8.96, 1.20)], U, (x, 0, 0), (0, 1, 0), (0, 0, 1), 0.010, tint=SKIN)


def corner_steps(m):
    """x > 0: the steps for the shunter behind the buffer"""
    x0, x1 = 1.030, 1.325
    # Post at the front, and a loop to hold on to
    # Closed, as in the photo from the workshop in Mühldorf [3]
    post = rounded([(x0 + 0.105, 0.420), (x1, 0.420), (x1, 1.325), (x0 + 0.105, 1.325)], [0.02, 0.02, 0.08, 0.02], 3)
    m.prism(post, U, (0, -9.150, 0), (1, 0, 0), (0, 0, 1), 0.016, tint=SKIN)
    m.box((x1 - 0.012, -9.175, 0.420), (x1, -9.090, 1.300), U, 0.0, tint=SKIN)
    m.tube(rounded_path([(1.225, -9.165, 1.300), (1.225, -9.275, 1.300), (1.225, -9.300, 0.960), (1.225, -9.165, 0.930)], 0.07), 0.015, U, 8, tint=BLACK)
    for z in (0.940, 0.495):
        m.box((x0, -9.150, z - 0.030), (x1, -8.835, z), U, 0.0, tint=SKIN)
        grating(m, (x0, -9.150), (x1, -8.835), z + 0.0015, [(x0 + 0.03, -9.135, x1 - 0.015, -8.850)], [((x1 - 0.001, -9.150), (x1 - 0.001, -8.835))], pitch=(0.046, 0.048))
    m.box((x0, -9.150, 0.465), (x0 + 0.012, -8.835, 1.325), U, 0.0, tint=SKIN)
    m.box((x0, -8.850, 0.465), (x1 - 0.02, -8.836, 1.325), U, 0.0, tint=DARK)
    for z in (0.62, 0.80, 1.05, 1.22):
        bolt(m, (x0 + 0.135, -9.167, z), (0, -1, 0), 0.010, 0.008)
    # A box with taps behind the lower opening
    m.box((x0 + 0.03, -9.02, 0.60), (x0 + 0.16, -8.87, 0.78), U, 0.010, tint=GREY)
    m.cyl((x0 + 0.10, -9.02, 0.70), (x0 + 0.10, -9.06, 0.70), 0.018, U, 8, tint=RED)
    m.box((x0 + 0.05, -9.026, 0.64), (x0 + 0.075, -9.019, 0.675), U, tint=YELLOW)


def buffer(m):
    """x > 0"""
    x, z, e = 0.875, BUFFER_Z, -LENGTH / 2
    m.box((0.66, -8.99, 0.80), (1.03, -8.42, 1.30), U, 0.02, tint=GREY)
    m.prism(rect(-0.20, -0.175, 0.20, 0.175, 0.03, 3), U, (x, -8.985, z), (1, 0, 0), (0, 0, 1), 0.030, 0.0, tint=GREY, back=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(m, (x + sx * 0.165, -9.015, z + sz * 0.140), (0, -1, 0), 0.017, 0.016)
    m.lathe([(0.150, 0), (0.150, 0.035), (0.135, 0.050), (0.135, 0.235), (0.128, 0.245), (0.105, 0.245), (0.105, 0.365), (0.17, 0.385), (0.17, 0.410)], U, (x, -9.010, z), (0, -1, 0), 26, 30, tint=CAST)
    m.box((x + 0.10, -9.19, z - 0.04), (x + 0.139, -9.11, z + 0.03), U, 0.0, tint=(0.55, 0.55, 0.53))
    head = rect(-0.300, -0.177, 0.300, 0.177, 0.055, 5)
    m.prism(head, U, (x, e + 0.0346, z), (1, 0, 0), (0, 0, 1), 0.034, 0.008, tint=CAST, smooth=40)
    # The bar for the shunter, yellow
    m.tube(rounded_path([(0.66, -9.02, 0.86), (0.66, -9.19, 0.80), (1.10, -9.19, 0.80), (1.10, -9.02, 0.86)], 0.05), 0.014, U, 8, tint=YELLOW)
    # Socket for the train line with its lid and handle, hanging outside, and a smaller one inside [3]
    for sx, w in ((1.00, 0.075), (0.60, 0.060)):
        m.box((sx - w - 0.01, -9.06, 0.63), (sx + w + 0.01, -8.90, 0.80), U, 0.015, tint=DARK)
        m.box((sx - w, -9.075, 0.655), (sx + w, -9.055, 0.785), U, 0.008, tint=BLACK)
        for k in (-w, w):
            m.box((sx + k - 0.007, -9.095, 0.47), (sx + k + 0.007, -9.055, 0.70), U, tint=SKIN)
        m.box((sx - w, -9.095, 0.47), (sx + w, -9.075, 0.490), U, tint=SKIN)
        m.add([V(sx - 0.026, -9.0765, 0.70), V(sx + 0.026, -9.0765, 0.70), V(sx, -9.0765, 0.745)], U, tint=YELLOW)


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
    # Beams of the headstock [3]
    m.box((-0.70, -8.96, 0.82), (0.70, -8.42, 1.33), U, tint=DARK)
    m.box((-0.62, -9.055, 1.125), (0.62, -9.0, 1.20), U, 0.008, tint=GREY)
    m.box((-0.62, -9.03, 0.915), (0.62, -8.96, 1.0), U, 0.008, tint=GREY)
    # Step in the middle
    m.box((-0.17, -9.10, 1.30), (0.17, -8.93, 1.335), U, 0.006, tint=GREY)
    grating(m, (-0.165, -9.095), (0.165, -8.93), 1.3365, [(-0.155, -9.088, 0.155, -8.93)],
            [((-0.166, -9.097), (0.166, -9.097)), ((-0.167, -9.095), (-0.167, -8.94)), ((0.167, -9.095), (0.167, -8.94))])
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


def plough(m):
    """x > 0: half of the curved blade below the headstock. Two halves meet in an edge, their rear ends are round. [2] [4]"""
    us = np.concatenate([np.linspace(0, 0.75, 6), [0.80, 0.85, 0.89, 0.92, 0.945, 0.965, 0.982, 0.993, 1.0]])
    vs = np.linspace(0, 1, 8)
    back = lambda u: 0.30 * u + 0.85 * u**5

    def at(u, v, d=0.0):
        k = max(0.0, (u - 0.68) / 0.32)
        round_ = 1 - math.sqrt(max(0.0, 1 - max(0.0, (u - 0.90) / 0.10) ** 2))
        lo = V(1.23 * u, -9.06 + back(u), 0.170 + 0.24 * k**2 + 0.110 * round_)
        hi = V(1.27 * u, -8.93 + 0.90 * back(u), 0.500 + 0.20 * u - 0.085 * round_)
        p = lo + (hi - lo) * v
        # Hollow like that of a snow plough
        return p + V(0, 0.075 * math.sin(math.pi * v) * (1 - round_) + d, 0)

    m.grid([[at(u, v) for v in vs] for u in us], U, tint=SKIN)
    m.grid([[at(u, v, 0.014) for v in vs] for u in us], U, tint=SKIN, flip=True)
    m.grid([[at(u, 1.0), at(u, 1.0, 0.014)] for u in us], U, tint=SKIN)
    m.grid([[at(u, 0.0), at(u, 0.0, 0.014)] for u in us], U, tint=SKIN, flip=True)
    m.grid([[at(1.0, v), at(1.0, v, 0.014)] for v in vs], U, tint=SKIN, flip=True)
    # What holds it: a plate behind the coupling, seen in the photo from the workshop, and two brackets (estimate)
    m.box((0, -8.80, 0.40), (0.36, -8.765, 0.98), U, 0.0, tint=GREY, skip="-x")
    m.box((0.02, -8.96, 0.40), (0.05, -8.80, 0.90), U, 0.0, tint=GREY)
    m.box((0.42, -8.72, 0.42), (0.47, -8.44, 0.90), U, 0.0, tint=GREY)
    m.box((0.95, -8.38, 0.60), (1.00, -8.10, 0.95), U, 0.0, tint=GREY)


def ladder(m):
    """x > 0: below the door"""
    y0, y1 = -6.965, -6.470
    w = width(-6.74)
    for y in (y0, y1):
        m.prism(([(w - 0.100, 0.435), (w - 0.012, 0.435), (w - 0.012, 0.80), (w - 0.040, BOTTOM + 0.03), (w - 0.190, BOTTOM + 0.03), (w - 0.100, 0.84)]), U, (0, y + 0.010, 0), (1, 0, 0), (0, 0, 1), 0.020, tint=SKIN)
    for z in (0.775, 0.455):
        m.box((w - 0.215, y0, z - 0.026), (w - 0.010, y1, z), U, 0.0, tint=SKIN)
        m.box((w - 0.010, y0 + 0.01, z - 0.028), (w - 0.006, y1 - 0.01, z + 0.002), "metal")
        grating(m, (w - 0.215, y0 + 0.01), (w - 0.010, y1 - 0.01), z + 0.0015, [(w - 0.195, y0 + 0.03, w - 0.020, y1 - 0.03)], [((w - 0.0105, y0 + 0.02), (w - 0.0105, y1 - 0.02))], pitch=(0.044, 0.048))


def floor(m):
    """The bottom of the body, x > 0, y < 0: low at the sides, higher in the middle where the wheels are."""
    z, zi, xi = BOTTOM - 0.002, 1.31, 1.265
    out = lambda y: (width(y) - 0.036) if y < -7.39 else width(y) - 0.002
    ys = [-8.83, -7.40, -7.38, CAB_END, 0.0]
    for a, b in zip(ys, ys[1:]):
        m.add([V(xi, a, z), V(xi, b, z), V(out(b), b, z), V(out(a), a, z)], "rubber")
        m.add([V(xi, a, z), V(xi, a, zi), V(xi, b, zi), V(xi, b, z)], "rubber")
        m.add([V(0, a, zi), V(0, b, zi), V(xi, b, zi), V(xi, a, zi)], "rubber")
    m.add([V(0, -8.83, z - 0.12), V(xi, -8.83, z - 0.12), V(xi, -8.83, zi), V(0, -8.83, zi)], "rubber")
    # Inside of the deep part of the frame
    f = lambda y, z: V(width(y) - 0.035, y, z)
    line = rounded([(-8.822, 0.813), (-7.80, 0.813), (-7.40, BOTTOM), (-7.40, BOTTOM + 0.01), (-8.822, BOTTOM + 0.01)], [0.05, 0.40, 0, 0, 0], 6)
    m.surface(f, line, "rubber", flip=True, step=(0.45, 9))
    a = [(-8.822, 0.813), (-7.86, 0.813), (-7.62, 0.862), (-7.40, BOTTOM)]
    for p, q in zip(a, a[1:]):
        m.add([V(width(p[0]) - 0.001, *p), V(width(p[0]) - 0.035, *p), V(width(q[0]) - 0.035, *q), V(width(q[0]) - 0.001, *q)][::-1], "rubber")


def lugs(m):
    """x > 0: the strong brackets behind the holes for lifting [2]"""
    for y in (-2.541, 2.541):
        line = [(y - 0.165, BOTTOM), (y - 0.165, 0.76), (y - 0.075, 0.625), (y + 0.075, 0.625), (y + 0.165, 0.76), (y + 0.165, BOTTOM)]
        m.prism(line, U, (1.300, 0, 0), (0, 1, 0), (0, 0, 1), 0.030, holes=[circle(y, 0.80, 0.030, 10)], tint=GREY)
        for d in (-0.15, 0.13):
            m.box((1.02, y + d, 0.72), (1.31, y + d + 0.02, BOTTOM), U, 0.0, tint=GREY)


def box_with_lid(m, y0, y1, z0, z1, x0=0.80, x1=1.360, signs=(), locks=2):
    """A box below the frame, x > 0, with a lid that has bolts, locks and small signs."""
    m.box((x0, y0, z0), (x1, y1, z1), U, 0.012, tint=GREY)
    m.box((x1, y0 + 0.025, z0 + 0.025), (x1 + 0.014, y1 - 0.025, z1 - 0.045), U, 0.007, tint=GREY)
    for i in range(locks):
        y = y0 + 0.10 + (y1 - y0 - 0.20) * i / max(1, locks - 1)
        m.box((x1 + 0.012, y - 0.030, z1 - 0.115), (x1 + 0.026, y + 0.030, z1 - 0.085), U, tint=ALU)
        m.cyl((x1 + 0.012, y, z0 + 0.075), (x1 + 0.022, y, z0 + 0.075), 0.014, U, 8, tint=STEEL)
    for y, z, w, h, c in signs:
        m.add([V(x1 + 0.0155, y - w, z - h), V(x1 + 0.0155, y + w, z - h), V(x1 + 0.0155, y + w, z + h), V(x1 + 0.0155, y - w, z + h)], U, tint=c)


SIGN = (0.60, 0.60, 0.58)


def tank(m):
    """The large tank for the fuel in the middle, over the whole width, and the tray below the machines [2]"""
    sec = [(0.0, 0.200), (0.92, 0.200), (1.05, 0.260), (1.28, 0.415), (1.28, 0.500), (0.0, 0.500)]
    line = [(-x, z) for x, z in sec[-2::-1]] + sec[1:-1]
    line = [p for i, p in enumerate(line) if i == 0 or p != line[i - 1]]
    m.prism(line, U, (0, 0.930, 0), (1, 0, 0), (0, 0, 1), 1.910, 0.0, tint=GREY)
    for y in (0.915, 0.27, -0.33, -0.965):
        m.prism([(p[0] * 1.008, p[1] - 0.006 if p[1] < 0.3 else p[1]) for p in line], U, (0, y + 0.010, 0), (1, 0, 0), (0, 0, 1), 0.020, tint=GREY)
    m.box((-1.05, -0.98, 0.50), (1.05, 0.93, BOTTOM), U, 0.0, tint=DARK)


def below(m):
    """Everything between the bogies."""
    tank(m)
    both(m, lugs)
    for s in (1, -1):
        a = Mesh()
        # Batteries [2]
        box_with_lid(a, -2.340, -1.610, 0.350, 0.935, signs=[(-1.98, 0.56, 0.035, 0.035, SIGN), (-1.98, 0.72, 0.022, 0.030, YELLOW), (-1.98, 0.66, 0.022, 0.020, SIGN)])
        box_with_lid(a, -1.560, -1.330, 0.480, 0.935, locks=1, signs=[(-1.445, 0.70, 0.010, 0.040, SIGN)])
        box_with_lid(a, 1.080, 2.345, 0.560, 0.935, x1=1.330, locks=4, signs=[(1.40, 0.75, 0.05, 0.03, SIGN)])
        # Air tanks lie across, with their round ends outside [2]
        for y in (0.620, -0.560):
            a.lathe([(0.122, 0.0), (0.122, 0.28), (0.105, 0.32), (0.06, 0.344), (0.0, 0.35)], U, (0.930, y, 0.635), (1, 0, 0), 18, 40, tint=GREY)
            a.cyl((1.255, y, 0.635), (1.280, y, 0.635), 0.020, U, 6, tint=STEEL)
        a.box((1.00, 0.18, 0.520), (1.250, 0.46, 0.93), U, 0.012, tint=GREY)
        taps(a)
        a.faces += filler().faces if s > 0 else []
        # Pipes along the frame
        for z, x, r in ((0.915, 1.19, 0.022), (0.870, 1.22, 0.014)):
            a.tube([(x, -1.32, z), (x, 1.07, z)], r, U, 7, tint=DARK)
        # The yellow cable to the bogie hangs far down [3]
        a.cable([(1.33, -2.905, 0.955), (1.335, -2.93, 0.70), (1.325, -3.01, 0.475), (1.29, -3.13, 0.43), (1.24, -3.21, 0.52), (1.20, -3.24, 0.66)], 0.017, U, 7, 16, tint=(0.62, 0.36, 0.01))
        a.cable([(1.33, 2.905, 0.955), (1.335, 2.95, 0.72), (1.30, 3.06, 0.54), (1.24, 3.18, 0.60), (1.20, 3.24, 0.74)], 0.014, "rubber", 6, 12)
        m.extend(a, None if s > 0 else MIRROR_X)


def taps(m):
    """Panel with taps and signs, x > 0."""
    m.box((1.12, -0.40, 0.66), (1.265, 0.08, 0.94), U, 0.010, tint=DARK)
    for i, (y, c) in enumerate(((-0.32, RED), (-0.20, YELLOW), (-0.08, (0.05, 0.18, 0.45)), (0.03, (0.05, 0.35, 0.12)))):
        m.cyl((1.265, y, 0.87), (1.295, y, 0.87), 0.016, U, 8, tint=STEEL)
        m.box((1.293, y - 0.045, 0.860), (1.303, y + 0.012, 0.880), U, tint=c)
        m.box((1.2655, y - 0.022, 0.760), (1.2675, y + 0.022, 0.800), U, tint=SIGN if i % 2 else YELLOW)
    for y in (-0.36, -0.24):
        m.tube(rounded_path([(1.20, y, 0.66), (1.20, y, 0.57), (1.12, y + 0.05, 0.53)], 0.05), 0.014, U, 6, tint=ALU)


def filler():
    """Where the fuel goes in: a white cap and a gauge [3]"""
    m = Mesh()
    m.cyl((1.10, 0.98, 0.80), (1.300, 1.00, 0.86), 0.050, U, 14, tint=(0.55, 0.55, 0.53), bevel=0.008)
    m.cyl((1.300, 1.00, 0.86), (1.325, 1.00, 0.868), 0.060, U, 14, tint=SIGN, bevel=0.008)
    m.box((1.282, 0.32, 0.56), (1.292, 0.36, 0.86), U, tint=SIGN)
    return m


def buffer_faces(m):
    """What other buffers have rubbed bright: a picture of its own, a half for each side."""
    face_ = ccw(rect(-0.292, -0.169, 0.292, 0.169, 0.047, 5))
    for s, half in ((1, 0.0), (-1, 0.5)):
        m.add([V(s * 0.875 + p[0], -LENGTH / 2, BUFFER_Z + p[1]) for p in face_], "buffer",
              uv=[(half + (p[0] + 0.292) / 0.584 / 2, (p[1] + 0.169) / 0.338) for p in face_])


def end(m):
    """One end, y < 0"""
    for part in (deck, corner_steps, buffer, plough, ladder, floor):
        both(m, part)
    buffer_faces(m)
    a = Mesh()
    both(a, hoses)
    middle(a)
    m.extend(a, move(y=0.035))
