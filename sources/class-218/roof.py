"""The roof: one vaulted sheet that comes down at the ends, and what stands on it. Places from [3] in measures.py, the rest from
"218 834-0 Stuttgart Hbf.jpg", "Meiningen Bahnhof DB-Baureihe 218 - 2026-06-26 HBP.jpg" and "Detailansicht von 218 411.jpg"."""
import math
import numpy as np
from body import corner, front_y, side_x
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.085, 0.087, 0.090), (0.035, 0.036, 0.038), (0.008, 0.008, 0.008)
RUST, ALU = (0.085, 0.048, 0.034, 0.15), (0.40, 0.40, 0.39, 0.6)
XC, YC = corner(EAVES)
# How far up the roof is, behind its front edge [3]
RISE = [(0, 0), (0.05, 0.13), (0.13, 0.30), (0.25, 0.46), (0.42, 0.60), (0.70, 0.735), (1.10, 0.85), (1.6, 0.93), (2.2, 0.985), (2.8, 1.0)]
END = -YC


def rise(d):
    return float(np.interp(d, *zip(*RISE)))


def point(d, t):
    """The roof, d behind its front edge, t from -1 to 1 across."""
    y = YC + d
    x = t * side_x(y, EAVES)
    y -= (YC - front_y(t * XC, EAVES)) * (1 - smooth(0, 2.6, d))
    return V(x, y, EAVES + CROWN * rise(d) * (1 - abs(t) ** 2.2))


def height(x, y):
    d = -abs(y) - YC
    return point(d, min(abs(x) / side_x(y, EAVES), 1.0))[2]


def up(x, y, h=0.0):
    return V(x, y, height(x, y) + h)


def skin(m):
    ts = np.array([-1, -0.94, -0.85, -0.72, -0.56, -0.38, -0.19, 0, 0.19, 0.38, 0.56, 0.72, 0.85, 0.94, 1])
    ds = [0, 0.03, 0.07, 0.13, 0.21, 0.32, 0.47, 0.68, 0.95, 1.3, 1.75, 2.25, 2.8]
    half = [[point(d, t) for t in ts] for d in ds]
    # Row by row towards the rear, and the other end the same turned round
    rear = [[V(-p[0], -p[1], p[2]) for p in row[::-1]] for row in half[::-1]]
    P = np.array(half + rear)
    m.grid(P.transpose(1, 0, 2), "paint", isl="roof")


def raised(m, y0, y1, w, h, mat="paint", tint=None, ny=6):
    """A sheet that lies on the roof, with edges down to it."""
    xs, ys = np.linspace(-w, w, 11), np.linspace(y0, y1, ny)
    isl = "roof" if mat == "paint" else None
    m.grid([[up(x, y, h) for y in ys] for x in xs], mat, isl=isl, tint=tint)
    for x, f in ((-w, False), (w, True)):
        m.grid([[up(x, y, h) for y in ys], [up(x, y, -0.01) for y in ys]], mat, isl=isl, tint=tint, flip=not f)
    for y, f in ((y0, True), (y1, False)):
        m.grid([[up(x, y, h) for x in xs], [up(x, y, -0.01) for x in xs]], mat, isl=isl, tint=tint, flip=not f)


def cooler(m):
    """Over the radiators: a raised frame with two fields of slats on each side [3]"""
    y0, y1, w = -0.579, 1.943, 0.98
    raised(m, y0, y1, w, 0.045, U, GREY, 8)
    for s in (-1, 1):
        for a, b in ((y0 + 0.09, 0.64), (0.72, y1 - 0.09)):
            x0, x1 = 0.10, w - 0.07
            g = lambda x, y, h: up(s * x, y, 0.045 + h)
            q = [g(x0, a, 0.002), g(x1, a, 0.002), g(x1, b, 0.002), g(x0, b, 0.002)]
            # Slats across the vehicle
            n = 20
            for i in range(n):
                c0, c1 = a + (b - a) * i / n, a + (b - a) * (i + 0.72) / n
                xs = (x0, (x0 + x1) / 2, x1)
                for p, r in zip(xs, xs[1:]):
                    f = [g(p, c0, 0.006), g(r, c0, 0.006), g(r, c1, 0.030), g(p, c1, 0.030)]
                    m.add(f if s > 0 else f[::-1], U, tint=(0.10, 0.102, 0.105))
                    f = [g(p, c1, 0.030), g(r, c1, 0.030), g(r, c1, 0.002), g(p, c1, 0.002)]
                    m.add(f if s > 0 else f[::-1], U, tint=BLACK)
            for c in (a, b):
                m.tube([g(x, c, 0.016) for x in (x0, (x0 + x1) / 2, x1)], 0.020, U, 6, tint=GREY)
            for x in (x0, x1):
                m.tube([g(x, a, 0.016), g(x, b, 0.016)], 0.020, U, 6, tint=GREY)
            m.box(g(x1 + 0.02, (a + b) / 2 - 0.10, 0.0), g(x1 + 0.04, (a + b) / 2 + 0.10, 0.045), U, tint=GREY)


