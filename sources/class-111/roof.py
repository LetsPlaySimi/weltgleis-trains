"""The roof: red at the shoulders and above the cabs, three grey lids over the machines with their clamps, the hood of the fans in the middle,
the line of 15 kV and two pantographs SBS 65 with their knees towards the ends.

Places along the vehicle from [2] and [3] in measures.py, everything across from "DB-Baureihe 111 - Elektrik.JPG", "DB-Baureihe 111 -
Stromabnehmer (1).JPG" (an older pantograph on the same insulators) and "Heidelberg - DB Class 111 191.JPG" on Wikimedia Commons. The places
across and the sizes of what stands on the roof are estimates from these photos.
"""
import math
import numpy as np
from body import corner, front_y, side_x
from ends import bolt, grating
from measures import *
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.085, 0.087, 0.090), (0.045, 0.046, 0.047), (0.008, 0.008, 0.008)
LID = (0.300, 0.315, 0.325)  # the light grey of the lids
SOOT, ALU, CARBON = (0.060, 0.058, 0.055), (0.34, 0.34, 0.33, 0.5), (0.06, 0.06, 0.063, 0.2)
GLAZE = (0.085, 0.038, 0.030)
XC, YC = corner(EAVES)
# How far up the roof is, behind its front edge [3]
RISE = [(0, 0), (0.03, 0.22), (0.08, 0.45), (0.15, 0.65), (0.25, 0.81), (0.40, 0.92), (0.65, 0.975), (1.0, 1.0), (2.0, 1.0)]
END = -YC
WIRE = 5.5
PANTOGRAPH = 4.00  # [3] the middle of the head from the middle of the vehicle


def rise(d):
    return float(np.interp(d, *zip(*RISE)))


def section(t):
    """Across the roof, t from -1 to 1: how far out, and how far above the eaves. A round shoulder, then nearly flat."""
    a = abs(t)
    xs, r = 1.485, 0.285
    if a > 0.7:
        phi = math.radians(24 + 62 * (1 - a) / 0.3)
        x, z = xs - r * (math.cos(math.radians(24)) - math.cos(phi)), r * (math.sin(phi) - math.sin(math.radians(24)))
    else:
        x1, z1 = xs - r * (math.cos(math.radians(24)) - math.cos(math.radians(86))), r * (math.sin(math.radians(86)) - math.sin(math.radians(24)))
        x = x1 * a / 0.7
        z = z1 + (ROOF - EAVES - z1) * (1 - (x / x1) ** 2)
    return math.copysign(x / xs, t), z


def point(d, t):
    """The roof, d behind its front edge, t from -1 to 1 across."""
    y = YC + d
    u, h = section(t)
    x = u * side_x(y, EAVES)
    y -= (YC - front_y(u * XC, EAVES)) * (1 - smooth(0, 2.2, d))
    return V(x, y, EAVES + h * rise(d))


_ts = np.linspace(0, 1, 60)
_sections = np.array([section(t) for t in _ts])


def height(x, y):
    u = min(abs(x) / side_x(y, EAVES), 1.0)
    # The middle of the front is further out than its corners.
    bow, d = YC - front_y(u * XC, EAVES), -abs(y) - YC
    for _ in range(12):
        d = -abs(y) - YC + bow * (1 - smooth(0, 2.2, max(d, 0)))
    return EAVES + float(np.interp(u, _sections[:, 0], _sections[:, 1])) * rise(d)


def up(x, y, h=0.0):
    return V(x, y, height(x, y) + h)


# The places of its points: across, and behind its front edge. Front and sides have the same along their upper edges.
ACROSS = [-1, -0.95, -0.90, -0.85, -0.80, -0.75, -0.70, -0.50, -0.25, 0, 0.25, 0.50, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1]
BEHIND = sorted([0, 0.015, 0.03, 0.055, 0.08, 0.115, 0.15, 0.20, 0.25, 0.32, 0.40, 0.52, 0.65, 0.82, 1.5, 2.2, -CAB - YC])


def skin(m):
    half = [[point(d, t) for t in ACROSS] for d in BEHIND]
    # Row by row towards the rear, and the other end the same turned round
    rear = [[V(-p[0], -p[1], p[2]) for p in row[::-1]] for row in half[::-1]]
    P = np.array(half + rear)
    m.grid(P.transpose(1, 0, 2), "paint", isl="roof")


