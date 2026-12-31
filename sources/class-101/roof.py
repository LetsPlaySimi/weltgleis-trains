"""The roof of the machine room: three parts with slopes and air inlets, covers beside the equipment, two pantographs, bus bar and horns.

Lengths and heights from the side view [3], everything across from photos taken from bridges [4], see measures.py.
"""
import math
import numpy as np
from body import RB, SECTION, both
from ends import bolt, rounded_path
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
SOOT, ALU, CARBON = (0.055, 0.052, 0.049), (0.40, 0.41, 0.42, 0.4), (0.06, 0.06, 0.063, 0.2)
CERAMIC, WHITE, RED = (0.120, 0.060, 0.045), (0.45, 0.47, 0.42), (0.36, 0.035, 0.020)
JOINT = 1.35  # [5]
UP = V(SIDE, 0, WALL_TOP), V(1.112, 0, ROOF)  # the slope, in line with that of the cab
WIRE = 5.5
PANTOGRAPH = 5.39  # [5] the middle of the head from the middle of the vehicle


T0, T1 = 0.215, 0.930  # [5] lower and upper edge of the frames of the inlets


def slope(y, t):
    return V(UP[0][0] + (UP[1][0] - UP[0][0]) * t, y, UP[0][2] + (UP[1][2] - UP[0][2]) * t)


NORMAL = unit(np.cross(slope(1, 0) - slope(0, 0), slope(0, 1) - slope(0, 0)))
if NORMAL[0] < 0:
    NORMAL = -NORMAL
# [5] Air inlets of the side x > 0: one behind the front cab, two before the rear one. The other side is this one turned round.
INLETS = [(-5.825, -4.570), (2.535, 3.770), (4.570, 5.830)]


def out(y, t, h):
    return slope(y, t) + NORMAL * h


def shell(m):
    """x > 0, all three parts"""
    g = 0.018
    a0 = -CAB_END - 0.004
    for a, b in ((-a0, -JOINT - g), (-JOINT + g, JOINT - g), (JOINT + g, a0)):
        frames = [rect(y0, T0, y1, T1) for y0, y1 in INLETS if y0 > a and y1 < b]
        gut = rect(a + (0.04 if a < -2 else 0.10), 0.085, b - (0.04 if b > 2 else 0.10), 0.180)
        low = RB / np.linalg.norm(UP[1] - UP[0])  # where the rounded edge ends
        m.surface(slope, [(a, low), (b, low), (b, 1.0), (a, 1.0)], "paint", holes=[*frames, gut], isl="side", step=(9, 9))
        # The rounded edge to the side, which goes on from the cab
        m.grid([[V(p[0], y, p[2]) for p in SECTION[-6:]] for y in (a, b)], "paint", isl="side", flip=True)
        inlet_strip(m, gut)
        for y0, y1 in INLETS:
            if y0 > a and y1 < b:
                inlet(m, y0, y1)
        m.grid([[V(x, y, ROOF + 0.012 * (1 - (x / 1.112) ** 2)) for x in (0, 0.56, 1.112)] for y in (a, b)], "paint", isl="roof", flip=True)
        for y, s in ((a, -1), (b, 1)):
            p = [slope(y, 0), slope(y, 1), V(0, y, ROOF + 0.012), V(0, y, 3.2), V(SIDE, y, 3.2)]
            p = [q - V(0.004 if q[0] > 0 else 0, 0, 0.004) for q in p]
            m.add(p if newell(np.array(p))[1] * s > 0 else p[::-1], "rubber")
        cover(m, a, b)
    # Eyes for lifting the roof parts, and rough places to step on
    for y in (-5.62, -JOINT - 0.14, JOINT + 0.14, 5.62):
        eye(m, 1.0, y)
    for s in (-1, 1):
        for i in range(8):
            y = s * (5.50 - i * 0.072)
            line = rounded([(0.80, y - 0.024), (1.02, y - 0.024 - s * 0.05), (1.02, y + 0.024 - s * 0.05), (0.80, y + 0.024)], 0.022, 3)
            m.surface(lambda x, q: V(x, q, ROOF + 0.007), line, "tread", step=(9, 9))


