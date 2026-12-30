"""The roof of the machine room with the equipment of the multi-system version (MS): four pantographs, two at each end.

Places from the side view [2] and, across, from photos of 193 206 and 193 214 taken from bridges [3], see measures.py.
"""
import math
import numpy as np
from body import SECTION, both
from ends import bolt, rounded_path
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.077, 0.080), (0.040, 0.041, 0.043), (0.012, 0.012, 0.013)
RED, ALU, CARBON = (0.19, 0.014, 0.020), (0.46, 0.47, 0.48, 0.35), (0.06, 0.06, 0.063, 0.2)
CERAMIC, BLUE, WHITE = (0.105, 0.085, 0.075), (0.06, 0.12, 0.26), (0.62, 0.62, 0.60)
TOP, TOP_MID = 3.69, 3.76  # [2]
JOINT = 1.868  # [2]
EDGE, EDGE_MID = 1.22, 1.185


def shell(m):
    """x > 0, all three parts"""
    g = 0.007
    parts = [(CAB_END + 0.004, -JOINT - g, TOP, EDGE), (-JOINT + g, JOINT - g, TOP_MID, EDGE_MID), (JOINT + g, -CAB_END - 0.004, TOP, EDGE)]
    gut = [(SIDE, WALL_TOP), (SIDE + 0.008, WALL_TOP + 0.002), (SIDE + 0.008, WALL_TOP + 0.022), (1.372, WALL_TOP + 0.022), (1.372, 3.372), (1.405, 3.385)]
    grilles = {0: [(-5.83, -4.50), (-4.46, -3.12)], 1: [], 2: [(3.20, 4.47)]}
    covers = {0: [(0.36, -2.93, 1.13, -2.06)], 1: [], 2: [(0.36, 2.04, 1.13, 2.96)]}
    for i, (a, b, z, e) in enumerate(parts):
        for p, q in zip(gut, gut[1:]):
            m.add([V(p[0], a, p[1]), V(p[0], b, p[1]), V(q[0], b, q[1]), V(q[0], a, q[1])], U, tint=DARK)
        s0, s1 = V(gut[-1][0], 0, gut[-1][1]), V(e, 0, z)
        f = lambda y, t, s0=s0, s1=s1: V(s0[0] + (s1[0] - s0[0]) * t, y, s0[2] + (s1[2] - s0[2]) * t)
        frames = [rect(y0, 0.10, y1, 0.93) for y0, y1 in grilles[i]]
        m.surface(f, [(a, 0), (b, 0), (b, 1), (a, 1)], "paint", holes=frames, isl="side", step=(9, 9))
        top = lambda x, y, z=z, e=e: V(x, y, z + 0.022 * (1 - (x / e) ** 2))
        holes = [rect(*c) for c in covers[i]]
        m.surface(top, [(0, a), (0.4, a), (0.8, a), (e, a), (e, b), (0.8, b), (0.4, b), (0, b)], "paint", holes=holes, isl="roof", step=(0.41, 9))
        n = unit(np.cross(f(1, 0) - f(0, 0), f(0, 1) - f(0, 0)))
        for y0, y1 in grilles[i]:
            slope_grille(m, f, n, y0, y1)
        for c in covers[i]:
            top_grille(m, top, c)
        # Brackets with bolts along the gutter
        k = round((b - a) / 0.49)
        for j in range(k):
            y = a + (b - a) * (j + 0.5) / k
            m.prism([(1.372, 3.30), (1.414, 3.30), (1.400, 3.375), (1.372, 3.365)], U, (0, y + 0.006, 0), (1, 0, 0), (0, 0, 1), 0.012, tint=GREY)
            m.lathe([(0.013, 0), (0.013, 0.02), (0.008, 0.022), (0.008, 0.04), (0, 0.04)], U, (1.398, y + 0.03, 3.292), (0, 0, 1), 6, tint=(0.5, 0.5, 0.5, 0.8))
        # Eyes for lifting the roof
        for y in (a + 0.12, b - 0.12):
            m.prism(rounded([(y - 0.035, 0), (y + 0.035, 0), (y + 0.035, 0.07), (y - 0.035, 0.07)], [0, 0, 0.03, 0.03], 3), U, (e - 0.06, 0, z), (0, 1, 0), (0, 0, 1), 0.010, holes=[circle(y, 0.040, 0.014, 6)], tint=DARK)
        # Dark strip in the gap, and the end faces
        for y, s in ((a, -1), (b, 1)):
            p = [V(x, y, zz) for x, zz in gut[3:]] + [V(e, y, z), V(0.6, y, z + 0.016), V(0, y, z + 0.022), V(0, y, 3.3)]
            m.add(p if s < 0 else p[::-1], "rubber")