def lid(m, y0, y1, w, h=0.030):
    """A lid that lies on the roof, with a thick edge and the clamps that hold it."""
    xs = [-w, -w + 0.03, -0.5, 0, 0.5, w - 0.03, w]
    hs = [0.0, h, h, h, h, h, 0.0]
    ys = [y0, y0 + 0.03, *np.linspace(y0, y1, 5)[1:-1], y1 - 0.03, y1]
    hy = [0.0] + [1.0] * (len(ys) - 2) + [0.0]
    m.grid([[up(x, y, a * b + 0.002) for y, b in zip(ys, hy)] for x, a in zip(xs, hs)], U, tint=LID)
    n = max(2, round((y1 - y0) / 0.47))
    at = [(s * w, y0 + (y1 - y0) * (i + 0.5) / n, s, 0) for s in (-1, 1) for i in range(n)]
    at += [(x, y, 0, s) for y, s in ((y0, -1), (y1, 1)) for x in (-0.62, 0.0, 0.62)]
    for x, y, a, b in at:
        c = up(x, y)
        # A bulge in the edge and a bolt with a nut beside it
        m.box(c + V(-0.035 - 0.02 * abs(b), -0.055 + 0.02 * abs(b), -0.01), c + V(0.035 + 0.02 * abs(b), 0.055 - 0.02 * abs(b), h + 0.012), U, 0.009, tint=LID)
        o = c + V(a * 0.055, b * 0.055, -0.02)
        m.cyl(o, o + V(0, 0, 0.062), 0.008, U, 6, tint=SOOT)
        m.cyl(o + V(0, 0, 0.030), o + V(0, 0, 0.048), 0.019, U, 6, tint=SOOT)


def manhole(m, x, y, r=0.29):
    """The round lid between the grey ones, with its hinge."""
    c = up(x, y)
    m.lathe([(r, -0.03), (r, 0.022), (r - 0.012, 0.030), (0, 0.034)], "paint", c, (0, 0, 1), 28, 40, isl="roof_bar")
    for k in (-0.10, 0, 0.10):
        m.box(c + V(-0.19, k - 0.005, 0.03), c + V(0.19, k + 0.005, 0.040), "paint", isl="roof_bar")
    m.box(c + V(-0.005, -0.16, 0.03), c + V(0.005, 0.16, 0.040), "paint", isl="roof_bar")
    for k in (-0.09, 0.09):
        m.box(c + V(r - 0.10, k - 0.012, 0.01), c + V(r + 0.08, k + 0.012, 0.052), "paint", isl="roof_bar")
    m.tube([c + V(-r + 0.06, -0.07, 0.03), c + V(-r + 0.06, -0.07, 0.075), c + V(-r + 0.06, 0.07, 0.075), c + V(-r + 0.06, 0.07, 0.03)], 0.009, "paint", 6)


HOOD = (-0.98, 0.30, 1.90, 4.130)  # from x to x, half of its length, upper edge [3]