def eye(m, x, y):
    c = [V(x + 0.045 * math.cos(a), y, ROOF + 0.035 + 0.045 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]
    m.tube([V(x + 0.045, y, ROOF), *c, V(x - 0.045, y, ROOF)], 0.012, U, 7, tint=SOOT)


def inlet_strip(m, gut):
    """The long dark strip along the lower edge, with screws in front of a mesh."""
    (a, t0), _, (b, t1), _ = gut
    f = lambda y, t: out(y, t, -0.016)
    q = [f(a, t0), f(b, t0), f(b, t1), f(a, t1)]
    k, h = (b - a) * 10, np.linalg.norm(q[3] - q[0]) * 10
    m.add(q if newell(np.array(q))[0] > 0 else q[::-1], "mesh", uv=[(0, 0), (k, 0), (k, h), (0, h)] if newell(np.array(q))[0] > 0 else [(0, h), (k, h), (k, 0), (0, 0)])
    m.rim(slope, gut, U, 0.017, tint=DARK)
    n = round((b - a) / 0.30)
    for i in range(n + 1):
        y = a + 0.03 + (b - a - 0.06) * i / n
        bolt(m, out(y, t0 - 0.018, 0), NORMAL, 0.010, 0.007)


def inlet(m, y0, y1):
    """An air inlet in the slope: a frame of sheet with the mesh behind it, and a row of holes below."""
    t0, t1 = T0, T1
    h = 0.014
    o = rect(y0, t0, y1, t1)
    i = rect(y0 + 0.085, 0.395, y1 - 0.075, 0.785)
    f = lambda y, t: out(y, t, h)
    n = round((y1 - y0 - 0.2) / 0.135)
    drops = [circle(y0 + 0.10 + (y1 - y0 - 0.20) * k / n, t0 + 0.075, 0.017, 10, 0.017 / 0.707) for k in range(n + 1)]
    m.surface(f, o, "paint", holes=[i, *drops], step=(9, 9), isl="side")
    m.rim(f, o, "paint", h, isl="side_edge", inward=False)
    m.rim(f, i, U, 0.045, tint=DARK)
    for d in drops:
        m.rim(f, d, U, 0.02, tint=DARK)
    back = lambda y, t: out(y, t, -0.030)
    q = [back(*c) for c in i]
    k, l = (i[1][0] - i[0][0]) * 10, np.linalg.norm(q[3] - q[0]) * 10
    uv = [(0, 0), (k, 0), (k, l), (0, l)]
    up = newell(np.array(q))[0] > 0
    m.add(q if up else q[::-1], "mesh", uv=uv if up else uv[::-1])
    p = [out(*c, -0.006) for c in rect(y0 + 0.06, t0 + 0.03, y1 - 0.06, t0 + 0.12)]
    m.add(p if newell(np.array(p))[0] > 0 else p[::-1], U, tint=BLACK)
    for y in np.linspace(y0 + 0.035, y1 - 0.035, max(3, round((y1 - y0) / 0.28))):
        for t in (t0 + 0.025, t1 - 0.030):
            m.lathe([(0.008, 0), (0.006, 0.004), (0, 0.005)], "metal", out(y, t, h), NORMAL, 6)


def cover(m, a, b):
    """The plates that stand slanted beside the equipment, with a gap below them [3], [4]."""
    a2, b2 = max(a, -5.03) + (0.03 if a < -2 else 0), min(b, 5.03) - (0.03 if b > 2 else 0)
    lo, hi = (1.085, ROOF + 0.030), (0.800, HUMP)
    ends = lambda y, up: y + (-0.05 if y < -3 else 0.05 if y > 3 else 0.0) * up
    P = [V(lo[0], a2, lo[1]), V(lo[0], b2, lo[1]), V(hi[0], ends(b2, 1), hi[1]), V(hi[0], ends(a2, 1), hi[1])]
    n = unit(newell(np.array(P)))
    if n[2] < 0:
        P, n = P[::-1], -n
    # In the texture they are above the slopes, as one sees them from the side.
    m.add(P, "paint", isl="side")
    Q = [p - n * 0.006 for p in P]
    m.add(Q[::-1], U, tint=SOOT)
    for i in range(4):
        j = (i + 1) % 4
        m.add([P[i], Q[i], Q[j], P[j]], U, tint=GREY)
    # Its inner side goes down to the roof with brackets
    for y in np.linspace(a2 + 0.10, b2 - 0.10, max(2, round((b2 - a2) / 0.62))):
        m.prism([(lo[0] - 0.02, ROOF), (lo[0] - 0.02, lo[1] + 0.005), (hi[0] + 0.03, hi[1] - 0.03), (hi[0] + 0.10, ROOF)], U, (0, y + 0.004, 0), (1, 0, 0), (0, 0, 1), 0.008, tint=GREY)


def insulator(m, x, y, z0, z1, tint=CERAMIC, r=0.036, sheds=5, n=14, wide=2.2, foot=True):
    if foot:
        m.lathe([(r * 2.3, z0), (r * 2.3, z0 + 0.018), (r * 1.5, z0 + 0.022)], U, (x, y, 0), (0, 0, 1), n, 30, tint=SOOT)
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            bolt(m, (x + r * 1.95 * math.cos(a), y + r * 1.95 * math.sin(a), z0 + 0.018), (0, 0, 1), 0.010, 0.012)
    h0, h1 = z0 + 0.035, z1 - 0.025
    d = (h1 - h0) / sheds
    prof = [(r * 1.4, z0 + 0.018), (r * 1.4, h0)]
    for k in range(sheds):
        a = h0 + d * k
        prof += [(r, a + d * 0.20), (r * wide, a + d * 0.45), (r * wide, a + d * 0.55), (r, a + d * 0.95)]
    prof += [(r * 1.25, h1 + 0.001), (r * 1.25, z1), (0, z1)]
    m.lathe(prof[:2], U, (x, y, 0), (0, 0, 1), n, tint=SOOT)
    m.lathe(prof[1:-3], U, (x, y, 0), (0, 0, 1), n, 20, tint=tint)
    m.lathe(prof[-3:], U, (x, y, 0), (0, 0, 1), n, tint=SOOT)


def bar(m, path, w, h, tint, across=(0, 1, 0)):
    """A flat bar along points; `w` in the direction of `across`."""
    P = np.array(path, float)
    T = np.gradient(P, axis=0)
    ac = V(*across)
    rings = []
    for p, t in zip(P, T):
        up = unit(np.cross(unit(t), ac))
        rings.append([p + ac * w / 2 + up * h / 2, p - ac * w / 2 + up * h / 2, p - ac * w / 2 - up * h / 2, p + ac * w / 2 - up * h / 2])
    R = np.array(rings)
    for k in range(4):
        m.grid(R[:, [k, (k + 1) % 4]], U, tint=tint)
    m.add(R[0], U, tint=tint)
    m.add(R[-1][::-1], U, tint=tint)


def pantograph(m, height=None):
    """The head is above x = 0, y = 0, the knee towards +y. `height`: of the contact wire, or None if it is lowered. After photos [4]."""
    z, zf = ROOF + 0.012, 4.185
    # Three insulators; the two in front are at the ends of wings
    for x, y in ((-0.57, 0.12), (0.57, 0.12), (0.0, 1.02)):
        insulator(m, x, y, z - 0.004, zf - 0.03, SOOT if x < 0 else CERAMIC, 0.040, 5, 14)
    for s in (-1, 1):
        m.prism(rounded([(s * 0.24, -0.02), (s * 0.60, 0.055), (s * 0.66, 0.12), (s * 0.60, 0.185), (s * 0.24, 0.30)], 0.02, 2), U, (0, 0, zf - 0.030), (1, 0, 0), (0, 1, 0), 0.020, tint=SOOT)
        bolt(m, (s * 0.57, 0.12, zf - 0.010), (0, 0, 1), 0.020, 0.018)
        m.box((s * 0.26 - 0.022, -0.16, zf - 0.03), (s * 0.26 + 0.022, 0.98, zf + 0.035), U, 0.0, tint=SOOT)
        # Loops at the front end
        m.tube(rounded_path([(s * 0.23, -0.15, zf), (s * 0.23, -0.22, zf), (s * 0.12, -0.22, zf), (s * 0.12, -0.15, zf)], 0.03), 0.011, U, 6, tint=SOOT)
    m.box((-0.28, -0.17, zf - 0.03), (0.28, -0.125, zf + 0.035), U, 0.0, tint=SOOT)
    m.box((-0.28, 0.955, zf - 0.03), (0.28, 1.005, zf + 0.035), U, 0.0, tint=SOOT)
    m.box((-0.10, 0.92, zf - 0.032), (0.10, 1.10, zf - 0.012), U, 0.0, tint=SOOT)
    pivot = V(0, 0.40, 4.285)
    m.cyl((-0.30, pivot[1], pivot[2]), (0.30, pivot[1], pivot[2]), 0.052, U, 14, tint=SOOT, bevel=0.007)
    for x in (-0.26, 0.26):
        m.prism(rounded([(0.27, zf + 0.03), (0.53, zf + 0.03), (0.455, pivot[2] + 0.055), (0.345, pivot[2] + 0.055)], [0, 0, 0.04, 0.04], 3), U, (x - 0.014, 0, 0), (0, 1, 0), (0, 0, 1), 0.028, tint=SOOT)
        bolt(m, (x + math.copysign(0.014, x), pivot[1], pivot[2]), (math.copysign(1, x), 0, 0), 0.020, 0.014)
    # The arms: where the knee is follows from their lengths
    L1, L2 = 1.70, 2.12
    head = V(0, 0.0, 4.325 if height is None else height - 0.125)
    d = np.linalg.norm(head - pivot)
    a = (L1**2 - L2**2 + d**2) / (2 * d)
    k = math.sqrt(max(L1**2 - a**2, 0))
    e = unit(head - pivot)
    sideways = V(0, -e[2], e[1])
    knee = max((pivot + e * a + sideways * k * s for s in (-1, 1)), key=lambda q: q[1]) if height is not None else pivot + unit(V(0, 1, 0.012)) * L1
    la, ua = unit(knee - pivot), unit(head - knee)
    m.cyl(pivot, pivot + la * 0.30, 0.074, U, 14, tint=SOOT, r2=0.060)
    m.cyl(pivot + la * 0.30, knee, 0.060, U, 14, tint=SOOT, r2=0.050)
    m.cyl(knee + V(-0.20, 0, 0), knee + V(0.20, 0, 0), 0.034, U, 12, tint=SOOT, bevel=0.0)
    # Upper arm: two strong tubes, wider apart at the head
    over = knee - ua * 0.05
    for s in (-1, 1):
        A, B = over + V(s * 0.17, 0, 0), head + V(s * 0.43, 0, 0)
        m.cyl(A, A + (B - A) * 0.12, 0.040, U, 10, tint=BLACK)
        m.cyl(A + (B - A) * 0.10, B, 0.031, U, 8, tint=BLACK, r2=0.024)
        m.cyl(A + (B - A) * 0.30, head + V(-s * 0.40, 0, 0) - ua * 0.25, 0.0035, U, 4, tint=ALU)
        m.cyl(knee + V(s * 0.185, 0, 0), knee + V(s * 0.225, 0, 0), 0.048, U, 14, tint=SOOT, bevel=0.0)
    m.cyl(head + V(-0.50, 0, 0), head + V(0.50, 0, 0), 0.020, U, 8, tint=SOOT)
    # The rod below the upper arm that keeps the head level
    m.cyl(knee + V(0.10, 0, 0.0) - V(0, 0, 0.07), head + V(0.10, 0.04, -0.06), 0.012, U, 7, tint=BLACK)
    # Lever at the knee, and the rod that makes the arms move together
    down = unit(np.cross(V(1, 0, 0), ua)) if height is not None else V(0, 0.55, -0.83)
    if down[2] > 0:
        down = -down
    tip = over - ua * 0.08 + down * 0.17
    for s in (-1, 1):
        m.cyl(over + V(s * 0.05, 0, 0), tip + V(s * 0.02, 0, 0), 0.020, U, 7, tint=SOOT)
    m.cyl(tip, V(0, 0.98, zf + 0.045), 0.0145, U, 8, tint=SOOT)
    for s in (-1, 1):
        m.cable([knee + V(s * 0.12, -0.10, -0.03), knee + V(s * 0.13, -0.03, -0.14), knee + V(s * 0.12, 0.05, -0.12), knee + V(s * 0.13, 0.07, -0.02)], 0.009, "rubber", 5, 8)
    # Bellows that lift it: two rubber rings in a holder, in front of the pivot
    c = V(0.0, -0.05, zf + 0.115)
    ring = [(0.05, 0.0), (0.115, 0.012), (0.130, 0.035), (0.115, 0.058), (0.095, 0.064), (0.115, 0.070), (0.130, 0.093), (0.115, 0.116), (0.05, 0.128)]
    m.lathe(ring, "rubber", c, (0, 1, 0), 18, 60)
    for y in (-0.075, 0.082):
        m.prism(rounded([(-0.13, zf + 0.03), (0.13, zf + 0.03), (0.09, zf + 0.21), (-0.09, zf + 0.21)], 0.03, 3), U, (0, y, 0), (1, 0, 0), (0, 0, 1), 0.012, tint=SOOT)
    m.cyl((0.0, 0.08, zf + 0.115), (0.0, 0.34, zf + 0.16), 0.014, U, 7, tint=ALU)
    for s in (-1, 1):
        m.cable([V(s * 0.05, -0.05, zf + 0.18), V(s * 0.16, -0.16, zf + 0.22), V(s * 0.22, -0.24, zf + 0.15), V(s * 0.20, -0.14, zf + 0.06)], 0.013, "rubber", 6, 9)
        # Arched springs beside it
        q = spline([V(s * 0.15, -0.06, zf + 0.05), V(s * 0.155, 0.0, zf + 0.17), V(s * 0.16, 0.16, zf + 0.19), V(s * 0.17, 0.32, zf + 0.12)])
        bar(m, [q(t) for t in np.linspace(0, 1, 9)], 0.03, 0.007, SOOT, (1, 0, 0))
    # Damper, red with a rubber bellows
    m.cyl((0.12, 0.52, zf + 0.055), (0.12, 0.70, zf + 0.055), 0.028, U, 10, tint=RED, bevel=0.0)
    m.lathe([(0.02, 0)] + [(0.034 if i % 2 else 0.024, 0.018 * i) for i in range(9)] + [(0.02, 0.17)], "rubber", (0.12, 0.70, zf + 0.055), (0, 1, 0), 10, 60)
    m.box((-0.24, 0.50, zf - 0.005), (0.24, 0.55, zf + 0.030), U, 0.0, tint=SOOT)
    # Head: two strips that bend down at their ends, on sprung rockers, and two thin horns between them
    top = head[2] + 0.125
    for x in (-0.47, 0.47):
        m.box((x - 0.015, -0.27, head[2] - 0.012), (x + 0.015, 0.27, head[2] + 0.018), U, 0.0, tint=SOOT)
        for y in (-0.27, 0.27):
            m.box((x - 0.028, y - 0.020, head[2] - 0.035), (x + 0.028, y + 0.020, top - 0.045), U, 0.005, tint=SOOT)
            m.cyl((x - math.copysign(0.05, x), y * 0.75, head[2] + 0.035), (x - math.copysign(0.28, x), y * 0.75, head[2] + 0.035), 0.014, U, 7, tint=SOOT)
    xs = [-0.80, -0.775, -0.73, -0.67, -0.60, -0.52, 0.52, 0.60, 0.67, 0.73, 0.775, 0.80]
    dz = [0.215, 0.150, 0.085, 0.040, 0.012, 0.0]
    dz = dz + dz[::-1]
    for y in (-0.27, 0.27):
        bar(m, [(x, y, top - 0.034 - q) for x, q in zip(xs, dz)], 0.040, 0.030, ALU)
        m.box((-0.52, y - 0.018, top - 0.020), (0.52, y + 0.018, top), U, 0.0, tint=CARBON)
    hx = [0.0, 0.50, 0.66, 0.80, 0.90, 0.955, 0.975]
    hz = [0.055, 0.055, 0.065, 0.105, 0.175, 0.26, 0.345]
    for y in (-0.06, 0.06):
        for s in (-1, 1):
            m.tube([(s * x, y, top - q) for x, q in zip(hx[1:], hz[1:])], 0.013, U, 7, tint=SOOT)
        m.box((-0.50, y - 0.012, top - 0.070), (0.50, y + 0.012, top - 0.045), U, 0.0, tint=SOOT)
    # White hoses for the air, which keep the voltage away from the roof
    for s, dy in ((1, 0.0), (1, 0.07)):
        p = [V(0.10, 0.95 - dy, zf + 0.02), V(0.36, 1.02 - dy, zf + 0.06), V(0.58, 1.16 - dy, zf - 0.02), V(0.68, 1.27 - dy, z + 0.10), V(0.70, 1.33 - dy, z + 0.01)]
        c = spline(p)
        m.tube([c(t) for t in np.linspace(0, 1, 11)], 0.010, U, 6, tint=(0.6, 0.6, 0.56))


def horn(m, x, y, z, s, l, r):
    """A horn that sounds towards s * y, on a bracket [4]."""
    m.lathe([(0.018, 0), (0.020, l * 0.40), (0.030, l * 0.70), (r * 0.66, l * 0.92), (r, l), (r * 0.88, l), (0.022, l * 0.66), (0, l * 0.64)], U, (x, y, z), (0, s, 0), 18, 60, tint=RED)
    m.lathe([(0.030, -0.10), (0.052, -0.095), (0.062, -0.075), (0.062, -0.035), (0.045, -0.02), (0.020, 0.0)], U, (x, y, z), (0, s, 0), 18, 30, tint=RED)
    for i in range(10):
        a = i * math.pi / 5
        m.cyl((x + 0.056 * math.cos(a), y - s * -0.004 - s * 0.10, z + 0.056 * math.sin(a)), (x + 0.056 * math.cos(a), y - s * 0.03, z + 0.056 * math.sin(a)), 0.007, U, 5, tint=SOOT)
    m.box((x - 0.018, y + s * 0.02 - 0.006, z - 0.11), (x + 0.018, y + s * 0.02 + 0.006, z + 0.03), U, 0.0, tint=SOOT)


def cab_top(m):
    """Horns and antenna on the roof of a cab, y < 0 [4]."""
    h = lambda y: float(np.interp(y, [-7.35, CAB_END], [ROOF + 0.005, HUMP]))
    y = -6.10
    for x, l, r, dy in ((0.21, 0.24, 0.062, 0.0), (-0.11, 0.31, 0.078, 0.04)):
        horn(m, x, y + dy, h(y) + 0.115, -1, l, r)
        m.box((x - 0.05, y - 0.045 + dy, h(y) - 0.01), (x + 0.05, y + 0.01 + dy, h(y) + 0.012), U, 0.0, tint=SOOT)
    # Antenna: a cone on a plate
    y = -6.62
    m.lathe([(0.085, -0.02), (0.085, 0.010), (0.05, 0.016), (0.030, 0.022), (0.020, 0.16), (0.012, 0.175), (0, 0.18)], U, (0.03, y, h(y)), (0, -0.13, 1), 16, 40, tint=ALU)


def equipment(m):
    """Bus bar, main switch, transformers for measuring and surge arrester between the covers. A plausible arrangement after photos [4]."""
    z, zb = ROOF + 0.012, 4.125  # Seen from the side it is hidden behind the covers [5].
    line = [(0.42, 3.55), (0.42, 2.35), (0.42, 1.10), (0.30, -0.25), (0.42, -1.35), (0.42, -2.45), (0.42, -3.55)]
    for x, y in line:
        insulator(m, x, y, z, zb - 0.02, CERAMIC, 0.030, 4, 12)
        m.box((x - 0.03, y - 0.045, zb - 0.02), (x + 0.03, y + 0.045, zb - 0.004), U, 0.0, tint=ALU)
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        a, b = V(x0, y0, zb + 0.012), V(x1, y1, zb + 0.012)
        m.cyl(a, b, 0.016, U, 8, tint=ALU)
    for s in (-1, 1):
        # The tall light insulator beside the pantograph, with a rope of copper to its frame [4], [5]
        x, y = s * 0.70, s * 3.94
        insulator(m, x, y, z, 4.315, WHITE, 0.040, 5, 14)
        m.lathe([(0.012, 0), (0.012, 0.05), (0, 0.05)], U, (x, y, 4.315), (0, 0, 1), 8, tint=SOOT)
        c = spline([V(x, y, 4.345), V(x * 0.75, y + s * 0.10, 4.37), V(x * 0.42, y + s * 0.22, 4.26), V(x * 0.25, y + s * 0.40, 4.20)])
        m.tube([c(t) for t in np.linspace(0, 1, 10)], 0.017, "rubber", 7)
        c = spline([V(x, y, 4.34), V((x + 0.42) / 2, y - s * 0.15, 4.27), V(0.42, s * 3.55, zb + 0.01)])
        m.tube([c(t) for t in np.linspace(0, 1, 8)], 0.012, U, 6, tint=ALU)
    # Main switch
    m.box((-0.62, -0.60, z - 0.01), (0.02, 0.55, z + 0.05), U, 0.01, tint=GREY)
    for y in (-0.38, 0.0, 0.36):
        insulator(m, -0.30, y, z + 0.05, 4.10, (0.10, 0.09, 0.085), 0.040, 3, 14)
    m.cyl((-0.30, -0.44, 4.125), (-0.30, 0.42, 4.125), 0.045, U, 14, tint=ALU, bevel=0.008)
    bar(m, [(-0.30, -0.38, 4.14), (-0.05, -0.33, 4.14), (0.30, -0.25, 4.135)], 0.045, 0.008, ALU)
    insulator(m, -0.42, 1.95, z, 4.12, RED, 0.05, 5, 14)
    insulator(m, -0.42, -1.95, z, 4.11, CERAMIC, 0.055, 4, 14)
    bar(m, [(-0.42, 1.95, 4.12), (0.0, 1.60, 4.135), (0.42, 1.10, 4.135)], 0.035, 0.007, ALU)
    bar(m, [(-0.42, -1.95, 4.11), (0.0, -1.70, 4.13), (0.42, -1.35, 4.135)], 0.035, 0.007, ALU)
    c = spline([V(-0.30, 0.36, 4.12), V(-0.45, 0.72, 4.12), V(-0.55, 0.92, 4.06), V(-0.55, 1.05, z)])
    m.tube([c(t) for t in np.linspace(0, 1, 11)], 0.024, "rubber", 8)
    m.lathe([(0.09, 0), (0.09, 0.02), (0.045, 0.03), (0.035, 0.08)], U, (-0.55, 1.05, z), (0, 0, 1), 14, 40, tint=SOOT)
    for y in (-3.0, 3.0):
        grate(m, -0.35, y, 0.62, 1.10)


def grate(m, x, y, w, l):
    """An opening in the roof with a grating [4]."""
    z = ROOF + 0.014
    o, i = rect(x - w / 2, y - l / 2, x + w / 2, y + l / 2), rect(x - w / 2 + 0.03, y - l / 2 + 0.03, x + w / 2 - 0.03, y + l / 2 - 0.03)
    f = lambda a, b: V(a, b, z + 0.018)
    m.surface(f, o, U, holes=[i], step=(9, 9), tint=SOOT)
    m.rim(f, o, U, 0.022, tint=SOOT, inward=False)
    m.rim(f, i, U, 0.012, tint=SOOT)
    m.add([V(a, b, z + 0.007) for a, b in i], "mesh", uv=[(a * 10, b * 10) for a, b in i])


def build(m):
    """The whole roof between the cabs."""
    part = Mesh()
    shell(part)
    m.extend(part)
    m.extend(part, TURN)
    equipment(m)
    down, up = Mesh(), Mesh()
    pantograph(down)
    pantograph(up, WIRE)
    # The knees point to the middle. The rear one is up.
    m.extend(down, move(0, -PANTOGRAPH))
    m.extend(up, move(0, PANTOGRAPH) @ TURN)