def slope_grille(m, f, n, y0, y1):
    """Air inlet in the slope: a frame that stands out, with upright bars."""
    t0, t1 = 0.10, 0.93
    P = lambda y, t, h: f(y, t) + n * h
    w, wt, h = 0.045, 0.13, 0.016
    o = [(y0, t0), (y1, t0), (y1, t1), (y0, t1)]
    i = [(y0 + w, t0 + wt), (y1 - w, t0 + wt), (y1 - w, t1 - wt), (y0 + w, t1 - wt)]
    for k in range(4):
        j = (k + 1) % 4
        m.add([P(*o[k], h), P(*o[j], h), P(*i[j], h), P(*i[k], h)], U, tint=GREY)
        m.add([P(*o[k], -0.01), P(*o[j], -0.01), P(*o[j], h), P(*o[k], h)], U, tint=GREY)
        m.add([P(*i[k], h), P(*i[j], h), P(*i[j], -0.02), P(*i[k], -0.02)], U, tint=GREY)
    q = [P(*c, -0.018) for c in i]
    lh = np.linalg.norm(q[3] - q[0])
    k = (i[1][0] - i[0][0]) * 10
    m.add(q, "grille", uv=[(0, 0), (k, 0), (k, lh * 10), (0, lh * 10)])
    for y in (y0 + 0.012, y1 - 0.03):
        a, b = P(y, t0 - 0.02, 0.016), P(y + 0.018, t1 + 0.02, 0.04)
        c = [P(y, t0, h), P(y + 0.018, t0, h), P(y + 0.018, t1, h), P(y, t1, h)]
        d = [q + n * 0.022 for q in c]
        m.add(d, U, tint=GREY)
        for k in range(4):
            j = (k + 1) % 4
            m.add([c[k], c[j], d[j], d[k]], U, tint=GREY)


def top_grille(m, top, c):
    """A cooler that blows upwards: a light frame, dark slats."""
    x0, y0, x1, y1 = c
    o, i = rect(x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01), rect(x0 + 0.035, y0 + 0.035, x1 - 0.035, y1 - 0.035)
    up = lambda h: (lambda x, y: top(x, y) + V(0, 0, h))
    m.surface(up(0.012), o, U, holes=[i], step=(9, 9), tint=(0.5, 0.5, 0.49, 0.3))
    m.rim(up(0.012), o, U, 0.014, tint=(0.5, 0.5, 0.49, 0.3), inward=False)
    m.rim(up(0.012), i, U, 0.05, tint=GREY)
    p = [up(-0.03)(*q) for q in i]
    m.add(p, "grille", uv=[(q[0] * 10, q[1] * 10) for q in i])


def insulator(m, x, y, z0, z1, tint=CERAMIC, r=0.036, sheds=4, n=11, foot=True):
    if foot:
        m.box((x - 0.105, y - 0.05, z0), (x + 0.105, y + 0.05, z0 + 0.016), U, 0.004, tint=GREY)
        for s in (-1, 1):
            bolt(m, (x + s * 0.08, y, z0 + 0.016), (0, 0, 1), 0.013, 0.014)
    h0, h1 = z0 + 0.03, z1 - 0.025
    d = (h1 - h0) / sheds
    prof = [(r * 1.25, z0 + 0.01), (r * 1.25, h0)]
    for k in range(sheds):
        a = h0 + d * k
        w = r * (2.0 if k % 2 == 0 else 1.75)
        prof += [(r, a + d * 0.30), (w, a + d * 0.48), (r, a + d * 0.95)]
    prof += [(r * 1.2, h1 + 0.001), (r * 1.2, z1), (0, z1)]
    m.lathe(prof[:2], U, (x, y, 0), (0, 0, 1), n, tint=GREY)
    m.lathe(prof[1:-3], U, (x, y, 0), (0, 0, 1), n, 20, tint=tint)
    m.lathe(prof[-3:], U, (x, y, 0), (0, 0, 1), n, tint=ALU)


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
        j = (k + 1) % 4
        m.grid(R[:, [k, j]], U, tint=tint)
    m.add(R[0], U, tint=tint)
    m.add(R[-1][::-1], U, tint=tint)