def hood(m):
    """Over the fans and the resistors of the electric brake: a flat box with slanted sides, slats in its ends and its long edges."""
    x0, x1, l, z1 = HOOD
    z0 = ROOF + 0.02
    low = [V(x0, -l, z0), V(x1, -l, z0), V(x1, l, z0), V(x0, l, z0)]
    a, b = 0.10, 0.28
    top = [V(x0 + a, -l + b, z1), V(x1 - a, -l + b, z1), V(x1 - a, l - b, z1), V(x0 + a, l - b, z1)]
    m.add(top, U, tint=LID)
    for i in range(4):
        j = (i + 1) % 4
        m.add([low[i], low[j], top[j], top[i]], U, tint=LID)
    mid = sum(low + top) / 8

    def slats(p, q, r, s, n):
        """A field of slats on a slanted side: p, q its lower edge, r, s the upper one."""
        o = unit(np.cross(q - p, s - p))
        if o @ ((p + r) / 2 - mid) < 0:
            o = -o
        face = [p + o * 0.003, q + o * 0.003, r + o * 0.003, s + o * 0.003]
        m.add(face if newell(np.array(face)) @ o > 0 else face[::-1], U, tint=BLACK)
        for i in range(n):
            c0, c1 = (i + 0.1) / n, (i + 0.75) / n
            f = [p + (s - p) * c0 + o * 0.030, q + (r - q) * c0 + o * 0.030, q + (r - q) * c1 + o * 0.006, p + (s - p) * c1 + o * 0.006]
            m.add(f if newell(np.array(f)) @ o > 0 else f[::-1], U, tint=(0.16, 0.165, 0.17))

    def part(i, u0, u1, v0, v1, n):
        j = (i + 1) % 4
        at = lambda u, v: (low[i] + (low[j] - low[i]) * u) * (1 - v) + (top[i] + (top[j] - top[i]) * u) * v
        slats(at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1), n)

    for i in (0, 2):
        part(i, 0.14, 0.86, 0.15, 0.90, 7)
    for u0, u1 in ((0.10, 0.30), (0.38, 0.62), (0.70, 0.90)):
        part(1, u0, u1, 0.20, 0.88, 6)
        part(3, u0, u1, 0.20, 0.88, 6)
    # A strip of chequer plate to walk on, and seams
    m.box((x0 + 0.13, -1.45, z1), (x0 + 0.43, 1.45, z1 + 0.012), U, 0.0, tint=(0.34, 0.35, 0.36, 0.4))
    for y in (-0.62, 0.62):
        m.box((x0 + a, y - 0.012, z1), (x1 - a, y + 0.012, z1 + 0.008), U, tint=LID)


def post(m, x, y, z0, z1, sheds=3, r=0.050, wide=0.105, n=14):
    """An insulator as on this class: small sheds below a large one, like a mushroom, and a cap of metal."""
    m.box((x - 0.115, y - 0.055, z0), (x + 0.115, y + 0.055, z0 + 0.030), U, 0.0, tint=SOOT)
    for a in (-0.085, 0.085):
        m.cyl((x + a, y, z0 + 0.03), (x + a, y, z0 + 0.048), 0.014, U, 6, tint=SOOT)
    m.lathe([(0.060, z0 + 0.028), (0.050, z0 + 0.050), (r * 0.9, z0 + 0.055)], U, (x, y, 0), (0, 0, 1), n, 30, tint=SOOT)
    a, b = z0 + 0.055, z1 - 0.055
    d = (b - a) / (sheds + 1.3)
    prof = [(r * 0.9, a)]
    for k in range(sheds):
        w = wide * (0.72 + 0.06 * k)
        prof += [(r * 0.9, a + d * (k + 0.25)), (w, a + d * (k + 0.45)), (w, a + d * (k + 0.58)), (r * 0.95, a + d * (k + 0.95))]
    c = a + d * sheds
    prof += [(wide * 0.95, c + d * 0.25), (wide, c + d * 0.42), (wide * 0.86, c + d * 0.75), (wide * 0.50, c + d * 1.15), (r * 0.9, b)]
    m.lathe(prof, U, (x, y, 0), (0, 0, 1), n, 25, tint=GLAZE)
    m.lathe([(r * 0.92, b - 0.004), (r * 0.92, z1 - 0.006), (r * 0.80, z1), (0, z1)], U, (x, y, 0), (0, 0, 1), n, 30, tint=SOOT)


def bar(m, path, w, h, tint, across=(0, 1, 0)):
    """A flat bar along points; `w` in the direction of `across`."""
    P = np.array(path, float)
    T = np.gradient(P, axis=0)
    ac = V(*across)
    rings = []
    for p, t in zip(P, T):
        u = unit(np.cross(unit(t), ac))
        rings.append([p + ac * w / 2 + u * h / 2, p - ac * w / 2 + u * h / 2, p - ac * w / 2 - u * h / 2, p + ac * w / 2 - u * h / 2])
    R = np.array(rings)
    for k in range(4):
        m.grid(R[:, [k, (k + 1) % 4]], U, tint=tint)
    m.add(R[0], U, tint=tint)
    m.add(R[-1][::-1], U, tint=tint)


