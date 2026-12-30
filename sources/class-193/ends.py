"""Buffers, coupling, hoses and rail guard at the ends, and what hangs below the body. Places from [2] and [3] in measures.py."""
import math
import numpy as np
from body import both
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
CAST, STEEL, ALU = (0.055, 0.056, 0.058), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)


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


def buffer_side(m):
    """x > 0"""
    # The box that the buffer sits on, with its deck
    m.box((0.70, -9.205, 0.81), (1.345, -8.42, 1.24), U, 0.03, tint=GREY)
    m.box((0.67, -9.235, 1.235), (1.362, -8.41, 1.352), U, 0.012, tint=GREY)
    # Three fields side by side with screws between them, and one along the outer edge, which goes on below the front
    grating(m, (0.678, -9.229), (1.356, -8.42), 1.3535,
            [(0.685, -9.215, 0.785, -8.93), (0.81, -9.215, 1.085, -8.93), (1.11, -9.215, 1.20, -8.93)]
            + [(1.215, y, 1.35, y + 0.125) for y in (-9.13, -8.93, -8.73)],
            [((0.68, -9.232), (1.352, -9.232)), ((0.673, -9.225), (0.673, -8.93)), ((1.359, -9.225), (1.359, -8.50))])
    for x in (0.797, 1.097):
        for y in (-9.17, -8.98):
            bolt(m, (x, y, 1.3535), (0, 0, 1), 0.007, 0.004)
    m.box((1.17, -9.262, 1.262), (1.26, -9.23, 1.325), U, 0.008, tint=GREY)
    # Side plate with two openings
    plate = rounded([(-8.905, 0.53), (-8.405, 0.53), (-8.405, 1.24), (-8.905, 1.24)], [0.015, 0.015, 0, 0], 2)
    holes = [rect(-8.865, z0, -8.475, z1, 0.03, 3) for z0, z1 in ((0.965, 1.165), (0.575, 0.765))]
    m.prism(plate, U, (1.335, 0, 0), (0, 1, 0), (0, 0, 1), 0.028, holes=holes, tint=GREY)
    m.box((1.18, -8.905, 0.53), (1.34, -8.885, 0.83), U, tint=GREY)
    m.box((1.18, -8.885, 0.53), (1.20, -8.42, 0.83), U, tint=DARK)
    m.box((1.18, -8.89, 0.53), (1.34, -8.41, 0.55), U, tint=GREY)
    m.box((1.19, -8.909, 0.62), (1.33, -8.904, 0.73), U, tint=YELLOW)
    m.box((1.347, -8.85, 0.965), (1.349, -8.49, 1.165), U, tint=BLACK)
    for z in (0.62, 0.95, 1.18):
        bolt(m, (1.363, -8.435, z), (1, 0, 0), 0.011, 0.008)
    # The box behind it, as wide as the body
    m.box((0.85, -8.405, 0.80), (1.395, SEAM - 0.004, 1.345), U, 0.02, tint=GREY)
    m.box((1.39, -8.34, 0.86), (1.403, -7.99, 1.29), U, 0.012, tint=GREY)
    # Buffer
    x, z = 0.875, 1.05
    m.prism(rect(-0.21, -0.17, 0.21, 0.17, 0.03, 3), U, (x, -9.205, z), (1, 0, 0), (0, 0, 1), 0.028, 0.004, tint=GREY, back=False)
    m.lathe([(0.135, 0), (0.135, 0.09), (0.125, 0.10), (0.105, 0.10), (0.105, 0.225), (0.15, 0.235), (0.15, 0.25)], U, (x, -9.23, z), (0, -1, 0), 24, 30, tint=CAST)
    head = rect(-0.275, -0.177, 0.275, 0.177, 0.065, 5)
    m.prism(head, U, (x, -LENGTH / 2 + 0.0346, z), (1, 0, 0), (0, 0, 1), 0.034, 0.008, tint=CAST, smooth=40)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(m, (x + sx * 0.18, -9.233, z + sz * 0.135), (0, -1, 0), 0.016, 0.014)
    # The bar for the shunter below it
    m.tube(rounded_path([(0.72, -9.19, 0.88), (0.72, -9.31, 0.84), (1.06, -9.31, 0.84), (1.06, -9.19, 0.88)], 0.05), 0.013, U, 7, tint=BLACK)
    # Socket for the train line with its flap and red handle
    m.box((0.93, -9.10, 0.68), (1.09, -8.92, 0.82), U, 0.015, tint=DARK)
    m.cyl((1.01, -9.10, 0.72), (1.01, -9.17, 0.71), 0.055, "rubber", 14, bevel=0.008)
    for sx in (-0.075, 0.075):
        m.box((1.01 + sx - 0.007, -9.17, 0.53), (1.01 + sx + 0.007, -9.12, 0.75), U, tint=BLACK)
    m.cyl((0.935, -9.145, 0.54), (1.085, -9.145, 0.54), 0.012, U, 8, tint=RED)
    # Brake pipes: yellow outside, red inside
    for hx, c in ((0.615, YELLOW), (0.465, RED)):
        o = V(hx, -9.10, 1.08)
        m.cyl(o + V(0, 0.06, 0), o + V(0, -0.03, 0), 0.032, U, 12, tint=c, bevel=0.006)
        m.cyl(o + V(0, -0.02, 0.05), o + V(0, -0.045, -0.09), 0.027, U, 12, tint=c, bevel=0.005)
        m.cyl(o + V(-0.045, -0.02, 0), o + V(0.045, -0.02, 0), 0.022, U, 10, tint=c, bevel=0.004)
        m.box(o + V(-0.066, -0.035, -0.05), o + V(-0.056, -0.015, 0.125), U, 0.002, tint=c)
        m.cyl(o + V(0, -0.043, -0.085), o + V(0, -0.05, -0.12), 0.025, U, 10, tint=ALU)
        path = bezier([o + V(0, -0.05, -0.11), o + V(0.01, -0.12, -0.34), o + V(-0.02, -0.10, -0.56), o + V(-0.09, -0.01, -0.53)], 12)
        m.tube(path, 0.0215, "rubber", 8, caps=False)
        e = path[-1]
        m.cyl(e, e + V(-0.05, 0.03, 0.015), 0.026, U, 9, tint=c, bevel=0.004)
        m.box(e + V(-0.08, 0.005, -0.02), e + V(-0.045, 0.045, 0.045), U, 0.005, tint=c)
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
    # Beams of the headstock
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


