"""Buffers, coupling, hose, steps and handles at an end of a wagon. All is built for the end at +Y; the other one is the same, turned.

Buffers stand 1.75 m apart and 1.06 m above the rails; their heads are 450 x 340 mm (catalogue of DB Cargo, wagon Falns 121). The coupling
is after photos, its sizes are estimates.
"""
import math
import numpy as np
from shapes import *

U = "underframe"
CAST, STEEL, DARK = (0.050, 0.050, 0.050), (0.30, 0.29, 0.28, 0.8), (0.030, 0.030, 0.031)
GREASE, RUBBER, YELLOW, RED = (0.045, 0.040, 0.034, 0.3), (0.016, 0.016, 0.017), (0.62, 0.36, 0.01), (0.40, 0.02, 0.015)
BUFFER_X, BUFFER_Z, BUFFER_LENGTH = 0.875, 1.06, 0.62


def bolt(m, p, axis, r=0.016, h=0.014, tint=STEEL):
    m.lathe([(r, 0), (r, h), (0, h)], U, p, axis, 6, tint=tint)


def path(points, r, n=2):
    """A path in space with round corners, for Mesh.tube."""
    P = [np.array(p, float) for p in points]
    out = [P[0]]
    for a, p, b in zip(P, P[1:], P[2:]):
        u, v = unit(a - p), unit(b - p)
        k = min(r, np.linalg.norm(a - p) * 0.49, np.linalg.norm(b - p) * 0.49)
        for t in np.linspace(0, 1, n + 1):
            out.append((1 - t) ** 2 * (p + u * k) + 2 * t * (1 - t) * p + t * t * (p + v * k))
    return out + [P[-1]]


def rail(m, points, r=0.016, tint=YELLOW, corner=0.06, mat=U):
    """A handrail of round steel."""
    m.tube(path(points, corner), r, mat, 6, tint=tint)


def buffer(m, s, y, tint=CAST, width=0.45):
    """From the beam at y - BUFFER_LENGTH to the head at y."""
    x, z, base = s * BUFFER_X, BUFFER_Z, y - BUFFER_LENGTH
    m.box((x - 0.18, base, z - 0.15), (x + 0.18, base + 0.028, z + 0.15), U, tint=tint)
    for a in (-0.14, 0.14):
        for b in (-0.11, 0.11):
            bolt(m, (x + a, base + 0.028, z + b), (0, 1, 0))
    m.lathe([(0.125, 0), (0.118, 0.33), (0.104, 0.335), (0.100, 0.335), (0.100, 0.53), (0.15, 0.585)], U, (x, base + 0.02, z), (0, 1, 0), 16, 30, tint=tint)
    w, h = width / 2, 0.17
    head = rounded([(-w, -h), (w, -h), (w, h), (-w, h)], 0.07, 3)
    # The face rubs on others: bare steel with grease, and a slight bulge
    m.prism([(-a, b) for a, b in head], U, (x, y - 0.045, z), (-1, 0, 0), (0, 0, 1), 0.038, tint=tint, smooth=40)
    face = inset(head, 0.012)
    n = len(face)
    for i in range(n):
        (a, b), (c, d) = face[i], face[(i + 1) % n]
        m.add([V(x, y, z), V(x - a, y - 0.007, z + b), V(x - c, y - 0.007, z + d)], U, tint=GREASE)


def coupling(m, y):
    """Hook and screw coupling, hanging. y: the face of the beam; the hook ends 0.36 m in front of it."""
    y = y + 0.36
    P = lambda a, b: (y + a, b)
    hook = rounded([P(-0.36, 1.10), P(-0.15, 1.10), P(-0.09, 1.16), P(-0.045, 1.16), P(-0.015, 1.08), P(-0.06, 1.0), P(-0.17, 0.975), P(-0.36, 0.995)], [0, 0, 0.02, 0.03, 0.05, 0.05, 0, 0], 2)
    m.prism(hook, U, (-0.027, 0, 0), (0, 1, 0), (0, 0, 1), 0.054, tint=CAST, smooth=50)
    c = y - 0.125
    m.cyl((-0.085, c, 1.045), (0.085, c, 1.045), 0.026, U, 8, tint=CAST)
    for s in (-1, 1):
        m.prism([(c - 0.030, 0.69), (c + 0.030, 0.69), (c + 0.026, 1.07), (c - 0.026, 1.07)], U, (s * 0.07 - 0.012, 0, 0), (0, 1, 0), (0, 0, 1), 0.024, tint=CAST)
    m.box((-0.05, c - 0.045, 0.665), (0.05, c + 0.045, 0.755), U, tint=CAST)
    m.cyl((-0.105, c, 0.71), (0.105, c, 0.71), 0.026, U, 8, tint=CAST)
    m.cyl((0, c, 0.38), (0, c, 0.67), 0.024, U, 8, caps=False, tint=GREASE)
    m.tube(path([(-0.075, c, 0.40), (-0.075, c - 0.02, 0.60), (0, c - 0.045, 0.66), (0.075, c - 0.02, 0.60), (0.075, c, 0.40)], 0.06, 1), 0.020, U, 5, tint=CAST)
    m.box((-0.055, c - 0.04, 0.35), (0.055, c + 0.04, 0.43), U, tint=CAST)