def coil(m, a, b, R, r, turns):
    """A spring that lies between two points."""
    a, b = V(*a), V(*b)
    e = unit(b - a)
    s = unit(np.cross(e, V(0, 0, 1)))
    t = np.cross(e, s)
    k = 7
    n = turns * k
    m.tube([a + (b - a) * i / n + (s * math.cos(2 * math.pi * i / k) + t * math.sin(2 * math.pi * i / k)) * R for i in range(n + 1)], r, U, 4, caps=False, tint=SOOT)
    for p, q in ((a, a - e * 0.02), (b, b + e * 0.02)):
        m.cyl(p, q, R * 1.05, U, 12, tint=SOOT)


def pantograph(m, height_=None):
    """SBS 65. The head is above x = 0, y = 0, the knee towards +y. `height_`: of the contact wire, or None if it is lowered."""
    z = ROOF + 0.030
    zf = 4.165  # the frame on its insulators
    for x in (-0.58, 0.58):
        for y in (-0.45, 0.98):
            post(m, x, y, height(x, 4.0) + 0.028, zf - 0.02)
            # From the insulator to the frame
            bar(m, [(x, y, zf - 0.010), (x * 0.90, y + 0.10 * (1 if y < 0 else -1), zf + 0.005), (x * 0.78, y + 0.16 * (1 if y < 0 else -1), zf + 0.005)], 0.05, 0.016, SOOT, (0, 1, 0))
    for s in (-1, 1):
        m.box((s * 0.45 - 0.025, -0.42, zf - 0.030), (s * 0.45 + 0.025, 0.95, zf + 0.040), U, 0.0, tint=SOOT)
    for y in (-0.36, 0.36, 0.88):
        m.box((-0.45, y - 0.025, zf - 0.025), (0.45, y + 0.025, zf + 0.030), U, 0.0, tint=SOOT)
    pivot = V(0, 0.34, zf + 0.085)
    m.cyl((-0.40, pivot[1], pivot[2]), (0.40, pivot[1], pivot[2]), 0.048, U, 14, tint=SOOT, bevel=0.007)
    for x in (-0.36, 0.36):
        m.prism(rounded([(0.20, zf + 0.03), (0.48, zf + 0.03), (0.395, pivot[2] + 0.060), (0.285, pivot[2] + 0.060)], [0, 0, 0.04, 0.04], 3), U, (x - 0.014, 0, 0), (0, 1, 0), (0, 0, 1), 0.028, tint=SOOT)
        bolt(m, (x + math.copysign(0.014, x), pivot[1], pivot[2]), (math.copysign(1, x), 0, 0), 0.020, 0.014)
    # The arms: where the knee is follows from their lengths
    L1, L2 = 1.72, 2.12
    head = V(0, 0.0, zf + 0.120 if height_ is None else height_ - 0.120)
    if height_ is None:
        knee = pivot + unit(V(0, 1, 0.012)) * L1
    else:
        d = np.linalg.norm(head - pivot)
        a = (L1**2 - L2**2 + d**2) / (2 * d)
        k = math.sqrt(max(L1**2 - a**2, 0))
        e = unit(head - pivot)
        sideways = V(0, -e[2], e[1])
        knee = max((pivot + e * a + sideways * k * s for s in (-1, 1)), key=lambda q: q[1])
    la, ua = unit(knee - pivot), unit(head - knee)
    # One strong lower arm
    m.cyl(pivot, pivot + la * 0.35, 0.070, U, 14, tint=SOOT, r2=0.058)
    m.cyl(pivot + la * 0.35, knee, 0.058, U, 14, tint=SOOT, r2=0.046)
    m.cyl(knee + V(-0.17, 0, 0), knee + V(0.17, 0, 0), 0.032, U, 12, tint=SOOT, bevel=0.0)
    # The upper arm: two tubes that go apart towards the head, with a strut between them
    over = knee - ua * 0.04
    for s in (-1, 1):
        A, B = over + V(s * 0.13, 0, 0), head + V(s * 0.42, 0, 0)
        m.cyl(A, B, 0.029, U, 8, tint=SOOT, r2=0.021)
        m.cyl(A + (B - A) * 0.45, over + ua * L2 * 0.93 - V(s * 0.38, 0, 0), 0.0045, U, 4, tint=ALU)
        m.cyl(knee + V(s * 0.155, 0, 0), knee + V(s * 0.195, 0, 0), 0.046, U, 12, tint=SOOT, bevel=0.0)
    m.cyl(over + ua * L2 * 0.45 - V(0.235, 0, 0), over + ua * L2 * 0.45 + V(0.235, 0, 0), 0.012, U, 7, tint=SOOT)
    m.cyl(head + V(-0.48, 0, 0), head + V(0.48, 0, 0), 0.019, U, 8, tint=SOOT)
    # The rod that keeps the head level
    m.cyl(knee + V(0.08, 0, 0.0) - V(0, 0, 0.06), head + V(0.08, 0.04, -0.055), 0.010, U, 6, tint=SOOT)
    # The thin rod beside the lower arm that moves the upper one
    down = unit(np.cross(V(1, 0, 0), ua)) if height_ is not None else V(0, 0.60, -0.80)
    if down[2] > 0:
        down = -down
    tip = over - ua * 0.07 + down * 0.150
    for s in (-1, 1):
        m.cyl(over + V(s * 0.04, 0, 0), tip + V(s * 0.02, 0, 0), 0.018, U, 7, tint=SOOT)
    m.cyl(tip, V(0, 0.86, zf + 0.045), 0.0135, U, 8, tint=SOOT)
    for s in (-1, 1):
        m.cable([knee + V(s * 0.10, -0.10, -0.03), knee + V(s * 0.11, -0.03, -0.13), knee + V(s * 0.10, 0.05, -0.11), knee + V(s * 0.11, 0.07, -0.02)], 0.008, "rubber", 5, 7)
    # Two large springs lift it
    for s in (-1, 1):
        coil(m, (s * 0.27, -0.28, zf + 0.085), (s * 0.27, 0.22, zf + 0.085), 0.050, 0.0115, 11)
        m.cyl((s * 0.27, 0.20, zf + 0.085), (s * 0.27, 0.34, zf + 0.135), 0.014, U, 7, tint=SOOT)
        m.box((s * 0.27 - 0.03, -0.34, zf + 0.02), (s * 0.27 + 0.03, -0.29, zf + 0.13), U, 0.0, tint=SOOT)
    # The cylinder that lowers it, behind an insulator, at its end towards the middle of the vehicle
    zc = z + 0.115
    m.box((-0.12, -1.32, z - 0.01), (0.12, -0.72, z + 0.018), U, 0.0, tint=SOOT)
    for y in (-1.24, -0.82):
        m.box((-0.07, y - 0.02, z + 0.01), (0.07, y + 0.02, zc), U, 0.0, tint=SOOT)
    m.cyl((0, -1.34, zc), (0, -0.96, zc), 0.080, U, 18, tint=(0.11, 0.113, 0.115), bevel=0.010)
    m.lathe([(0.035, 0)] + [(0.052 if i % 2 else 0.036, 0.016 * i + 0.01) for i in range(7)], "rubber", (0, -0.96, zc), (0, 1, 0), 12, 60)
    m.cyl((0, -0.86, zc), (0, -0.62, zc + 0.03), 0.014, U, 7, tint=ALU)
    m.lathe([(0.030, 0)] + [(0.052 if i % 2 else 0.027, 0.028 * i + 0.014) for i in range(8)] + [(0.030, 0.23)], U, (0, -0.64, zc + 0.03), (0, 1, 0.20), 12, 30, tint=GLAZE)
    m.cyl((0, -0.42, zc + 0.075), (0, 0.30, zf + 0.045), 0.013, U, 7, tint=ALU)
    # Head: two strips that bend down at their ends
    top = head[2] + 0.120
    for x in (-0.44, 0.44):
        m.box((x - 0.014, -0.25, head[2] - 0.012), (x + 0.014, 0.25, head[2] + 0.018), U, 0.0, tint=SOOT)
        for y in (-0.25, 0.25):
            m.box((x - 0.026, y - 0.018, head[2] - 0.030), (x + 0.026, y + 0.018, top - 0.045), U, 0.005, tint=SOOT)
            m.cyl((x - math.copysign(0.05, x), y * 0.75, head[2] + 0.035), (x - math.copysign(0.26, x), y * 0.75, head[2] + 0.035), 0.013, U, 7, tint=SOOT)
    for y in (-0.25, 0.25):
        m.box((-0.56, y - 0.019, top - 0.022), (0.56, y + 0.019, top), U, 0.0, tint=CARBON)
        m.box((-0.56, y - 0.017, top - 0.046), (0.56, y + 0.017, top - 0.022), U, 0.0, tint=ALU)
        for s in (-1, 1):
            # The horns
            m.tube([(s * x, y, top - q) for x, q in ((0.55, 0.030), (0.66, 0.034), (0.76, 0.055), (0.85, 0.105), (0.92, 0.180), (0.965, 0.270), (0.975, 0.330))], 0.0135, U, 7, tint=SOOT)