def pantograph(m, height=None):
    """The head is above x = 0, y = 0, the knee towards +y. `height`: of the contact wire, or None if it is lowered."""
    z = TOP + 0.02
    zf = 3.965
    # Insulators and the red base
    for x, y in ((-0.58, 0.07), (0.58, 0.07), (0.0, 0.98)):
        insulator(m, x, y, z - 0.005, zf - 0.03)
    m.box((-0.66, 0.03, zf - 0.03), (0.66, 0.11, zf + 0.03), U, 0.006, tint=RED)
    for x in (-0.30, 0.30):
        m.box((x - 0.025, 0.05, zf - 0.03), (x + 0.025, 1.04, zf + 0.03), U, 0.006, tint=RED)
    m.box((-0.33, 0.99, zf - 0.03), (0.33, 1.05, zf + 0.03), U, 0.006, tint=RED)
    pivot = V(0, 0.42, 4.045)
    m.cyl((-0.33, pivot[1], pivot[2]), (0.33, pivot[1], pivot[2]), 0.04, U, 12, tint=RED, bevel=0.005)
    for x in (-0.30, 0.30):
        m.prism([(0.35, zf), (0.49, zf), (0.455, pivot[2] + 0.04), (0.385, pivot[2] + 0.04)], U, (x - 0.012, 0, 0), (0, 1, 0), (0, 0, 1), 0.024, tint=RED)
    # The arms: where the knee is follows from their lengths
    L1, L2 = 1.60, 2.02
    head = V(0, 0.0, 4.105 if height is None else height - 0.125)
    d = np.linalg.norm(head - pivot)
    a = (L1**2 - L2**2 + d**2) / (2 * d)
    k = math.sqrt(max(L1**2 - a**2, 0))
    e = unit(head - pivot)
    sideways = V(0, -e[2], e[1])
    options = [pivot + e * a + sideways * k * s for s in (-1, 1)]
    knee = max(options, key=lambda q: q[1]) if height is not None else pivot + unit(V(0, 1, 0.022)) * L1
    la, ua = unit(knee - pivot), unit(head - knee)
    m.cyl(pivot, pivot + la * 0.55, 0.05, U, 12, tint=RED)
    m.cyl(pivot + la * 0.55, knee, 0.041, U, 12, tint=RED)
    m.cyl(knee + V(-0.13, 0, 0), knee + V(0.13, 0, 0), 0.032, U, 10, tint=DARK, bevel=0.004)
    # Upper arm: two tubes that come together at the knee and go a little beyond it
    over = knee - ua * 0.13
    for s in (-1, 1):
        A, B = over + V(s * 0.115, 0, 0), head + V(s * 0.44, 0, 0)
        mid = A + (B - A) * 0.55
        m.cyl(A, mid, 0.027, U, 10, tint=ALU)
        m.cyl(mid, B, 0.021, U, 10, tint=ALU)
        m.cyl(over + V(s * 0.10, 0, 0) + ua * 0.35, head + V(-s * 0.40, 0, 0) - ua * 0.25, 0.0035, U, 4, tint=DARK)
    m.cyl(over + V(-0.13, 0, 0), over + V(0.13, 0, 0), 0.027, U, 10, tint=ALU, bevel=0.004)
    m.cyl(head + V(-0.50, 0, 0), head + V(0.50, 0, 0), 0.019, U, 8, tint=DARK)
    # Lever at the knee and the thin rod that makes the arms move together
    down = unit(np.cross(V(1, 0, 0), ua)) if height is not None else V(0, 0.35, -0.94)
    if down[2] > 0:
        down = -down
    tip = over + down * (0.15 if height is None else 0.20)
    for s in (-1, 1):
        m.cyl(over + V(s * 0.09, 0, 0), tip + V(s * 0.03, 0, 0), 0.015, U, 7, tint=DARK)
    m.cyl(tip, V(0, 1.0, zf + 0.045), 0.012, U, 7, tint=ALU)
    # Bellows that lift it, and the damper
    for s in (-1, 1):
        o = V(s * 0.165, 0.60, zf - 0.02)
        m.lathe([(0.07, 0), (0.082, 0.02), (0.07, 0.04), (0.082, 0.06), (0.07, 0.08), (0.05, 0.085), (0, 0.085)], "rubber", o, (0, 0, 1), 12, 60)
        m.box(o + V(-0.045, -0.12, 0.085), o + V(0.045, 0.06, 0.10), U, 0.004, tint=ALU)
    m.cyl((-0.10, 0.66, zf + 0.02), (-0.10, 0.93, zf + 0.02), 0.028, "rubber", 9, bevel=0.004)
    # Head: two carbon strips on their rockers, and the horns between them
    top = head[2] + 0.125
    for x in (-0.50, 0.50):
        m.box((x - 0.016, -0.29, head[2] - 0.01), (x + 0.016, 0.29, head[2] + 0.025), U, 0.004, tint=DARK)
        for y in (-0.27, 0.27):
            m.box((x - 0.022, y - 0.022, head[2] - 0.03), (x + 0.022, y + 0.022, top - 0.05), U, 0.004, tint=DARK)
    xs = [-0.82, -0.79, -0.73, -0.64, -0.54, 0.54, 0.64, 0.73, 0.79, 0.82]
    dz = [0.185, 0.13, 0.065, 0.02, 0.0]
    dz = dz + dz[::-1]
    for y in (-0.27, 0.27):
        bar(m, [(x, y, top - 0.036 - q) for x, q in zip(xs, dz)], 0.055, 0.03, ALU)
        m.box((-0.52, y - 0.018, top - 0.022), (0.52, y + 0.018, top), U, 0.004, tint=CARBON)
    hx = [0.0, 0.62, 0.74, 0.86, 0.94, 0.975]
    hz = [0.045, 0.045, 0.06, 0.115, 0.20, 0.30]
    line = [(-x, 0.0, top - q) for x, q in zip(hx[::-1], hz[::-1])] + [(x, 0.0, top - q) for x, q in zip(hx[1:], hz[1:])]
    m.tube(line, 0.0125, U, 7, tint=DARK)
    # Air hoses that keep the voltage away from the roof
    for s in (-1, 1):
        p = [V(s * 0.40, 0.18, zf), V(s * 0.62, 0.30, zf - 0.01), V(s * 0.74, 0.42, zf - 0.10), V(s * 0.80, 0.55, z + 0.06), V(s * 0.90, 0.72, z + 0.02)]
        c = spline(p)
        m.tube([c(t) for t in np.linspace(0, 1, 11)], 0.010, U, 6, tint=WHITE)
    m.tube(rounded_path([(0.90, 0.72, z + 0.02), (0.98, 0.78, z + 0.05), (0.98, 0.78, z - 0.02)], 0.03), 0.009, U, 6, tint=DARK)