def guard(m):
    """x > 0: half of the plough below the headstock. Seen from above the two halves make a V."""
    f = lambda k: (lambda x, z: V(x, -8.80 + x * 0.42 - (0.50 - z) * 0.55 + k, z))
    upper = [(0.0, 0.43), (0.95, 0.49), (1.06, 0.62), (1.06, 0.80), (0.70, 0.80), (0.0, 0.63)]
    lower = [(0.006, 0.440), (0.914, 0.505), (0.930, 0.30), (0.532, 0.235), (0.517, 0.335), (0.143, 0.295), (0.143, 0.195), (0.006, 0.170)]
    for line, k, t, c in ((upper, 0.0, 0.012, GREY), (lower, -0.016, 0.012, ALU)):
        line = rounded(line, 0.012, 2)
        m.surface(f(k), line, U, step=(9, 9), tint=c)
        m.surface(f(k + t), line, U, step=(9, 9), tint=c, flip=True)
        m.rim(f(k), line, U, t, tint=c, inward=False)
    n = unit(V(0.42, -1, -0.0))
    for x, z in ((0.10, 0.36), (0.52, 0.43), (0.86, 0.46)):
        p = f(-0.016)(x, z)
        m.box(p + V(-0.007, -0.004, -0.045), p + V(0.007, 0.01, 0.045), U, tint=BLACK)
        bolt(m, p, n, 0.018, 0.016)
    # What holds it
    m.box((0.62, -8.60, 0.60), (0.68, -8.20, 0.86), U, 0.006, tint=GREY)
    m.box((0.10, -8.72, 0.60), (0.14, -8.35, 0.90), U, 0.004, tint=GREY)