def rope(m, a, b, sag=0.05, r=0.012):
    a, b = V(*a), V(*b)
    c = spline([a, a * 0.72 + b * 0.28 - V(0, 0, sag), a * 0.35 + b * 0.65 - V(0, 0, sag * 0.6), b])
    m.tube([c(t) for t in np.linspace(0, 1, 9)], r, U, 6, tint=SOOT)


def line(m):
    """The line between the pantographs, the main switch and the way down to the transformer. A plausible order after the photo of it."""
    zb = 4.325
    lid_ = lambda x: height(x, 0) + 0.030
    w = 0.72
    # At both ends beside the hood, and on it
    for s in (-1, 1):
        post(m, 0.10, s * 2.02, lid_(0.1), zb - 0.05)
        post(m, -0.30, s * 1.30, HOOD[3], zb + 0.02, 2)
        m.cyl((0.10, s * 2.14, zb - 0.02), (0.10, s * 1.80, zb - 0.02), 0.016, U, 8, tint=ALU)
        # To the pantograph: a rope between the lids, so that they can be taken off
        rope(m, (0.10, s * 2.14, zb - 0.02), (0.42, s * (PANTOGRAPH - 1.0), 4.20), 0.04)
        m.cyl((0.42, s * (PANTOGRAPH - 1.02), 4.20), (0.45, s * (PANTOGRAPH - 0.40), 4.17), 0.014, U, 7, tint=ALU)
        c = [(0.10, s * 1.80, zb - 0.02), (0.05, s * 1.74, zb + 0.0), (-0.22, s * 1.42, zb + 0.045), (-0.30, s * 1.30, zb + 0.045), (-0.30, s * 1.15, zb + 0.045)]
        m.tube(c, 0.014, U, 7, tint=ALU)
    m.cyl((-0.30, -1.20, zb + 0.045), (-0.30, 1.20, zb + 0.045), 0.016, U, 8, tint=ALU)
    post(m, -0.30, 0.15, HOOD[3], zb + 0.02, 2)
    # The main switch on its plate: two long insulators that lie beside each other on a third one
    z = lid_(w)
    m.box((w - 0.24, -1.55, z - 0.02), (w + 0.22, 0.05, z + 0.020), U, 0.010, tint=GREY)
    for y in (-1.45, -0.05):
        for x in (w - 0.20, w + 0.18):
            bolt(m, (x, y, z + 0.02), (0, 0, 1), 0.018, 0.016)
    m.lathe([(0.17, 0), (0.165, 0.03), (0.12, 0.075), (0, 0.095)], U, (w, -1.32, z + 0.02), (0, 0, 1), 20, 50, tint=(0.14, 0.145, 0.15))
    post(m, w, -0.95, z + 0.01, z + 0.33, 4, 0.055, 0.100)
    zs = z + 0.40
    for x in (-0.085, 0.085):
        sheds = [(0.040, 0)] + [(0.082 if i % 2 else 0.046, 0.030 * i + 0.02) for i in range(1, 11)] + [(0.045, 0.36)]
        m.lathe(sheds, U, (w + x, -1.42, zs), (0, 1, 0), 14, 30, tint=GLAZE)
        m.cyl((w + x, -1.06, zs), (w + x, -0.84, zs), 0.050, U, 14, tint=GLAZE)
    m.cyl((w - 0.085, -1.62, zs), (w - 0.085, -1.44, zs), 0.080, U, 16, tint=(0.14, 0.145, 0.15), bevel=0.010)
    m.box((w - 0.19, -1.46, zs - 0.09), (w + 0.17, -1.42, zs + 0.10), U, 0.0, tint=(0.14, 0.145, 0.15))
    m.box((w - 0.16, -0.86, zs - 0.08), (w + 0.16, -0.80, zs + 0.08), U, 0.0, tint=(0.14, 0.145, 0.15))
    # The arm of the separator
    post(m, w, -0.28, z + 0.01, z + 0.36, 4, 0.050, 0.095)
    m.cyl((w, -0.28, z + 0.37), (w - 0.02, -0.74, z + 0.42), 0.013, U, 8, tint=ALU)
    rope(m, (-0.30, -0.45, zb + 0.045), (w - 0.10, -1.10, zs + 0.06), 0.06)
    # On to the way down, with the measuring transformer behind it
    post(m, w, 0.55, z, zb - 0.10)
    m.cyl((w, -0.20, zb - 0.08), (w, 1.30, zb - 0.08), 0.015, U, 8, tint=ALU)
    rope(m, (w, -0.28, z + 0.37), (w, -0.18, zb - 0.08), 0.02)
    m.lathe([(0.155, 0), (0.155, 0.020), (0.085, 0.030)], U, (w, 1.42, z), (0, 0, 1), 20, 30, tint=GREY)
    m.lathe([(0.075, 0.03)] + [(0.105 if i % 2 else 0.080, 0.035 * i + 0.03) for i in range(1, 10)] + [(0.060, 0.38), (0.055, 0.41), (0, 0.415)], U, (w, 1.42, z), (0, 0, 1), 16, 30, tint=GLAZE)
    rope(m, (w, 1.28, zb - 0.08), (w, 1.42, z + 0.41), 0.02)


