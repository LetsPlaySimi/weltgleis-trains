"""Buffers, coupling, hoses, steps and guards at the ends, and what hangs below the body. Places from [3] and [4] in measures.py, and from
"111 016 Einfahrt KM (vorne).jpg" and "Heidelberg - DB Class 111 191.JPG" on Wikimedia Commons."""
import math
import numpy as np
from body import NOTCH, both, width
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.060, 0.061, 0.063), (0.035, 0.036, 0.038), (0.012, 0.012, 0.013)
CAST, STEEL, ALU = (0.050, 0.051, 0.053), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
SKIN = (0.045, 0.046, 0.048)
PLANE = -7.560  # the front of the beam behind the opening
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
    """The beam in the opening, and the strong plate with bolts that the hook comes out of"""
    w, h = NOTCH
    m.box((-1.16, PLANE, 0.815), (1.16, PLANE + 0.12, h + 0.06), U, 0.0, tint=GREY)
    for x in (-0.50, 0.50):
        m.box((x - 0.012, PLANE - 0.010, 0.83), (x + 0.012, PLANE, 1.28), U, 0.0, tint=GREY)
    line = rounded([(-0.28, 0.865), (0.28, 0.865), (0.28, 1.245), (-0.28, 1.245)], 0.035, 3)
    m.prism(line, U, (0, PLANE + 0.005, 0), (1, 0, 0), (0, 0, 1), 0.035, 0.0, tint=CAST)
    m.box((-0.12, PLANE - 0.06, 0.97), (0.12, PLANE - 0.02, 1.15), U, 0.012, tint=CAST)
    for s in (-1, 1):
        for z in (0.905, 0.975, 1.135, 1.205):
            bolt(m, (s * 0.225, PLANE - 0.030, z), (0, -1, 0), 0.021, 0.018, CAST)


def buffer(m):
    """x > 0: buffers with rectangular plates, as the later ones of the class have them"""
    x, z, e = 0.875, BUFFER_Z, -LENGTH / 2
    p = PLANE
    m.prism(rect(-0.19, -0.18, 0.19, 0.18, 0.03, 3), U, (x, p + 0.005, z), (1, 0, 0), (0, 0, 1), 0.045, 0.0, tint=FRAME, back=False)
    for sx in (-1, 1):
        for sz in (-1, 1):
            bolt(m, (x + sx * 0.150, p - 0.040, z + sz * 0.140), (0, -1, 0), 0.018, 0.018)
    d = p - 0.040 - e
    m.lathe([(0.135, 0), (0.135, 0.03), (0.118, 0.05), (0.118, d * 0.58), (0.126, d * 0.60), (0.126, d * 0.66), (0.098, d * 0.68), (0.098, d - 0.03)], U, (x, p - 0.040, z), (0, -1, 0), 28, 30, tint=CAST)
    # A rib below and above
    for s in (-1, 1):
        m.prism([(p - 0.04, z + s * 0.11), (p - 0.30, z + s * 0.11), (p - 0.04, z + s * 0.17)][::s], U, (x - 0.008, 0, 0), (0, 1, 0), (0, 0, 1), 0.016, tint=CAST)
    plate = rounded(rect(-0.225, -0.170, 0.225, 0.170), 0.055, 4)
    m.prism([(a, b) for a, b in plate], U, (x, e + 0.040, z), (1, 0, 0), (0, 0, 1), 0.032, 0.007, tint=CAST)


def step(m):
    """x > 0: the grating above a buffer, whose edge is light from shoes"""
    z = 1.285
    a, b = (0.36, -7.985), (1.02, PLANE)
    m.box((a[0], a[1], z - 0.028), (b[0], b[1], z), U, 0.0, tint=FRAME)
    m.box((a[0], a[1] - 0.004, z - 0.030), (b[0], a[1], z + 0.003), U, 0.0, tint=(0.34, 0.34, 0.33, 0.5))
    grating(m, (a[0], a[1] + 0.005), (b[0], b[1] - 0.005), z + 0.0015, [(a[0] + 0.02, a[1] + 0.02, b[0] - 0.02, b[1] - 0.02)], [], pitch=(0.062, 0.058), r=0.020)
    for x in (0.45, 0.66):
        m.prism([(PLANE - 0.34, z - 0.028), (PLANE, z - 0.028), (PLANE, z - 0.20)], U, (x, 0, 0), (0, 1, 0), (0, 0, 1), 0.012, tint=FRAME)