def trumpet(m, x, y, z, s, l, r):
    """A horn that sounds towards s * y."""
    m.lathe([(0.012, 0), (0.014, l * 0.5), (0.022, l * 0.78), (r * 0.62, l * 0.93), (r, l), (r * 0.9, l), (0.018, l * 0.72), (0, l * 0.7)], U, (x, y, z), (0, s, 0), 12, 60, tint=DARK)
    m.cyl((x, y - s * 0.035, z), (x, y + s * 0.02, z), 0.032, U, 10, tint=DARK, bevel=0.005)
    m.box((x - 0.022, y - 0.022, TOP_MID), (x + 0.022, y + 0.022, z - 0.01), U, tint=GREY)


def equipment(m):
    """Bus bars, main switch, surge arresters and horns in the middle."""
    z, zb = TOP_MID + 0.012, 4.085
    out = TOP + 0.012
    # Supports of the bus bar, from the rear to the front
    line = [(0.70, 3.12, out), (0.60, 2.02, out), (0.67, 1.35, z), (0.64, 0.25, z), (0.62, -1.15, z), (-0.05, -1.97, out), (-0.55, -3.12, out)]
    for x, y, b in line:
        insulator(m, x, y, b, zb - 0.045, sheds=4)
        m.box((x - 0.045, y - 0.055, zb - 0.05), (x + 0.045, y + 0.055, zb - 0.035), U, 0.003, tint=ALU)
        m.box((x - 0.012, y - 0.075, zb - 0.035), (x + 0.012, y + 0.075, zb + 0.045), U, 0.003, tint=ALU)
    for (x0, y0, _), (x1, y1, _) in zip(line, line[1:]):
        a, b = V(x0, y0, zb), V(x1, y1, zb)
        across = unit(np.cross(b - a, V(0, 0, 1)))
        bar(m, [a, b], 0.008, 0.05, DARK, across)
    # From the bars to the pantographs
    for (x, y, _), (tx, ty) in ((line[0], (0.30, 3.18)), (line[-1], (-0.30, -3.18))):
        c = spline([V(x, y, zb), V((x + tx) / 2, (y + ty) / 2 + 0.05, zb - 0.08), V(tx, ty, 3.98)])
        bar(m, [c(t) for t in np.linspace(0, 1, 6)], 0.05, 0.008, BLACK)
    # Main switch: two blue insulators with the contacts across
    insulator(m, 0.02, 0.30, z, 4.10, BLUE, 0.05, 5, 12)
    insulator(m, -0.17, 0.74, z, 4.07, CERAMIC, 0.042, 5)
    insulator(m, -0.34, 0.92, z, 4.07, BLUE, 0.045, 5, 12)
    m.box((-0.22, 0.66, 4.07), (-0.12, 0.84, 4.15), U, 0.008, tint=ALU)
    bar(m, [(0.24, 1.02, 4.13), (-0.05, 0.86, 4.14), (-0.36, 0.72, 4.15)], 0.05, 0.035, ALU)
    m.box((0.17, 0.90, 4.02), (0.31, 1.10, 4.14), U, 0.01, tint=(0.16, 0.10, 0.07, 0.4))
    m.cyl((0.24, 1.0, z), (0.24, 1.0, 4.02), 0.035, U, 10, tint=GREY)
    bar(m, [(0.02, 0.30, 4.115), (0.20, 0.18, 4.14), (0.42, 0.22, 4.12), (0.64, 0.25, 4.09)], 0.05, 0.010, ALU)
    m.box((-0.05, 0.22, 4.10), (0.09, 0.38, 4.125), U, 0.004, tint=ALU)
    m.box((-0.45, 0.60, z - 0.01), (0.34, 1.12, z + 0.014), U, 0.004, tint=GREY)
    # Surge arrester on its red foot
    m.lathe([(0.15, 0), (0.15, 0.03), (0.10, 0.06), (0.10, 0.075)], U, (-0.52, 1.20, z), (0, 0, 1), 16, 50, tint=(0.35, 0.03, 0.02))
    insulator(m, -0.52, 1.20, z + 0.06, 4.03, (0.35, 0.10, 0.07), 0.055, 4, 14, foot=False)
    c = spline([V(-0.52, 1.20, 4.035), V(-0.50, 1.05, 4.10), V(-0.36, 0.95, 4.08)])
    bar(m, [c(t) for t in np.linspace(0, 1, 6)], 0.04, 0.008, BLACK)
    # Cable from the transformer
    m.prism([(-0.075, 0), (0.075, 0), (0.05, 0.075), (-0.05, 0.075)], U, (0.42, -0.98, z - 0.005), (1, 0, 0), (0, 0, 1), 0.42, 0.01, tint=ALU)
    c = spline([V(0.42, -1.0, z + 0.035), V(0.42, -0.60, z + 0.045), V(0.36, -0.20, z + 0.07), V(0.20, 0.10, z + 0.20), V(0.06, 0.27, 4.07)])
    m.tube([c(t) for t in np.linspace(0, 1, 13)], 0.021, "rubber", 8)
    m.lathe([(0.02, 0), (0.045, 0.03), (0.02, 0.05), (0.045, 0.08), (0.02, 0.10), (0.045, 0.13), (0.02, 0.15)], U, c(0.76), c(0.86) - c(0.76), 10, 60, tint=DARK)
    # Hatch
    m.box((-0.30, -0.66, z - 0.006), (0.16, 0.08, z + 0.016), U, 0.004, tint=(0.55, 0.54, 0.50))
    # Horns
    for x, y, s, l, r in ((0.98, -0.52, -1, 0.26, 0.065), (0.85, -0.58, -1, 0.32, 0.085), (0.98, -0.02, 1, 0.22, 0.060), (0.85, 0.02, 1, 0.28, 0.080)):
        trumpet(m, x, y, z + 0.115, s, l, r)
    for x in (0.98, 0.85):
        c = spline([V(x, -0.50, z + 0.115), V(x - 0.05, -0.36, z + 0.05), V(x + 0.03, -0.22, z + 0.10), V(x, -0.05, z + 0.115)])
        m.tube([c(t) for t in np.linspace(0, 1, 9)], 0.007, U, 5, tint=WHITE)
    # Antenna and small handles
    dome(m, 0.98, 1.42, z - 0.004)
    for x, y, t in ((-0.72, -1.35, 0.3), (-0.80, -0.70, 0), (-0.82, 0.62, 0), (-0.80, 1.45, 0)):
        c, s = math.cos(t), math.sin(t)
        m.box((x - 0.022, y - 0.085, z - 0.008), (x + 0.022, y + 0.085, z + 0.014), U, 0.005, tint=GREY)