def nose_details(m):
    """x > 0: bars, wipers and the holders for the tail signals below the windscreen."""
    import body

    f = lambda x, z, d: body.offset(body.upper, d)(x, body.s_of(z))
    for a, b in ((-0.232, 0.0), (0.665, 1.075)):
        if a < 0:
            m.tube(rounded_path([f(0.232, 2.425, 0), f(0.232, 2.43, 0.05), f(0, 2.43, 0.055)], 0.02), 0.0105, "rubber", 8, caps=False)
        else:
            m.tube(rounded_path([f(a, 2.425, 0), f(a, 2.43, 0.05), f(b, 2.43, 0.05), f(b, 2.425, 0)], 0.025), 0.0105, "rubber", 8, caps=False)
    # Holder
    p = f(0.352, 2.40, 0.0)
    m.box(p + V(-0.042, -0.055, -0.045), p + V(0.042, 0.03, 0.095), U, 0.010, tint=BLACK)
    m.box(p + V(-0.034, -0.062, -0.005), p + V(0.034, -0.05, 0.035), "light_tail", 0.003)
    # Wiper: two arms side by side and the blade
    for d in (0.0, 0.085):
        a = f(0.485 + d, 2.375, 0.0)
        h = body.unit(f(0.485, 2.375, 1.0) - f(0.485, 2.375, 0.0))
        m.cyl(a, a + h * 0.035, 0.024, "rubber", 10, bevel=0.005)
        b = f(0.17 + d * 0.35, 3.12, 0.045)
        c = a + h * 0.045
        m.cyl(c, c + (b - c) * 0.22, 0.014, "rubber", 7)
        m.cyl(c + (b - c) * 0.2, b, 0.0075, "rubber", 6)
    m.tube([f(0.155, 3.13, 0.045), f(0.205, 3.125, 0.045)], 0.012, "rubber", 6)
    blade = [f(0.165 + 0.012 * (3.42 - z), z, 0.022) for z in (2.66, 2.85, 3.04, 3.23, 3.42)]
    m.tube(blade, [0.006, 0.010, 0.014, 0.010, 0.006], "rubber", 6)


