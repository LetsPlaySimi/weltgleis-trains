"""Buffers, coupling, hoses and rail guard at the ends, wipers and handles of the front, and what hangs below the floor."""
import math
import numpy as np
from body import both, front, offset, side_x, tread, WINDOW
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
CAST, STEEL, ALU = (0.055, 0.056, 0.058), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
BEAM = -8.84  # the front of the headstock


def bolt(m, p, axis, r=0.014, h=0.012, tint=STEEL):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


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


def grating(m, a, b, z, fields, saws, pitch=(0.044, 0.036), r=0.016):
    """Sheet to step on, from corner a to corner b (x, y), top at z. Its holes are pressed upwards and have teeth, so that no shoe slips.

    fields: (x0, y0, x1, y1), each filled with rows of holes, every second row moved by half a hole.
    saws: lines ((x, y), (x, y)) along which the edge of the sheet stands up as a saw.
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
    x, z = 0.875, 1.055
    # The box that the buffer sits on, with a grating as its deck [4]
    m.box((0.62, -9.075, 0.80), (1.085, BEAM, 1.262), U, 0.02, tint=GREY)
    m.box((0.60, -9.10, 1.258), (1.095, -8.60, 1.276), U, 0.0, tint=GREY)
    grating(m, (0.605, -9.095), (1.09, -8.62), 1.2775, [(0.62, -9.085, 1.075, -8.76)], [((0.605, -9.098), (1.09, -9.098)), ((0.602, -9.095), (0.602, -8.76)), ((1.092, -9.095), (1.092, -8.76))])
    # Buffer with its wide head
    m.prism(rect(-0.20, -0.165, 0.20, 0.165, 0.03, 3), U, (x, -9.075, z), (1, 0, 0), (0, 0, 1), 0.028, 0.004, tint=GREY, back=False)
    m.lathe([(0.130, 0), (0.130, 0.13), (0.120, 0.14), (0.100, 0.14), (0.100, 0.375), (0.15, 0.385), (0.15, 0.42)], U, (x, -9.10, z), (0, -1, 0), 24, 30, tint=CAST)
    head = rect(-0.275, -0.177, 0.275, 0.177, 0.05, 5)
    m.prism(head, U, (x, -LENGTH / 2 + 0.0346, z), (1, 0, 0), (0, 0, 1), 0.034, 0.008, tint=CAST, smooth=40)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(m, (x + sx * 0.17, -9.103, z + sz * 0.13), (0, -1, 0), 0.016, 0.014)
    # The handle for the shunter below it
    m.tube(rounded_path([(1.13, -9.02, 1.18), (1.13, -9.12, 1.15), (1.13, -9.12, 0.88), (1.13, -9.0, 0.84)], 0.05), 0.013, U, 7, tint=BLACK)
    # Socket for the train line in its box under the buffer, with a flap [4]
    m.box((0.97, -9.02, 0.575), (1.13, -8.80, 0.755), U, 0.012, tint=DARK)
    m.cyl((1.05, -9.02, 0.665), (1.05, -9.09, 0.655), 0.055, "rubber", 14, bevel=0.008)
    for sx in (-0.072, 0.072):
        m.box((1.05 + sx - 0.006, -9.085, 0.50), (1.05 + sx + 0.006, -9.02, 0.70), U, tint=BLACK)
    m.cyl((0.975, -9.06, 0.505), (1.125, -9.06, 0.505), 0.012, U, 8, tint=RED)
    # The lowest step, held by an angle
    m.box((1.04, -8.80, 0.30), (1.075, -8.76, 0.66), U, 0.0, tint=GREY)
    m.box((1.04, -8.80, 0.385), (1.32, -8.62, 0.40), U, 0.0, tint=GREY)
    tread(m, (1.07, -8.79, 0.405), (1.33, -8.62, 0.405), (0.55, -0.83, 0), 0.10)
    # Brake pipes: yellow outside, red inside. Two at each side
    for hx, c in ((0.560, YELLOW), (0.405, RED)):
        o = V(hx, -8.92, 0.93)
        m.cyl(o + V(0, 0.08, 0), o + V(0, -0.03, 0), 0.032, U, 12, tint=GREY, bevel=0.006)
        m.cyl(o + V(0, -0.02, 0.05), o + V(0, -0.045, -0.09), 0.027, U, 12, tint=c, bevel=0.005)
        m.cyl(o + V(-0.045, -0.02, 0), o + V(0.045, -0.02, 0), 0.022, U, 10, tint=c, bevel=0.004)
        m.box(o + V(-0.066, -0.035, -0.05), o + V(-0.056, -0.015, 0.125), U, 0.002, tint=c)
        m.cyl(o + V(0, -0.043, -0.085), o + V(0, -0.05, -0.12), 0.025, U, 10, tint=ALU)
        path = bezier([o + V(0, -0.05, -0.11), o + V(0.01, -0.16, -0.32), o + V(-0.02, -0.14, -0.52), o + V(-0.10, -0.01, -0.49)], 12)
        m.tube(path, 0.0225, "rubber", 8, caps=False)
        e = path[-1]
        m.cyl(e, e + V(-0.05, 0.03, 0.015), 0.027, U, 9, tint=CAST, bevel=0.004)
        m.box(e + V(-0.08, 0.005, -0.02), e + V(-0.045, 0.045, 0.045), U, 0.005, tint=c)
    m.box((0.32, BEAM - 0.05, 0.83), (0.60, BEAM, 1.02), U, 0.008, tint=GREY)
    for p in ((0.34, 0.85), (0.34, 1.0), (0.585, 0.85), (0.585, 1.0)):
        bolt(m, (p[0], BEAM - 0.05, p[1]), (0, -1, 0), 0.013, 0.011)
    # Pipes and cables along the headstock
    m.tube(rounded_path([(0.48, BEAM - 0.02, 1.0), (0.48, BEAM - 0.03, 1.21), (0.12, BEAM - 0.03, 1.21), (0.12, BEAM + 0.05, 1.21)], 0.05), 0.013, U, 8, tint=GREY)
    m.cable([(0.72, -8.95, 0.79), (0.72, -9.04, 0.66), (0.66, -9.05, 0.52), (0.80, -9.0, 0.44), (0.98, -8.93, 0.52), (1.02, -8.85, 0.60)], 0.021, "rubber", 7, 12)


def painted(m, island, *args, **more):
    """A pipe in the colour that the livery has at this place."""
    a = Mesh()
    a.tube(*args, **more)
    m.faces += [(p, n, "paint", island, None, None) for p, n, *_ in a.faces]


def middle(m):
    # Headstock
    m.box((-1.08, BEAM, 0.66), (1.08, -8.40, 1.30), U, tint=DARK)
    m.box((-0.60, BEAM - 0.035, 1.125), (0.60, BEAM, 1.19), U, 0.008, tint=GREY)
    m.box((-0.60, BEAM - 0.035, 0.915), (0.60, BEAM, 0.98), U, 0.008, tint=GREY)
    m.box((-0.17, BEAM - 0.05, 0.90), (0.17, BEAM, 1.22), U, 0.012, tint=GREY)
    for sx in (-0.135, 0.135):
        for z in (0.94, 1.18):
            bolt(m, (sx, BEAM - 0.05, z), (0, -1, 0), 0.017, 0.013)
    # Hook
    y = -8.88
    hook = rounded([(y + 0.05, 1.09), (y - 0.18, 1.09), (y - 0.24, 1.15), (y - 0.285, 1.15), (y - 0.315, 1.07), (y - 0.27, 0.99), (y - 0.16, 0.965), (y + 0.05, 0.985)], [0, 0.03, 0.02, 0.03, 0.05, 0.05, 0.05, 0], 3)
    m.prism(hook, U, (-0.027, 0, 0), (0, 1, 0), (0, 0, 1), 0.054, 0.008, tint=CAST, smooth=50)
    # Screw coupling, hung up
    y -= 0.205
    m.cyl((-0.085, y, 1.035), (0.085, y, 1.035), 0.026, U, 12, tint=CAST, bevel=0.005)
    for s in (-1, 1):
        link = rounded([(-0.036, 0.0), (0.036, 0.0), (0.028, 0.10), (0.024, 0.36), (0.040, 0.46), (-0.040, 0.46), (-0.024, 0.36), (-0.028, 0.10)], [0.03, 0.03, 0.03, 0.03, 0.035, 0.035, 0.03, 0.03], 3)
        m.prism(link, U, (s * 0.07 - 0.012, y, 0.61), (0, 1, 0), (0, 0, 1), 0.024, 0.005, tint=CAST, smooth=50)
    m.cyl((-0.12, y, 0.645), (0.13, y, 0.645), 0.027, U, 12, tint=STEEL)
    for a in (-0.10, 0.045):
        m.cyl((a, y, 0.645), (a + 0.055, y, 0.645), 0.042, U, 12, tint=CAST, bevel=0.006)
    m.tube(rounded_path([(-0.115, y, 0.645), (-0.135, y - 0.02, 0.80), (-0.15, y - 0.01, 0.97), (-0.225, y + 0.02, 0.97), (-0.235, y + 0.01, 0.80), (-0.21, y, 0.63)], 0.05), 0.022, U, 9, tint=CAST)
    m.box((-0.012, y - 0.015, 0.36), (0.012, y + 0.012, 0.64), U, 0.005, tint=CAST)
    # The bar that joins the two halves of the rail guard
    m.box((-0.50, -8.80, 0.175), (0.50, -8.76, 0.245), U, 0.008, tint=DARK)
    for s in (-1, 1):
        m.cyl((s * 0.12, -8.78, 0.24), (s * 0.34, -8.66, 0.62), 0.025, U, 8, tint=DARK)


def guard(m):
    """x > 0: half of the rail guard, a bent plate below the headstock [3], [4]."""
    f = lambda k: (lambda x, z: V(x, -8.98 + max(0, 0.62 - x) * 0.30 + (x - 0.62) * 0.18 * (x > 0.62) + (z - 0.10) * 0.55 - 0.35 * max(0, z - 0.10) * max(0, z - 0.10) + k, z))
    line = rounded([(0.36, 0.115), (1.10, 0.115), (1.13, 0.30), (1.08, 0.60), (0.36, 0.60)], [0.02, 0.03, 0.05, 0.03, 0.02], 3)
    m.surface(f(0), line, U, step=(0.13, 0.12), tint=DARK)
    m.surface(f(0.012), line, U, step=(0.13, 0.12), tint=DARK, flip=True)
    m.rim(f(0), line, U, 0.012, tint=DARK, inward=False)
    for x, z in ((0.46, 0.50), (0.74, 0.50), (0.98, 0.50)):
        p = f(0)(x, z)
        bolt(m, p, unit(V(0, -1, 0.4)), 0.016, 0.012)
    for x in (0.45, 0.95):
        m.box((x, -8.72, 0.45), (x + 0.05, -8.45, 0.70), U, 0.006, tint=DARK)
    # The strip of rubber at its lower edge
    q = [f(-0.004)(x, z) for x, z in ((0.38, 0.17), (1.09, 0.17), (1.09, 0.085), (0.38, 0.085))]
    m.add(q[::-1], "rubber")
    m.add(q, "rubber")


def nose_details(m):
    """x > 0: handles with their flaps, wipers and the holders for the tail signals below the windscreen [4]."""
    f = lambda x, z, d: offset(front, d)(x, z)
    x0, z0, x1, z1 = 0.590, 2.335, 0.960, 2.520
    a, b = x0 + 0.075, x1 - 0.075
    painted(m, "front", rounded_path([f(a, z0 + 0.045, 0), f(a, z0 + 0.045, 0.045), f(b, z0 + 0.045, 0.045), f(b, z0 + 0.045, 0)], 0.02), 0.0105, "paint", 8, caps=False)
    for x, z in ((x0 + 0.02, z0 + 0.02), (x1 - 0.02, z0 + 0.02), (x0 + 0.02, z1 - 0.02), (x1 - 0.02, z1 - 0.02)):
        m.lathe([(0.008, 0), (0.006, 0.004), (0, 0.004)], "metal", f(x, z, 0), f(x, z, 1) - f(x, z, 0), 6)
    # Holder of the tail signal: a foot and a block with a slot
    p, n = f(0.385, 2.425, 0), unit(f(0.385, 2.425, 1) - f(0.385, 2.425, 0))
    m.box(p + V(-0.045, -0.030, -0.055), p + V(0.045, 0.05, 0.055), U, 0.008, tint=GREY)
    m.box(p + V(-0.033, -0.085, -0.045), p + V(0.033, -0.030, 0.050), U, 0.008, tint=ALU)
    m.box(p + V(-0.020, -0.088, 0.010), p + V(0.020, -0.084, 0.028), U, tint=BLACK)
    m.box(p + V(-0.020, -0.088, -0.030), p + V(0.020, -0.084, -0.014), U, tint=BLACK)
    # The handrail beside the lamps
    q, d = 1.075, 0.055
    painted(m, "front", rounded_path([f(q - 0.02, 1.805, 0), f(q, 1.805, d), f(q, 1.465, d), f(q - 0.02, 1.465, 0)], 0.03), 0.0115, "paint", 8, caps=False)
    # Wiper: its shaft is at the lower outer corner; it rests upright beside the pane
    o = f(0.930, 2.520, 0.0)
    h = unit(f(0.93, 2.52, 1.0) - o)
    m.cyl(o, o + h * 0.045, 0.026, "rubber", 12, bevel=0.007)
    c, e = o + h * 0.052, f(0.955, 3.13, 0.055)
    for w in (0.0, 0.030):
        c2, e2 = c + V(-w, 0, 0.012 if w else 0), e + V(-w, 0, 0)
        m.cyl(c2, c2 + (e2 - c2) * 0.28, 0.013, "rubber", 8)
        m.cyl(c2 + (e2 - c2) * 0.26, e2, 0.0075, "rubber", 6)
    m.box(e + V(-0.045, -0.012, -0.02), e + V(0.015, 0.012, 0.02), "rubber", 0.0)
    blade = [f(0.940 + 0.012 * (z - 3.05), z, 0.030) for z in (2.72, 2.92, 3.12, 3.30, 3.44)]
    m.tube(blade, [0.006, 0.010, 0.013, 0.010, 0.006], "rubber", 6)
    # Nozzles of the washing unit below the pane
    for x in (0.30,):
        p = f(x, 2.548, 0)
        m.box(p + V(-0.055, -0.030, -0.006), p + V(0.055, 0.01, 0.034), "rubber", 0.008)
        m.cable([p + V(0.05, -0.02, 0.0), p + V(0.085, -0.045, -0.02), p + V(0.09, -0.02, -0.075), p + V(0.09, 0.02, -0.10)], 0.006, "rubber", 5, 6)


def under(m):
    """Below the floor between the bogies, whole width [3]: transformer, batteries at one side, air reservoirs at the other end."""
    y0 = 1.17
    m.box((-1.12, -y0, 0.31), (1.12, y0, 0.92), U, 0.03, tint=GREY)
    for s in (-1, 1):
        for y in (-0.85, -0.42, 0.0, 0.42, 0.85):
            m.box((s * 1.115, y - 0.012, 0.36), (s * 1.17, y + 0.012, 0.90), U, 0.0, tint=GREY)
        m.box((s * 1.10, -y0, 0.33), (s * 1.18, y0, 0.36), U, 0.0, tint=GREY)
        # Pipe of the oil with its flanges
        m.tube(rounded_path([(s * 1.20, -1.10, 0.66), (s * 1.24, -0.70, 0.52), (s * 1.24, 0.70, 0.52), (s * 1.20, 1.10, 0.66)], 0.12), 0.040, U, 10, tint=CAST)
        for y in (-0.55, 0.55):
            m.cyl((s * 1.24, y - 0.02, 0.52), (s * 1.24, y + 0.02, 0.52), 0.065, U, 12, tint=CAST, bevel=0.0)
        # The frame at both ends of the transformer that the rods of the bogies pull at [3]
        m.prism([(1.17, 0.90), (1.62, 0.90), (1.30, 0.32), (1.17, 0.32)], U, (s * 0.55 - 0.02, 0, 0), (0, 1, 0), (0, 0, 1), 0.04, tint=GREY)
        m.prism([(-1.17, 0.32), (-1.30, 0.32), (-1.62, 0.90), (-1.17, 0.90)], U, (s * 0.55 - 0.02, 0, 0), (0, 1, 0), (0, 0, 1), 0.04, tint=GREY)
        # Rods from the transformer to the pivots
        d = s
        m.cyl((0, d * 1.22, 0.42), (0, d * 5.10, 0.27), 0.085, U, 16, tint=CAST)
        m.cyl((0, d * 1.22, 0.42), (0, d * 1.34, 0.415), 0.13, U, 16, tint=CAST, bevel=0.01)
        for a in range(8):
            q = a * math.pi / 4
            bolt(m, (0.105 * math.cos(q), d * 1.34, 0.415 + 0.105 * math.sin(q)), (0, d, 0), 0.014, 0.016)
    # Batteries at the rear left (+X), in a long box [3]
    for x, y in ((1.05, 2.12), (-1.05, 2.12)):
        s = 1 if x > 0 else -1
        m.box((s * 0.72, y - 0.42, 0.56), (s * 1.36, y + 0.42, 0.93), U, 0.015, tint=GREY)
        m.box((s * 1.355, y - 0.38, 0.59), (s * 1.372, y + 0.38, 0.90), U, 0.008, tint=GREY)
        for q in (-0.33, 0.33):
            m.box((s * 1.37, y + q - 0.03, 0.80), (s * 1.385, y + q + 0.03, 0.86), U, tint=BLACK)
    # Air reservoirs lie across [3]
    m.lathe([(0.0, -1.12), (0.14, -1.08), (0.24, -1.0), (0.28, -0.90), (0.28, 0.90), (0.24, 1.0), (0.14, 1.08), (0.0, 1.12)], U, (0, -2.16, 0.78), (1, 0, 0), 22, 40, tint=GREY)
    for x in (-0.6, 0.6):
        m.cyl((x - 0.02, -2.16, 0.78), (x + 0.02, -2.16, 0.78), 0.288, U, 22, tint=DARK)
    m.tube(rounded_path([(0.9, -2.16, 0.50), (0.9, -2.16, 0.42), (0.9, -1.70, 0.42), (0.9, -1.60, 0.80)], 0.06), 0.018, U, 7, tint=DARK)


def below(m):
    """A quarter, x > 0 and y < 0: floor, and the step that hangs at the door."""
    x = side_x(-7.5) - 0.035
    m.add([V(0, -8.40, 1.055), V(x, APRON_END, 1.055), V(SIDE - 0.04, CAB_END, 1.055), V(SIDE - 0.04, 0, 1.055), V(0, 0, 1.055)], "rubber")
    # Cables along the skirt
    m.cable([(1.36, -3.4, 0.70), (1.34, -3.2, 0.52), (1.33, -2.9, 0.55), (1.34, -2.6, 0.72)], 0.014, "rubber", 5, 8)
    # Step below the skirt [4]
    y0, y1 = -6.945, -6.415
    xs = side_x(y0) - 0.02
    for y in (y0, y1):
        m.box((xs - 0.030, y - 0.014, 0.40), (xs, y + 0.014, 0.70), U, 0.0, tint=GREY)
        m.box((xs - 0.12, y - 0.010, 0.40), (xs, y + 0.010, 0.44), U, 0.0, tint=GREY)
    tread(m, (xs - 0.012, y0, 0.435), (xs - 0.012, y1, 0.435), (1, 0, 0), 0.12)


def buffer_faces(m):
    """What other buffers have rubbed bright: a picture of its own, a half for each side."""
    face = ccw(rect(-0.267, -0.169, 0.267, 0.169, 0.043, 5))
    for s, half in ((1, 0.0), (-1, 0.5)):
        m.add([V(s * 0.875 + q[0], -LENGTH / 2, 1.055 + q[1]) for q in face], "buffer",
              uv=[(half + (q[0] + 0.267) / 0.534 / 2, (q[1] + 0.169) / 0.338) for q in face])


def build(m):
    both(m, buffer_side)
    buffer_faces(m)
    middle(m)
    both(m, guard)
    both(m, nose_details)
    both(m, below)