def hose(m, s, y):
    """The brake pipe with its red tap at x = s * 0.38. Freight wagons have only this one."""
    o = V(s * 0.38, y + 0.06, 0.98)
    m.cyl(o - V(0, 0.10, 0), o + V(0, 0.03, 0), 0.026, U, 8, tint=CAST)
    m.cyl(o + V(0, 0.01, 0.03), o + V(0, 0.04, -0.09), 0.026, U, 8, tint=CAST)
    m.box(o + V(-0.012, 0.0, 0.03), o + V(0.012, 0.02, 0.15), U, tint=RED)
    e = o + V(s * 0.10, 0.02, -0.46)
    m.cable([o + V(0, 0.04, -0.08), o + V(s * 0.005, 0.12, -0.24), o + V(s * 0.03, 0.11, -0.42), o + V(s * 0.07, 0.05, -0.49), e], 0.023, U, 6, 9, tint=RUBBER)
    m.cyl(e, e + V(s * 0.05, -0.01, 0.03), 0.028, U, 6, tint=CAST)


def corner(m, s, y, low=0.50, out=1.30, tint=CAST, rail_tint=YELLOW):
    """What the shunter needs at a corner: a step below the beam, and a bent handle under the buffer."""
    for z in (low,):
        m.box((s * (out - 0.34), y - 0.24, z), (s * out, y - 0.02, z + 0.025), U, tint=tint)
        for x in (out - 0.33, out - 0.01):
            m.box((s * (x - 0.008), y - 0.15, z), (s * (x + 0.008), y - 0.10, 0.92), U, tint=tint)
    rail(m, [(s * 0.56, y, 0.90), (s * 0.56, y + 0.22, 0.84), (s * 1.16, y + 0.22, 0.84), (s * 1.16, y, 0.90)], 0.013, rail_tint, 0.07)


def lamp_bracket(m, s, y, x=1.16, z=1.28):
    """The holder for the tail lamp."""
    m.box((s * x - 0.03, y, z - 0.07), (s * x + 0.03, y + 0.018, z + 0.07), U, tint=CAST)
    m.box((s * x - 0.045, y + 0.018, z - 0.05), (s * x + 0.045, y + 0.026, z + 0.07), U, tint=CAST)


def tow_hook(m, s, y, x=1.24, z=0.98, tint=YELLOW):
    """The yellow hook for a rope at the side sill, upside down like a T with two horns."""
    a = [(-0.07, 0.0), (0.07, 0.0), (0.05, -0.10), (0.05, -0.15), (0.10, -0.13), (0.13, -0.17), (0.07, -0.22), (-0.07, -0.22), (-0.13, -0.17), (-0.10, -0.13), (-0.05, -0.15), (-0.05, -0.10)]
    m.prism([(s * -u, v) if s < 0 else (u, v) for u, v in a], U, (s * x + (0 if s > 0 else -0.03), y, z), (0, 1, 0), (0, 0, 1), 0.03, tint=tint)


def end(m, length, tint=CAST, width=0.45, steps=True):
    """Everything above for the end at +Y of a wagon of this length. Its beam has to stand at length / 2 - BUFFER_LENGTH."""
    y, base = length / 2, length / 2 - BUFFER_LENGTH
    for s in (-1, 1):
        buffer(m, s, y, tint, width)
        hose(m, s, base)
        lamp_bracket(m, s, base)
        if steps:
            corner(m, s, base)
    coupling(m, base)
    m.box((-0.20, base, 0.90), (0.20, base + 0.03, 1.20), U, tint=tint)


def both(m, build):
    """Adds what `build` makes for the end at +Y to both ends."""
    one = Mesh()
    build(one)
    m.extend(one)
    m.extend(one, TURN)
