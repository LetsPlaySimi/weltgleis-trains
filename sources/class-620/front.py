"""The parts at the front of a driving car: lamps, display, wiper, coupler and snow plow. Places from [3]."""
import math
import numpy as np
import hood
from measures import *
from section import offset
from shapes import *
from shell import ALU, BLACK, DARK, GREY, LIGHT, STEEL, U, both

CAST = (0.22, 0.22, 0.21, 0.4)
RED, YELLOW, WHITE = (0.55, 0.02, 0.015), (0.70, 0.40, 0.01), (0.5, 0.5, 0.47)


def on_front(x, z):
    """A place on the hood with the direction to the outside."""
    e = 1e-3
    n = np.cross(hood.front(x + e, z) - hood.front(x - e, z), hood.front(x, z + e) - hood.front(x, z - e))
    n = unit(n)
    return hood.front(x, z), (n if n[1] < 0 else -n)


def lamps(m):
    """x > 0: above, the large lamp for white or red light, and below it, nearer to the middle, the headlight. [3]"""
    p, n = on_front(0.688, 1.684)
    m.lathe([(0.104, -0.01), (0.104, 0.004), (0.094, 0.009), (0.090, 0.003)], "trim", p, n, 22, 40)
    m.lathe([(0.091, 0.003), (0.05, 0.010), (0, 0.012)], "lens", p, n, 22, 60)
    x = unit(np.cross(V(0, 0, 1), n))
    y = np.cross(n, x)
    for r, k, turn in ((0.072, 15, 0.0), (0.047, 10, 0.2), (0.022, 5, 0.5)):
        for i in range(k):
            a = 2 * math.pi * (i + turn) / k
            q = p + x * r * math.cos(a) + y * r * math.sin(a) + n * 0.0085
            m.lathe([(0.0105, 0), (0.008, 0.006), (0, 0.007)], "light_tail" if i % 5 == 2 else "diode", q, n, 6, 60)
    p, n = on_front(0.50, 1.542)
    m.lathe([(0.080, -0.01), (0.080, 0.008), (0.073, 0.013), (0.067, 0.011), (0.063, 0.004)], "black", p, n, 20, 40)
    m.lathe([(0.064, 0.005), (0.050, 0.003), (0.034, 0.002)], "trim", p, n, 20, 50)
    m.lathe([(0.034, 0.002), (0.022, 0.006), (0, 0.007)], "light_head", p, n, 14, 50)
    m.lathe([(0.067, 0.010), (0.035, 0.016), (0, 0.018)], "lamp_glass", p, n, 20, 60)


def top_lamp(m):
    """The third headlight in its round housing above the windscreen."""
    p, d = V(0, -11.862, 3.676), unit(V(0, -1, 0.28))
    m.lathe([(0.126, -0.50), (0.126, -0.01), (0.121, 0.0), (0.108, 0.003)], "paint", p, d, 26, 40, isl="gray")
    m.lathe([(0.108, 0.003), (0.100, -0.012)], "black", p, d, 26, 20)
    m.lathe([(0.100, -0.012), (0.085, -0.028), (0.05, -0.040)], "trim", p, d, 24, 50)
    m.lathe([(0.05, -0.040), (0.03, -0.030), (0, -0.028)], "light_head", p, d, 18, 50)
    m.lathe([(0.100, -0.006), (0.06, 0.002), (0, 0.005)], "lamp_glass", p, d, 24, 60)


