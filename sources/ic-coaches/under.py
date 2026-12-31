"""Buffers, coupling and hoses at an end of the coach. Built for the end at +Y; `y` is where the plates of the buffers are."""
import math
import numpy as np
from body import DARK, BLACK, GREY, U
from measures import *
from shapes import *

CAST, STEEL, ALU = (0.055, 0.056, 0.058), (0.30, 0.30, 0.30, 0.8), (0.40, 0.40, 0.39, 0.6)
RED, YELLOW = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01)
BUFFER_Z = 1.06


def bolt(m, p, axis, r=0.014, h=0.012, tint=STEEL):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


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


def buffer(m, s, y, base):
    """One buffer at x = s * 0.875 from the beam at `base` to the plate at y. The plates are wide with cut corners [3]."""
    x, z = s * 0.875, BUFFER_Z
    m.box((x - 0.19, base, z - 0.17), (x + 0.19, base + 0.03, z + 0.17), U, tint=GREY)
    for a in (-0.15, 0.15):
        for b in (-0.13, 0.13):
            bolt(m, (x + a, base + 0.03, z + b), (0, 1, 0), 0.016, 0.014)
    d = y - base
    m.lathe([(0.125, 0), (0.125, d * 0.55), (0.115, d * 0.57), (0.100, d * 0.57), (0.100, d - 0.07), (0.14, d - 0.045)], U, (x, base + 0.02, z), (0, 1, 0), 20, 30, tint=CAST)
    w, h = 0.30, 0.18
    plate = rounded([(-w, -h * 0.55), (-w * 0.62, -h), (w * 0.62, -h), (w, -h * 0.55), (w, h * 0.55), (w * 0.62, h), (-w * 0.62, h), (-w, h * 0.55)], 0.03, 2)
    m.prism([(-a, b) for a, b in plate], U, (x, y - 0.036, z), (-1, 0, 0), (0, 0, 1), 0.035, 0.008, tint=CAST, smooth=40)
    # The face that rubs on others has a picture of its own, a half for each side
    face = inset(plate, 0.010)
    half = 0.0 if s > 0 else 0.5
    m.add([V(x - a, y, z + b) for a, b in face], "buffer", uv=[(half + (a / w * 0.5 + 0.5) / 2, b / h * 0.5 + 0.5) for a, b in face])


def hose(m, x, y, z, tint, side):
    """A brake pipe with its tap, hanging in its holder."""
    o = V(x, y, z)
    m.cyl(o - V(0, 0.10, 0), o + V(0, 0.02, 0), 0.028, U, 10, tint=tint)
    m.cyl(o + V(0, 0.0, 0.03), o + V(0, 0.03, -0.09), 0.026, U, 10, tint=CAST)
    m.box(o + V(-0.012, 0.0, 0.02), o + V(0.012, 0.022, 0.14), U, tint=tint)
    e = o + V(side * 0.10, -0.02, -0.52)
    m.cable([o + V(0, 0.03, -0.08), o + V(side * 0.005, 0.085, -0.26), o + V(side * 0.03, 0.07, -0.46), o + V(side * 0.07, 0.02, -0.54), e], 0.0225, "rubber", 7, 12)
    m.cyl(e, e + V(side * 0.05, -0.02, 0.03), 0.028, U, 8, tint=CAST)


def coupling(m, y):
    """Hook and screw coupling, hung up. y: the point of the hook."""
    P = lambda a, b: (y + a, b)
    hook = rounded([P(-0.34, 1.10), P(-0.15, 1.10), P(-0.09, 1.16), P(-0.045, 1.16), P(-0.015, 1.08), P(-0.06, 1.0), P(-0.17, 0.975), P(-0.34, 0.995)], [0, 0.03, 0.02, 0.03, 0.05, 0.05, 0.05, 0], 2)
    m.prism(hook, U, (-0.027, 0, 0), (0, 1, 0), (0, 0, 1), 0.054, 0.008, tint=CAST, smooth=50)
    c = y - 0.125
    m.cyl((-0.085, c, 1.045), (0.085, c, 1.045), 0.026, U, 10, tint=CAST)
    for s in (-1, 1):
        link = rounded([(-0.034, 0.0), (0.034, 0.0), (0.026, 0.10), (0.024, 0.30), (0.038, 0.40), (-0.038, 0.40), (-0.024, 0.30), (-0.026, 0.10)], 0.03, 2)
        m.prism([(c + a, 0.68 + b) for a, b in link], U, (s * 0.07 - 0.012, 0, 0), (0, 1, 0), (0, 0, 1), 0.024, tint=CAST, smooth=50)
    m.box((-0.05, c - 0.045, 0.665), (0.05, c + 0.045, 0.755), U, 0.012, tint=CAST)
    m.cyl((-0.105, c, 0.71), (0.105, c, 0.71), 0.026, U, 10, tint=STEEL)
    m.cyl((0, c, 0.36), (0, c, 0.67), 0.024, U, 10, tint=(0.10, 0.10, 0.10, 0.6))
    m.tube(rounded_path([(-0.075, c, 0.40), (-0.075, c - 0.02, 0.60), (0, c - 0.045, 0.66), (0.075, c - 0.02, 0.60), (0.075, c, 0.40)], 0.06, 2), 0.020, U, 7, tint=CAST)
    m.box((-0.055, c - 0.04, 0.35), (0.055, c + 0.04, 0.43), U, 0.012, tint=CAST)