def dome(m, x, y, z):
    prof = [(1.0, 0.0), (0.96, 0.25), (0.75, 0.60), (0.40, 0.90), (0.0, 1.0)]
    P = np.array([[V(x + 0.055 * r * math.cos(a), y + 0.12 * r * math.sin(a), z + 0.075 * h) for r, h in prof] for a in np.arange(14) * 2 * math.pi / 14])
    m.grid(P, U, closed_u=True, tint=DARK)


def cab_top(m):
    """Antennas and covers on the roof of a cab, y < 0."""
    from body import hollow
    for x, y, h in ((-0.62, -6.35, 0.20), (-0.70, -7.62, 0.14)):
        m.box((x - 0.045, y - 0.05, hollow(y) - 0.02), (x + 0.045, y + 0.05, hollow(y) + 0.015), U, tint=DARK)
        m.lathe([(0.018, 0), (0.022, h * 0.85), (0.016, h * 0.97), (0, h)], U, (x, y, hollow(y) + 0.015), (0, 0.12, 1), 9, 60, tint=(0.45, 0.45, 0.43))
    dome(m, 0.62, -7.75, hollow(-7.65))
    m.box((0.57, -6.52, hollow(-6.4) - 0.02), (0.69, -6.36, hollow(-6.4) + 0.012), U, 0.003, tint=(0.45, 0.46, 0.46))
    m.cyl((0.45, -6.12, hollow(-6)), (0.45, -6.12, hollow(-6) + 0.025), 0.09, U, 16, tint=GREY, bevel=0.005)


def build(m):
    """The whole roof between the cabs."""
    part = Mesh()
    shell(part)
    m.extend(part)
    m.extend(part, TURN)
    equipment(m)
    # Feet for a walkway
    for i in range(6):
        for s in (-1, 1):
            y = s * (5.35 - 0.43 * i)
            m.box((s * 1.02, y - 0.05, TOP - 0.004), (s * 1.12, y + 0.05, TOP + 0.022), U, tint=GREY)
    down, up = Mesh(), Mesh()
    pantograph(down)
    pantograph(up, WIRE)
    # The outer ones bend towards the cab, the inner ones towards the middle. One of the rear ones is up.
    m.extend(down, move(0, -5.03) @ TURN)
    m.extend(down, move(0, -4.13))
    m.extend(down, move(0, 5.03))
    m.extend(up, move(0, 4.13) @ TURN)


WIRE = 5.5