def slots(m):
    """x > 0: a lid with four vertical slots for air in the gray dome. [3]"""
    def patch(x0, x1, z0, z1, mat, d, **k):
        f = offset(hood.front, d)
        zs = np.linspace(z0, z1, 4)
        P = np.array([[f(x, z) for z in zs] for x in (x0, x1)])
        m.grid(P, mat, **k)
    f = hood.front
    ring = [(0.655, 3.545), (0.875, 3.545), (0.875, 3.725), (0.655, 3.755)]
    for (x0, z0), (x1, z1) in zip(ring, ring[1:] + ring[:1]):
        m.tube([offset(f, 0.0)(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in np.linspace(0, 1, 4)], 0.004, "rubber", 4, caps=False)
    for i in range(4):
        x = 0.690 + 0.044 * i
        patch(x, x + 0.022, 3.580, 3.705 - 0.007 * i, "hole", 0.003)


def sign():
    """The display behind the lower edge of the windscreen, as the lit part. The game writes the text."""
    m = Mesh()
    w, h, z = SIGN_FRONT
    f = offset(hood.front, 0.0015)
    xs = np.linspace(w / 2, -w / 2, 7)
    P = [[f(x, q) for q in (z - h / 2, z + h / 2)] for x in xs]
    N = [on_front(x, z)[1] for x in xs]
    for i in range(6):
        # Seen from the front, +X is on the right. Thus the text begins at -X.
        u0, u1 = 1 - i / 6, 1 - (i + 1) / 6
        m.add([P[i + 1][0], P[i][0], P[i][1], P[i + 1][1]], "sign", [N[i + 1], N[i], N[i], N[i + 1]], uv=[(u1, 0), (u0, 0), (u0, 1), (u1, 1)])
    return m


def wiper(m):
    """One arm with two rods, parked upright on the side +X. [3]"""
    def on(x, z, d):
        p, n = on_front(x, z)
        return p + n * d
    o = on(0.0, 3.47, 0.03)
    m.cyl(on(0.0, 3.47, -0.01), on(0.0, 3.47, 0.06), 0.038, "plastic", 12)
    for dx, d in ((0.0, 0.050), (0.055, 0.046)):
        m.tube([on(dx, 3.47 - dx * 0.4, d), on(0.16 + dx * 0.8, 3.32, d + 0.02), on(0.34 + dx * 0.3, 3.08, d + 0.02), on(0.515, 2.86, d)], 0.011, "plastic", 6)
    m.tube([on(0.49, 3.33, 0.035), on(0.505, 3.10, 0.034), on(0.52, 2.80, 0.034), on(0.545, 2.44, 0.035)], 0.012, "rubber", 6)
    m.box(on(0.515, 2.86, 0.045) - V(0.022, 0.015, 0.03), on(0.515, 2.86, 0.045) + V(0.022, 0.015, 0.03), "plastic")


def plow(m):
    """x > 0: the light gray sheet below the hood. Its lower edge is nearer to the middle, and its rear edge is slanting. [3]"""
    P = []
    for z, w, d, far in ((0.53, 0.93, 0.08, 6.6), (0.42, 0.90, 0.10, 6.2), (0.25, 0.84, 0.16, 5.2)):
        ts = np.array([0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6]) / 6 * far
        P.append([V(p[0] * w, p[1] + d, z) for p in (hood.at(t, 0.60) for t in ts)])
    m.grid(np.array(P), "paint", isl="plow")
    back = np.array(P) + V(0, 0.03, 0) - np.array([V(0.03, 0, 0) * min(i / 4, 1) for i in range(11)])[None]
    m.grid(back, U, tint=DARK, flip=True)
    for a, b, c, d in zip(P[2], P[2][1:], back[2], back[2][1:]):
        m.add([a, c, d, b], U, tint=DARK)
    m.box((0.45, -12.75, 0.30), (0.52, -12.1, 0.95), U, tint=DARK)


def behind(m):
    """x > 0: what is at the rear edge of the hood: a plate with the filler for the sand, a red cap and a yellow switch. [3]"""
    m.box((0.0, -12.40, 0.52), (1.20, -11.36, 0.94), U, tint=DARK, skip="-x")
    m.box((1.12, -11.36, 0.55), (1.30, -11.16, 0.94), U, 0.012, tint=(0.24, 0.245, 0.24))
    d = (0.90, 0.44, 0)
    m.lathe([(0.055, -0.06), (0.055, 0.03), (0.045, 0.045), (0, 0.05)], U, (1.27, -11.15, 0.79), d, 14, 40, tint=RED)
    m.lathe([(0.055, -0.08), (0.055, 0.03), (0.050, 0.038), (0, 0.038)], U, (1.27, -11.17, 0.655), d, 14, 40, tint=(0.40, 0.40, 0.38))
    m.box((1.20, -11.16, 0.85), (1.33, -11.04, 0.932), U, 0.010, tint=YELLOW)
    m.lathe([(0.030, 0), (0.030, 0.02), (0, 0.025)], U, (1.33, -11.10, 0.89), (1, 0, 0), 12, 40, tint=RED)


def opening(m):
    """The room for the coupler: dark walls, and sockets and hoses on both sides of the coupler. [3]"""
    w, z1 = hood.OPENING[0], hood.OPENING[1]
    y0, y1 = -13.02, -12.15
    for s in (-1, 1):
        x = s * (w + 0.02)
        p = [V(x, y0, 0.50), V(x, y1, 0.50), V(x, y1, 1.43), V(x, y0, 1.43)]
        m.add(p if s < 0 else p[::-1], U, tint=BLACK)
        # The edge of the skin
        front = [hood.front(s * w, z) for z in np.linspace(hood.LIP + 0.06, hood.OPENING[2] - 0.03, 5)]
        for a, b in zip(front, front[1:]):
            d = V(0, 0.16, 0)
            q = [a, a + d, b + d, b]
            m.add(q if s < 0 else q[::-1], "paint", isl="gray")
    m.add([V(-w - 0.02, y0, 1.43), V(w + 0.02, y0, 1.43), V(w + 0.02, y1, 1.43), V(-w - 0.02, y1, 1.43)][::-1], U, tint=BLACK)
    m.add([V(-w - 0.02, y1, 0.3), V(w + 0.02, y1, 0.3), V(w + 0.02, y1, 1.43), V(-w - 0.02, y1, 1.43)], U, tint=BLACK)
    xs = np.linspace(-w, w, 9)
    for a, b in zip(xs, xs[1:]):
        # The lip below and the edge above
        for z, sign_ in ((hood.LIP, 1), (1.373, -1)):
            p = [hood.front(a, z), hood.front(b, z), hood.front(b, z) + V(0, 0.22, 0), hood.front(a, z) + V(0, 0.22, 0)]
            m.add(p if sign_ > 0 else p[::-1], "paint" if sign_ > 0 else U, isl="gray" if sign_ > 0 else None, tint=DARK)
    m.box((-0.68, -12.75, 0.60), (0.68, -12.45, 0.74), U, 0.02, tint=GREY)
    for s in (-1, 1):
        # Air hoses and cables beside the shaft
        m.cable([(s * 0.50, -12.70, 1.10), (s * 0.44, -12.98, 0.86), (s * 0.30, -12.90, 0.72), (s * 0.18, -12.60, 0.80)], 0.022, "rubber", 6, 8)
        m.cable([(s * 0.36, -12.50, 1.28), (s * 0.32, -12.95, 1.12), (s * 0.27, -13.10, 0.94), (s * 0.22, -12.90, 0.84)], 0.016, "rubber", 6, 8)


def coupler(m):
    """An automatic coupler: a flat face with a cone and a cup, boxes for the electrical contacts at the sides. [1], [3]"""
    z, f = 1.00, -COUPLER
    face = rounded([(-0.20, 0.84), (0.20, 0.84), (0.215, 1.00), (0.20, 1.17), (-0.20, 1.17), (-0.215, 1.00)], 0.03, 2)
    o = (0, f + 0.06, 0)
    cup = circle(0.095, z, 0.075, 16)
    m.prism([(x, q) for x, q in face], U, (0, f + 0.16, 0), (1, 0, 0), (0, 0, 1), 0.10, 0.010, holes=[cup], tint=CAST)
    m.add([V(x, f + 0.13, q) for x, q in cup], U, tint=BLACK)
    m.lathe([(0.078, 0), (0.070, 0.05), (0.036, 0.11), (0.020, 0.125), (0, 0.128)], U, (-0.095, f + 0.06, z), (0, -1, 0), 16, 40, tint=STEEL)
    m.box((0.06, f + 0.05, z - 0.014), (0.13, f + 0.10, z + 0.014), U, tint=STEEL)
    # The head behind it, the shaft, and the joint
    m.box((-0.19, f + 0.16, 0.86), (0.19, f + 0.42, 1.14), U, 0.03, tint=CAST)
    m.cyl((0, f + 0.40, z), (0, -12.30, z), 0.085, U, 14, tint=CAST)
    m.cyl((0, f + 0.62, z), (0, f + 0.85, z), 0.12, U, 14, tint=DARK)
    # Contacts for the cables
    for s in (-1, 1):
        a, b = sorted((s * 0.235, s * 0.335))
        m.box((a, f + 0.10, 0.86), (b, f + 0.46, 1.16), U, 0.012, tint=DARK)
        q = [V(a + 0.02, f + 0.0985, 1.06), V(b - 0.02, f + 0.0985, 1.06), V((a + b) / 2, f + 0.0985, 1.11)]
        m.add(q, U, tint=YELLOW)
    # Connections for air above, and the handle to open it
    for x in (-0.07, 0.07):
        m.cyl((x, f + 0.045, 1.215), (x, f + 0.22, 1.215), 0.028, U, 10, tint=STEEL)
    m.box((-0.12, f + 0.10, 1.165), (0.12, f + 0.26, 1.19), U, tint=CAST)
    m.tube([(0.16, f + 0.30, 0.90), (0.28, f + 0.28, 0.74), (0.40, f + 0.26, 0.66)], 0.014, U, 6, tint=STEEL)
    m.box((-0.06, f + 0.45, 0.80), (0.06, -12.45, 0.86), U, tint=DARK)


def build(whole):
    both(whole, hood.build)
    both(whole, lamps)
    both(whole, slots)
    both(whole, plow)
    both(whole, behind)
    top_lamp(whole)
    opening(whole)
    coupler(whole)
    wiper(whole)
    f = offset(hood.front, -0.0025)
    w, h, z = SIGN_FRONT
    whole.surface(f, rect(-w / 2 - 0.03, z - h / 2 - 0.02, w / 2 + 0.03, z + h / 2 + 0.02), "screen", step=(0.2, 0.3))