def socket(m):
    """The plug of the line that heats the coaches, in its holder beside the buffer on the left, and its cable [4]"""
    x, y = -1.285, -7.620
    m.box((x - 0.10, y, 0.90), (x + 0.10, y + 0.20, 1.24), U, 0.0, tint=DARK)
    m.cyl((x, y - 0.07, 1.215), (x, y - 0.07, 1.085), 0.062, U, 18, tint=(0.17, 0.17, 0.165), bevel=0.012)
    m.cyl((x, y - 0.07, 1.085), (x, y - 0.07, 0.96), 0.050, U, 16, tint=DARK, r2=0.030)
    m.tube(rounded_path([(x - 0.082, y - 0.02, 1.235), (x - 0.082, y - 0.11, 1.10), (x - 0.05, y - 0.13, 1.02), (x + 0.05, y - 0.13, 1.02), (x + 0.082, y - 0.11, 1.10), (x + 0.082, y - 0.02, 1.235)], 0.05), 0.014, U, 8, tint=(0.17, 0.17, 0.165))
    m.cable([(x, y - 0.07, 0.97), (x - 0.01, y - 0.08, 0.70), (x + 0.10, y - 0.10, 0.44), (x + 0.32, y - 0.10, 0.34), (x + 0.52, y - 0.07, 0.48), (x + 0.57, y + 0.0, 0.72), (x + 0.57, y + 0.08, 0.84)], 0.030, "rubber", 8, 20)
    # Sockets of the cables for the control of other vehicles, below the right buffer
    for x in (0.93, 1.06):
        m.cyl((x, PLANE - 0.10, 0.70), (x, PLANE + 0.05, 0.74), 0.060, U, 14, tint=DARK, bevel=0.010)
        m.box((x - 0.045, PLANE - 0.125, 0.765), (x + 0.045, PLANE - 0.03, 0.785), U, 0.0, tint=CAST)
    m.box((0.86, PLANE - 0.02, 0.62), (1.13, PLANE + 0.03, 0.83), U, 0.0, tint=GREY)


def shunter(m):
    """x > 0: a step below the corner, in a bent holder"""
    x = 1.28
    m.tube(rounded_path([(x - 0.15, -7.44, 0.835), (x - 0.15, -7.52, 0.80), (x + 0.07, -7.52, 0.80), (x + 0.07, -7.52, 0.44)], 0.05), 0.024, U, 8, tint=SKIN)
    m.box((x - 0.14, -7.62, 0.415), (x + 0.11, -7.34, 0.440), U, 0.0, tint=SKIN)
    grating(m, (x - 0.14, -7.62), (x + 0.11, -7.34), 0.4415, [(x - 0.12, -7.60, x + 0.09, -7.36)], [], pitch=(0.060, 0.058))
    for y in (-7.60, -7.36):
        m.box((x - 0.14, y - 0.01, 0.42), (x - 0.10, y + 0.01, 0.86), U, 0.0, tint=SKIN)


def guard(m):
    """x > 0: the plate in front of the wheel, wider below and bent like a plough [4]"""
    us, vs = np.linspace(0, 1, 7), np.linspace(0, 1, 6)

    def at(u, v, d=0.0):
        x0, x1 = 0.47 + 0.05 * v, 1.36 - 0.26 * v ** 0.7
        return V(x0 + (x1 - x0) * u, -7.36 + 0.10 * v - 0.14 * (1 - v) ** 2 + 0.20 * u ** 1.5 + d, 0.135 + 0.43 * v)
    m.grid([[at(u, v) for v in vs] for u in us], U, tint=SKIN)
    m.grid([[at(u, v, 0.012) for v in vs] for u in us], U, tint=SKIN, flip=True)
    for v, f in ((0.0, True), (1.0, False)):
        m.grid([[at(u, v), at(u, v, 0.012)] for u in us], U, tint=SKIN, flip=f)
    for u, f in ((0.0, False), (1.0, True)):
        m.grid([[at(u, v), at(u, v, 0.012)] for v in vs], U, tint=SKIN, flip=f)
    for x in (0.60, 0.98):
        m.box((x, -7.24, 0.30), (x + 0.05, -7.14, 1.00), U, 0.0, tint=GREY)


def ladder(m, y0, y1):
    """x > 0: the steps below a door, in front of the wheel [3]"""
    w = SIDE - 0.03
    for y in (y0, y1):
        m.box((w - 0.050, y - 0.014, 0.435), (w - 0.008, y + 0.014, BOTTOM + 0.05), U, 0.0, tint=SKIN)
    for z in (0.930, 0.465):
        m.box((w - 0.19, y0, z - 0.030), (w - 0.002, y1, z), U, 0.0, tint=SKIN)
        m.box((w - 0.002, y0 + 0.01, z - 0.032), (w + 0.002, y1 - 0.01, z + 0.002), "metal")
        grating(m, (w - 0.18, y0 + 0.01), (w - 0.002, y1 - 0.01), z + 0.0015, [(w - 0.17, y0 + 0.02, w - 0.01, y1 - 0.02)], [], pitch=(0.060, 0.058))