def details(m):
    lid(m, -2.16, 2.16, 1.06)
    for s in (-1, 1):
        lid(m, min(s * 2.72, s * 5.15), max(s * 2.72, s * 5.15), 1.06)
        manhole(m, s * 0.62, s * 2.44, 0.235)
        # The horn above the cab, one at each end [3]
        y = s * 7.00
        c = up(0.15 * s, y)
        m.box(c + V(-0.018, -0.03, -0.01), c + V(0.018, 0.03, 0.10), U, 0.0, tint=(0.14, 0.02, 0.018))
        m.lathe([(0.018, 0), (0.020, 0.10), (0.030, 0.17), (0.050, 0.215), (0.072, 0.240), (0.066, 0.241), (0.024, 0.165), (0, 0.160)], U, c + V(0, -s * 0.06 * 0, 0.125), (0, s, 0), 18, 60, tint=(0.20, 0.022, 0.018))
        m.lathe([(0.0, -0.085), (0.050, -0.080), (0.058, -0.060), (0.058, -0.030), (0.030, -0.010), (0.018, 0.0)], U, c + V(0, 0, 0.125), (0, s, 0), 18, 30, tint=(0.16, 0.020, 0.018))
        # The aerial of the train radio
        c = up(0.0, s * 6.10)
        m.lathe([(0.075, -0.02), (0.075, 0.012), (0.045, 0.020), (0.026, 0.030), (0.018, 0.16), (0.010, 0.175), (0, 0.18)], U, c, (0, 0, 1), 14, 40, tint=(0.30, 0.30, 0.29))
        # Eyes to lift the lids
        for y0 in (2.90, 4.95):
            for x in (-0.86, 0.86):
                c = up(x, s * y0, 0.03)
                m.tube([c + V(0, -0.03, -0.01), c + V(0, -0.03, 0.03), c + V(0, 0, 0.045), c + V(0, 0.03, 0.03), c + V(0, 0.03, -0.01)], 0.008, U, 6, tint=SOOT)


def build(m):
    skin(m)
    details(m)
    hood(m)
    line(m)
    down, raised = Mesh(), Mesh()
    pantograph(down)
    pantograph(raised, WIRE)
    # The knees point to the ends of the vehicle. The rear one is up.
    m.extend(down, move(0, -PANTOGRAPH) @ TURN)
    m.extend(raised, move(0, PANTOGRAPH))