def exhausts(m):
    """A raised sheet over the engine with the two hoods, which lean outwards and get wider [3]"""
    raised(m, -3.742, -0.742, 0.62, 0.050, U, GREY, 8)
    y = -3.36
    for s in (-1, 1):
        z = height(0.2, y)
        lo = [V(s * x, y + b, z + 0.02) for x, b in ((0.10, -0.17), (0.34, -0.17), (0.34, 0.17), (0.10, 0.17))]
        hi = [V(s * x, y + b, z + h) for x, b, h in ((0.26, -0.225, 0.36), (0.58, -0.225, 0.29), (0.58, 0.225, 0.29), (0.26, 0.225, 0.36))]
        for i in range(4):
            j = (i + 1) % 4
            f = [lo[i], lo[j], hi[j], hi[i]]
            f = f if s > 0 else f[::-1]
            m.add(f, U, tint=RUST)
            mid = (sum(lo) + sum(hi)) / 8
            m.add([p + unit(mid - p) * 0.006 for p in f[::-1]], U, tint=(0.03, 0.022, 0.018))
        n = len(hi)
        c = sum(hi) / 4
        wide = [c + (p - c) * 1.10 for p in hi]
        for i in range(4):
            j = (i + 1) % 4
            for h, f in ((0.004, [hi[i], hi[j], wide[j], wide[i]]), (0.001, [wide[i], wide[j], hi[j], hi[i]])):
                m.add([p + V(0, 0, h) for p in f], U, tint=RUST)
        deep = [p * 0.55 + q * 0.45 for p, q in zip(lo, hi)]
        m.add(deep if newell(np.array(deep))[2] > 0 else deep[::-1], U, tint=BLACK)
        m.box((min(s * 0.05, s * 0.42), y - 0.24, z + 0.02), (max(s * 0.05, s * 0.42), y + 0.24, z + 0.060), U, 0.0, tint=GREY)
    for yy in np.arange(-2.7, -0.8, 0.42):
        for s in (-1, 1):
            m.box(up(s * 0.52, yy, 0.05), up(s * 0.52, yy, 0.05) + V(0.05, 0.05, 0.018), U, tint=ALU)


def fan(m, x, y, r=0.20):
    """A flat round cover of a ventilator."""
    p = up(x, y)
    n = unit(np.cross(up(x + 0.05, y) - up(x - 0.05, y), up(x, y + 0.05) - up(x, y - 0.05)))
    m.lathe([(r * 0.7, -0.03), (r * 0.7, 0.025), (r, 0.030), (r * 0.97, 0.050), (r * 0.6, 0.075), (0, 0.082)], U, p, n, 24, 40, tint=GREY)


def details(m):
    for y in (-6.02, -5.28):
        for s in (-1, 1):
            fan(m, s * 0.42, y + 0.10 * s, 0.19)
    for y in (4.02, 5.62):
        for s in (-1, 1):
            fan(m, s * 0.40, y, 0.19)
    m.lathe([(0.10, -0.03), (0.10, 0.05), (0.13, 0.055), (0.13, 0.085), (0, 0.10)], U, up(0, 3.30), (0, 0, 1), 20, 40, tint=GREY)
    # Aerials
    for y, h in ((6.10, 0.10), (-5.75, 0.07)):
        m.lathe([(0.045, -0.02), (0.045, 0.015), (0.030, 0.030), (0.022, h), (0, h + 0.012)], U, up(0, y), (0, 0, 1), 14, 50, tint=(0.25, 0.25, 0.25))
    # Joints of the sheets, lids and eyes for lifting
    for y in (-4.05, -5.0, 2.06, 3.92, 5.15):
        line = [up(x, y, 0.003) for x in np.linspace(-1.02, 1.02, 13)]
        m.tube(line, 0.007, U, 5, tint=GREY)
    for s in (-1, 1):
        for a, b in ((-5.2, -3.80), (1.98, 5.15)):
            m.tube([up(s * 1.02, y, 0.003) for y in np.linspace(a, b, 5)], 0.006, U, 5, tint=GREY)
        for y in (-5.0, -4.3, 2.55, 3.45, 4.5):
            c = up(s * 0.95, y)
            m.tube([c + V(0, -0.03, -0.01), c + V(0, -0.03, 0.035), c + V(0, 0.03, 0.035), c + V(0, 0.03, -0.01)], 0.007, U, 6, tint=GREY)


def build(m):
    skin(m)
    cooler(m)
    exhausts(m)
    details(m)