def below(m):
    """Between the bogies: batteries on one side, tanks and the cooler of the compressor on the other [3], and "111 139-2 in Bremen Hbf" """
    for y in (-1.0, 1.0):
        m.box((-0.95, y - 0.06, 0.95), (0.95, y + 0.06, BOTTOM + 0.05), U, 0.0, tint=GREY)
    # The case of the batteries: three long ribs
    m.box((1.02, -1.10, 0.615), (1.43, 1.02, 1.085), U, 0.012, tint=GREY)
    m.box((1.425, -1.06, 1.045), (1.462, 0.98, 1.090), U, 0.0, tint=DARK)
    for z in (0.975, 0.830, 0.690):
        m.prism([(0.0, -0.05), (0.030, -0.035), (0.030, 0.0), (0.0, 0.045)], U, (1.43, 0.94, z), (1, 0, 0), (0, 0, 1), 1.96, tint=GREY)
    for y in (-1.085, 0.975):
        m.box((1.425, y - 0.02, 0.62), (1.465, y + 0.035, 1.08), U, 0.0, tint=DARK)
        m.add([V(1.4665, y, 0.86), V(1.4665, y + 0.026, 0.86), V(1.4665, y + 0.013, 0.89)], U, tint=(0.60, 0.38, 0.01))
    m.cyl((1.34, 1.18, 0.97), (1.44, 1.18, 0.97), 0.045, U, 14, tint=RED, bevel=0.007)
    m.box((1.20, 1.08, 0.80), (1.34, 1.26, 1.10), U, 0.0, tint=DARK)
    # The other side
    m.cyl((-1.20, 1.18, 0.925), (-1.20, 0.62, 0.925), 0.165, U, 20, tint=GREY, bevel=0.03)
    for y in (1.05, 0.75):
        m.cyl((-1.20, y - 0.02, 0.925), (-1.20, y + 0.02, 0.925), 0.171, U, 20, caps=False, tint=DARK)
    for i in range(7):
        z = 0.560 + 0.082 * i
        path = rounded_path([(-1.10, 0.50, z), (-1.40, 0.50, z), (-1.40, -0.22, z), (-1.10, -0.22, z)], 0.09)
        m.tube(path, 0.030, U, 7, tint=DARK)
    m.box((-1.16, -0.16, 0.55), (-0.90, 0.44, 1.10), U, 0.0, tint=DARK)
    m.cyl((-1.24, -0.52, 0.60), (-1.24, -0.52, 1.02), 0.125, U, 18, tint=GREY, bevel=0.03)
    m.cyl((-1.24, -0.52, 1.0), (-1.24, -0.52, 1.13), 0.05, U, 10, tint=DARK)
    m.box((-1.38, -1.12, 0.76), (-1.05, -0.78, 1.04), U, 0.015, tint=DARK)
    m.cyl((0.70, 0.95, 0.80), (0.70, -0.95, 0.80), 0.235, U, 22, tint=GREY, bevel=0.04)
    for s in (-1, 1):
        for z, x, r in ((1.10, 1.30, 0.020), (1.06, 1.33, 0.013)):
            m.tube([(s * x, -2.0, z), (s * x, 2.0, z)], r, U, 7, tint=DARK)
        for k in (-1, 1):
            a = Mesh()
            ladder(a, -5.910, -5.370)
            m.extend(a, {(1, -1): None, (-1, 1): TURN, (-1, -1): MIRROR_X, (1, 1): TURN @ MIRROR_X}[(s, k)])


def buffer_faces(m):
    """What other buffers have rubbed bright: a picture of its own, a half for each side."""
    for s, half in ((1, 0.0), (-1, 0.5)):
        ring = rounded(rect(-0.216, -0.161, 0.216, 0.161), 0.050, 4)
        m.add([V(s * 0.875 + p[0], -LENGTH / 2, BUFFER_Z + p[1]) for p in ring], "buffer",
              uv=[(half + (p[0] + 0.225) / 0.45 / 2, (p[1] + 0.225) / 0.45) for p in ring])


def end(m):
    """One end, y < 0"""
    for part in (shunter, buffer, step, guard):
        both(m, part)
    buffer_faces(m)
    hook_plate(m)
    socket(m)
    a, b = Mesh(), Mesh()
    both(a, hoses)
    middle(b)
    m.extend(a, move(y=1.400, z=-0.235))
    m.extend(b, move(y=1.400))