def below(m):
    """A quarter, x > 0 and y < 0. Turned and mirrored it gives everything under the body."""
    m.add([V(0, SEAM, BOTTOM), V(SIDE, SEAM, BOTTOM), V(SIDE, 0, BOTTOM), V(0, 0, BOTTOM)][::-1], "rubber")
    m.add([V(0, SEAM - 0.007, 0.80), V(SIDE - 0.006, SEAM - 0.007, 0.80), V(SIDE - 0.006, SEAM - 0.007, NOSE_BOTTOM + 0.05), V(0, SEAM - 0.007, NOSE_BOTTOM + 0.05)], "rubber")
    m.add([V(SIDE - 0.02, -7.93, 0.80), V(SIDE - 0.02, -7.44, 0.80), V(SIDE - 0.02, -6.92, BOTTOM), V(SIDE - 0.02, -7.93, BOTTOM)][::-1], "rubber")
    m.box((0.70, -7.93, 0.82), (SIDE - 0.02, -7.50, 0.99), U, 0.0, tint=DARK)
    # The ladder at the door
    y0, y1 = -6.965, -6.445
    for y in (y0, y1):
        m.box((1.30, y - 0.016, 0.505), (1.425, y + 0.016, 1.0), U, 0.004, tint=GREY)
        m.box((1.42, y - 0.016, 0.93), (1.432, y + 0.016, 1.075), U, 0.003, tint=GREY)
    for z in (0.83, 0.525):
        m.box((1.27, y0, z - 0.02), (1.425, y1, z + 0.012), U, 0.004, tint=GREY)
        m.box((1.425, y0 + 0.016, z - 0.016), (1.43, y1 - 0.016, z + 0.014), "metal")
        grating(m, (1.275, y0 + 0.02), (1.424, y1 - 0.02), z + 0.0135, [(1.28, y0 + 0.03, 1.418, y1 - 0.03)],
                [((1.428, y0 + 0.02), (1.428, y1 - 0.02))], pitch=(0.044, 0.050))
    tri = [(y0, 0.79), (y1, 0.79), (y1, 0.62), (y0, 0.62)]
    mid = (y0 + y1) / 2
    holes = [[(y0 + 0.05, 0.755), (mid - 0.05, 0.705), (y0 + 0.05, 0.655)], [(y1 - 0.05, 0.755), (mid + 0.05, 0.705), (y1 - 0.05, 0.655)]]
    m.prism(tri, U, (1.40, 0, 0), (0, 1, 0), (0, 0, 1), 0.006, holes=holes, tint=GREY)
    # Batteries [2]
    m.box((0.95, -1.88, 0.53), (1.375, -1.31, 0.965), U, 0.012, tint=GREY)
    m.box((1.372, -1.85, 0.56), (1.385, -1.34, 0.93), U, 0.008, tint=GREY)
    for y in (-1.80, -1.39):
        for z in (0.60, 0.89):
            bolt(m, (1.385, y, z), (1, 0, 0), 0.012, 0.01)
    m.box((1.386, -1.72, 0.75), (1.388, -1.66, 0.80), U, tint=YELLOW)
    m.box((1.386, -1.60, 0.75), (1.388, -1.56, 0.80), U, tint=(0.6, 0.6, 0.6))
    m.box((1.386, -1.50, 0.75), (1.388, -1.44, 0.80), U, tint=YELLOW)
    m.box((1.00, -1.78, 0.40), (1.30, -1.41, 0.53), U, 0.01, tint=DARK)
    for y in (-1.86, -1.33):
        m.box((0.97, y - 0.012, 0.93), (1.36, y + 0.012, 1.0), U, tint=GREY)
    m.prism([(-2.25, 0.99), (-1.88, 0.99), (-1.88, 0.62)], U, (1.10, 0, 0), (0, 1, 0), (0, 0, 1), 0.02, tint=GREY)
    # Transformer with its ribs, pump and pipes
    m.box((0.0, -0.93, 0.29), (1.10, 0.0, 0.99), U, 0.0, tint=GREY, skip="-x+y")
    m.box((0.9, -0.95, 0.86), (1.19, 0.0, 0.90), U, 0.006, tint=GREY, skip="+y")
    m.box((0.9, -0.95, 0.31), (1.16, 0.0, 0.345), U, 0.006, tint=GREY, skip="+y")
    for y in (-0.93, -0.62, -0.31):
        m.box((1.095, y, 0.345), (1.15, y + 0.022, 0.86), U, 0.004, tint=GREY)
    for y in (-0.76, -0.45):
        m.box((1.10, y - 0.10, 0.40), (1.125, y + 0.10, 0.66), U, 0.008, tint=GREY)
    m.cyl((1.24, -0.27, 0.80), (1.24, 0.02, 0.80), 0.10, U, 16, tint=GREY, bevel=0.015)
    m.cyl((1.24, -0.31, 0.80), (1.24, -0.27, 0.80), 0.055, U, 12, tint=GREY)
    m.tube(rounded_path([(1.24, -0.30, 0.80), (1.24, -0.55, 0.80), (1.24, -0.55, 0.95)], 0.1), 0.045, U, 10, tint=GREY)
    m.box((1.12, -1.12, 0.62), (1.30, -0.99, 0.86), U, 0.012, tint=(0.35, 0.35, 0.34))
    m.tube(rounded_path([(1.20, -1.05, 0.62), (1.20, -1.05, 0.45), (1.14, -0.95, 0.42)], 0.06), 0.022, U, 8, tint=ALU)
    m.tube(rounded_path([(1.02, -2.9, 0.94), (1.02, -2.05, 0.94), (1.02, -1.95, 0.75), (1.02, -1.88, 0.75)], 0.05), 0.02, U, 7, tint=DARK)
    m.cable([(1.25, -2.28, 0.98), (1.28, -2.33, 0.72), (1.24, -2.45, 0.62), (1.20, -2.58, 0.78), (1.18, -2.60, 0.94)], 0.015, "rubber")


def buffer_faces(m):
    """What other buffers have rubbed bright, with grease in the middle: a picture of its own, a half for each side."""
    face = ccw(rect(-0.267, -0.169, 0.267, 0.169, 0.057, 5))
    for s, half in ((1, 0.0), (-1, 0.5)):
        m.add([V(s * 0.875 + q[0], -LENGTH / 2, 1.05 + q[1]) for q in face], "buffer",
              uv=[(half + (q[0] + 0.267) / 0.534 / 2, (q[1] + 0.169) / 0.338) for q in face])


def build(m):
    both(m, buffer_side)
    buffer_faces(m)
    middle(m)
    both(m, guard)
    both(m, nose_details)
    both(m, below)