def equipment(m, y, base, hoses=True):
    """All of an end. base: the front of the beam."""
    for s in (-1, 1):
        buffer(m, s, y, base)
    coupling(m, y - 0.05)
    # The beam with ribs, and the box of the draw gear in its middle
    m.box((-0.24, base, 0.88), (0.24, base + 0.05, 1.20), U, 0.01, tint=GREY)
    for x in (-0.20, 0.20):
        for z in (0.92, 1.16):
            bolt(m, (x, base + 0.05, z), (0, 1, 0), 0.018, 0.016)
    for s in (-1, 1):
        hose(m, s * 0.44, base + 0.12, 1.02, RED if s > 0 else YELLOW, s)
        hose(m, s * 0.60, base + 0.12, 1.00, YELLOW if s > 0 else RED, s)
        # The cable for the electric line of the train, with its socket below the buffer
        m.box((s * 0.80, base - 0.02, 0.66), (s * 0.98, base + 0.13, 0.82), U, 0.012, tint=GREY)
        m.box((s * 0.79, base + 0.12, 0.79), (s * 0.99, base + 0.17, 0.83), U, tint=CAST)
    # Bar and step for the shunter at the corner on the right, seen from outside
    m.tube(rounded_path([(-0.70, base, 0.80), (-0.70, base + 0.17, 0.76), (-1.05, base + 0.17, 0.76), (-1.05, base, 0.80)], 0.05, 2), 0.013, U, 6, tint=BLACK)


def coach_end(m, e):
    """Below the end wall of a coach: the beam, and the plate behind it."""
    a = Mesh()
    base = 12.60
    a.box((-1.30, base - 0.16, 0.84), (1.30, base, 1.27), U, 0.012, tint=GREY)
    a.box((-1.20, base - 0.55, 0.42), (1.20, base - 0.30, 0.90), U, 0.012, tint=(0.085, 0.083, 0.078))
    a.box((-0.36, base - 0.302, 0.45), (0.36, base - 0.288, 0.80), U, tint=(0.085, 0.083, 0.078))
    for x in (-0.32, 0.32):
        for z in (0.48, 0.77):
            bolt(a, (x, base - 0.288, z), (0, 1, 0), 0.016)
    # The underside of the gangway
    a.add([V(-1.28, base - 0.16, 1.268), V(1.28, base - 0.16, 1.268), V(1.28, END, 1.268), V(-1.28, END, 1.268)][::-1], U, tint=DARK)
    for s in (-1, 1):
        a.box((s * 1.02, 11.70, 0.88), (s * 1.10, base, 1.0), U, tint=DARK)
    equipment(a, LENGTH / 2, base)
    m.extend(a, None if e > 0 else TURN)


def nose_end(m):
    """In the mouth of the driving trailer. Turned from +Y to the front."""
    a = Mesh()
    base = 12.58
    equipment(a, LENGTH / 2, base)
    # Covers around the buffers, which narrow towards the front [3]
    for s in (-1, 1):
        x = s * 0.90
        r0, r1 = rect(x - 0.27, BUFFER_Z - 0.20, x + 0.27, BUFFER_Z + 0.20, 0.06, 2), rect(x - 0.17, BUFFER_Z - 0.145, x + 0.17, BUFFER_Z + 0.145, 0.05, 2)
        P = np.array([[V(p[0], 12.52, p[1]) for p in r0], [V(p[0], 13.08, p[1]) for p in r1]])
        a.grid(P, U, closed_v=True, flip=False, tint=(0.10, 0.102, 0.106))
        a.add([V(p[0], 13.08, p[1]) for p in r1][::-1], U, tint=DARK)
    # The strong tube across the mouth, and steps for the shunter on one side
    a.cyl((-0.80, 12.72, 0.60), (0.80, 12.72, 0.60), 0.045, U, 10, tint=(0.11, 0.105, 0.10))
    a.box((1.07, 12.60, 0.42), (1.11, 12.78, 0.98), U, tint=GREY)
    for z in (0.50, 0.76):
        a.box((1.08, 12.60, z), (1.27, 12.80, z + 0.02), U, tint=GREY)
    m.extend(a, TURN)
