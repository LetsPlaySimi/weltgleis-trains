"""What is seen through the windows: both decks, the rooms above the bogies, stairs, seats, rails and lamps. Heights from [2], the rest are
estimates after photos. It is one mesh with few triangles, because there may be ten coaches in a train.

Seats: two and two, most of them in rows, after photos of coaches of this type; how they are spread over the coach is an estimate.
Lamps: a bright band above the windows of both decks.
"""
import math
import numpy as np
from measures import *
from shapes import *
from shell import DEEP, HIGH_DOOR, JOIN, RUBBER, leaves, offset, s_of, wall, window

AISLE = 0.27  # half of it
INNER = SIDE - DEEP
LANDING = 8.95  # above here the ceiling begins to rise to the upper deck


def flat(m, pts, mat, n):
    """A flat piece that faces n."""
    p = np.array(pts, float)
    m.add(p if newell(p) @ V(*n) > 0 else p[::-1], mat)


def plate(m, a, b, mat, up=1):
    """Level, from corner a to corner b (x, y) at a height."""
    (x0, y0), (x1, y1), z = a, b[:2], b[2]
    flat(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, up))


def lining(m, what, front):
    """x > 0: the inside of the wall with the edges of the windows."""
    f = offset(wall, -DEEP)
    kind = what["door"]
    a, b, z0, z1 = kind[0]
    z0 = max(z0 + 0.02, FLOOR_MIDDLE - 0.03) if kind is HIGH_DOOR else z0 + 0.02
    doors = [rect(sorted((s * a, s * b))[0], z0, sorted((s * a, s * b))[1], z1 - 0.02) for s in (-1, 1)]
    end = END - 0.10
    line = [(front, FLOOR_MIDDLE - 0.05), (-TUB, FLOOR_MIDDLE - 0.05), (-TUB, 0.56), (TUB, 0.56), (TUB, FLOOR_MIDDLE - 0.05), (end, FLOOR_MIDDLE - 0.05), (end, JOIN), (front, JOIN)]
    low = [inset(window(*w[:4]), RUBBER) for w in what["windows"] if w[2] != UPPER[0]]
    m.surface(f, line, "lining", holes=low + doors, step=(9, 9), flip=True)
    up = [inset(window(*w[:4]), RUBBER) for w in what["windows"] if w[2] == UPPER[0]]
    m.surface(f, rect(-LANDING, JOIN, LANDING, s_of(4.36)), "lining", holes=up, step=(9, 0.22), flip=True)
    for s in (-1, 1):
        a, b = sorted((s * LANDING, s * end if s > 0 else front))
        m.surface(f, rect(a, JOIN, b, s_of(CEILING_MIDDLE)), "lining", step=(9, 0.2), flip=True)
        # The door seen from inside, between its windows
        y0, y1 = sorted((s * kind[0][0], s * kind[0][1]))
        glass = [rounded(rect(g[0], g[2], g[1], g[3]), 0.15, 2) for _, g in leaves(kind, s)]
        m.surface(offset(wall, -DEEP + 0.008), rect(y0, kind[0][2], y1, z1), "hood", holes=[inset(g, 0.02) for g in glass], step=(9, 9), flip=True)


def decks(m, front):
    """Floors, ceilings and the ends of the rooms."""
    top = offset(wall, -DEEP)(0, s_of(4.36))
    w = INNER
    # Lower deck
    plate(m, (-w, -TUB), (w, TUB, FLOOR_LOW), "floor")
    plate(m, (-w, -6.0), (w, 6.0, CEILING_LOW), "lining", -1)
    # Upper deck: over the stairs its floor is missing on one side
    plate(m, (-w, -6.45), (w, 6.45, FLOOR_UP), "floor")
    x, z = top[0], top[2]
    for s in (-1, 1):
        flat(m, [(s * x, -DECK - 0.1, z), (s * x, DECK + 0.1, z), (s * 0.50, DECK + 0.1, CEILING_UP), (s * 0.50, -DECK - 0.1, CEILING_UP)], "lining", (0, 0, -1))
    plate(m, (-0.50, -DECK - 0.1), (0.50, DECK + 0.1, CEILING_UP), "lining", -1)
    for s in (-1, 1):
        u, v = ((s * (x + (0.50 - x) * t), z + (CEILING_UP - z) * t - 0.008) for t in (0.06, 0.30))
        flat(m, [(u[0], -DECK, u[1]), (u[0], DECK, u[1]), (v[0], DECK, v[1]), (v[0], -DECK, v[1])], "lamp", (0, 0, -1))
        a, b = sorted((s * 1.10, s * 1.24))
        plate(m, (a, -5.9), (b, 5.9, CEILING_LOW - 0.006), "lamp", -1)
        end = s * (END - 0.36) if s > 0 else (front if front > -END + 0.5 else -(END - 0.36))
        a, b = sorted((s * 8.62, end))
        plate(m, (-w, a), (w, b, FLOOR_MIDDLE), "floor")
        a, b = sorted((s * 8.95, end))
        plate(m, (-1.31, a), (1.31, b, CEILING_MIDDLE), "lining", -1)
        for lx in (-0.42, 0.42):
            plate(m, (lx - 0.05, a), (lx + 0.05, b, CEILING_MIDDLE - 0.006), "lamp", -1)
        # The ceiling above the stairs goes up to the upper deck
        f = offset(wall, -DEEP - 0.004)
        way = [(LANDING - (LANDING - DECK - 0.05) * t, CEILING_MIDDLE + (4.36 - CEILING_MIDDLE) * t) for t in np.linspace(0, 1, 5)]
        for (y0, z0), (y1, z1) in zip(way, way[1:]):
            x0, x1 = f(0, s_of(z0))[0], f(0, s_of(z1))[0]
            flat(m, [(-x0, s * y0, z0), (x0, s * y0, z0), (x1, s * y1, z1), (-x1, s * y1, z1)], "lining", (0, -s * 0.6, -1))
        # End wall with its opening
        for u, v in ((-1.31, -0.45), (0.45, 1.31)):
            flat(m, [(u, end, FLOOR_MIDDLE), (v, end, FLOOR_MIDDLE), (v, end, CEILING_MIDDLE), (u, end, CEILING_MIDDLE)], "lining", (0, -s, 0))
        flat(m, [(-0.45, end, 3.27), (0.45, end, 3.27), (0.45, end, CEILING_MIDDLE), (-0.45, end, CEILING_MIDDLE)], "lining", (0, -s, 0))
        stairs(m, s)


def stairs(m, s):
    """Between the room above the bogie and both decks: up at x > 0, down at x < 0 (turned round at the other end)."""
    k = -s
    top = 6.45
    n = 6
    for i in range(n):
        z0, z1 = FLOOR_MIDDLE + (FLOOR_UP - FLOOR_MIDDLE) * i / n, FLOOR_MIDDLE + (FLOOR_UP - FLOOR_MIDDLE) * (i + 1) / n
        y0, y1 = 8.62 - (8.62 - top) * i / n, 8.62 - (8.62 - top) * (i + 1) / n
        x0, x1 = sorted((k * 0.03, k * INNER))
        flat(m, [(x0, s * y0, z0), (x1, s * y0, z0), (x1, s * y0, z1), (x0, s * y0, z1)], "feet", (0, s, 0))
        flat(m, [(x0, s * y0, z1), (x1, s * y0, z1), (x1, s * y1, z1), (x0, s * y1, z1)], "floor", (0, 0, 1))
    n = 4
    for i in range(n):
        z0, z1 = FLOOR_MIDDLE - (FLOOR_MIDDLE - FLOOR_LOW) * i / n, FLOOR_MIDDLE - (FLOOR_MIDDLE - FLOOR_LOW) * (i + 1) / n
        y0, y1 = 8.62 - 0.27 * i, 8.62 - 0.27 * (i + 1)
        x0, x1 = sorted((-k * 0.03, -k * INNER))
        flat(m, [(x0, s * y0, z0), (x1, s * y0, z0), (x1, s * y0, z1), (x0, s * y0, z1)], "feet", (0, -s, 0))
        flat(m, [(x0, s * y0, z1), (x1, s * y0, z1), (x1, s * y1, z1), (x0, s * y1, z1)], "floor", (0, 0, 1))
    # The wall between them, seen from both sides, and below the stairs
    line = [(s * 8.62, FLOOR_MIDDLE), (s * 7.6, FLOOR_LOW), (s * top, FLOOR_LOW), (s * top, FLOOR_UP + 0.95), (s * 7.4, 3.0), (s * 8.62, FLOOR_MIDDLE + 0.95)]
    m.prism(line, "lining", (-0.02, 0, 0), (0, 1, 0), (0, 0, 1), 0.04)
    # The edge of the upper deck above the way down
    x0, x1 = sorted((-k * 0.03, -k * INNER))
    flat(m, [(x0, s * 6.45, CEILING_LOW), (x1, s * 6.45, CEILING_LOW), (x1, s * 6.45, FLOOR_UP + 0.9), (x0, s * 6.45, FLOOR_UP + 0.9)], "lining", (0, s, 0))
    plate(m, (-INNER, min(s * 6.0, s * 6.45)), (INNER, max(s * 6.0, s * 6.45), CEILING_LOW), "lining", -1)
    # Rails to hold on to
    for x in (-0.62, 0.62):
        m.cyl((x, s * 6.05, FLOOR_LOW), (x, s * 6.05, CEILING_LOW), 0.017, "rail", 6, caps=False)
        m.cyl((x * 1.6, s * 7.42, FLOOR_LOW), (x * 1.6, s * 7.42, 2.4), 0.017, "rail", 6, caps=False)
    m.tube([(k * 0.10, s * 8.55, FLOOR_MIDDLE + 0.95), (k * 0.10, s * 6.5, FLOOR_UP + 0.95)], 0.018, "rail", 6, caps=False)
    m.tube([(-k * 0.10, s * 8.55, FLOOR_MIDDLE + 0.9), (-k * 0.10, s * 7.5, FLOOR_LOW + 0.95)], 0.018, "rail", 6, caps=False)


# ---- Seats

LEAN = (0, -0.20, 1)  # the backs


def _outline(low, high, z0, z1, r):
    return rounded([(-low / 2, z0), (low / 2, z0), (high / 2, z1), (-high / 2, z1)], [0.02, 0.02, r, r], 2)


CUSHION, HEAD, SHELL = _outline(0.415, 0.415, 0.42, 0.99, 0.02), _outline(0.43, 0.36, 0.97, 1.23, 0.09), _outline(0.455, 0.44, 0.34, 1.02, 0.03)


def pair(m, x, y, z, d, wide=0.465, n=2, cloth="cloth"):
    """n seats beside each other whose backs are at y and that face d (1: towards +y). x is that of the wall side, its sign the side.
    Cushions of cloth, a head rest of leather, a shell of plastic behind them."""
    s = math.copysign(1, x)
    up = (0, LEAN[1] * d, 1)
    for i in range(n):
        c = s * (abs(x) - 0.01 - wide / 2 - i * (wide + 0.012))
        # The plane of the back runs through y at the height of the cushion.
        def part(line, mat, ahead, depth):
            line = [(d * a, b - 0.42) for a, b in line]
            m.prism(line, mat, (c, y + d * ahead, z + 0.42), (d, 0, 0), up, depth, back=mat == "seat", smooth=50)
        part(SHELL, "seat", 0.005, 0.030)
        part(CUSHION, cloth, 0.075, 0.070)
        part(HEAD, cloth, 0.082, 0.105)
        # The cover of the head rest
        q = [V(c + a, y + d * (0.0855 + LEAN[1] * (b - 0.42)), z + b) for a, b in ((-0.115, 1.02), (0.115, 1.02), (0.105, 1.21), (-0.105, 1.21))]
        flat(m, q, "cover", (0, d, 0.2))
        line = [(0.505, 0.375), (0.500, 0.440), (0.470, 0.455), (0.060, 0.430), (0.060, 0.350)]
        m.prism([(d * a, b) for a, b in line], cloth, (c - 0.215 * wide / 0.465, y, z), (0, 1, 0), (0, 0, 1), 0.43 * wide / 0.465, smooth=60)
        u, v = sorted((y + d * 0.0, y + d * 0.48))
        m.box((c - 0.225, u, z + 0.325), (c + 0.225, v, z + 0.352), "seat", skip="+z")
    # Arm of wood at the aisle, and the leg
    b = abs(x) - 0.01 - n * (wide + 0.012)
    x0, x1 = sorted((s * (b + 0.015), s * (b - 0.035)))
    u, v = sorted((y + d * 0.06, y + d * 0.38))
    m.box((x0, u, z + 0.620), (x1, v, z + 0.650), "seat")
    m.box((x0 + 0.012, u, z + 0.590), (x1 - 0.012, v, z + 0.620), "seat", skip="+z")
    c = s * (abs(x) - 0.01 - n * wide / 2)
    u, v = sorted((y + d * 0.12, y + d * 0.32))
    m.box((c - 0.04, u, z), (c + 0.04, v, z + 0.325), "seat", skip="-z+z")


def clean(p):
    return [q for i, q in enumerate(p) if math.dist(q, p[i - 1]) > 1e-5]


def bays(m, x, z, y0, n, table=True, pitch=1.76):
    """n groups of four from y0 on, on the side of x."""
    s = math.copysign(1, x)
    for i in range(n):
        a = y0 + pitch * i
        pair(m, x, a + 0.13, z, 1)
        pair(m, x, a + pitch - 0.13, z, -1)
        if table:
            c = a + pitch / 2
            x0, x1 = sorted((s * abs(x), s * (abs(x) - 0.30)))
            m.box((x0, c - 0.20, z + 0.69), (x1, c + 0.20, z + 0.715), "wood")


def rows(m, x, z, middle, count, pitch=0.85, **seats):
    """`count` rows on each side of a place in the coach, all of them facing it, on the side of x. The two in the middle share a table."""
    s = math.copysign(1, x)
    for i in range(count):
        for d in (-1, 1):
            pair(m, x, middle - d * (0.90 + pitch * i), z, d, **seats)
    x0, x1 = sorted((s * abs(x), s * (abs(x) - 0.30)))
    m.box((x0, middle - 0.22, z + 0.69), (x1, middle + 0.22, z + 0.715), "wood")


def folding(m, x, z, y0, n):
    """Folding seats along the wall, where bicycles and prams stand."""
    s = math.copysign(1, x)
    for i in range(n):
        y = y0 + i * 0.52
        x0, x1 = sorted((s * abs(x), s * (abs(x) - 0.09)))
        m.box((x0, y, z + 0.42), (x1, y + 0.46, z + 0.86), "cloth", 0.02)


def cupboard(m, x0, x1, y0, y1, z0, z1, mat="wood"):
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x0, y1), (x1, y1), (0, 1, 0)), ((x0, y0), (x0, y1), (-1, 0, 0)), ((x1, y0), (x1, y1), (1, 0, 0))):
        flat(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], mat, n)


def partition(m):
    """The wall of the driver's cab, seen from the entrance, with its door."""
    y = BACK + 0.045
    w = INNER - 0.002
    flat(m, [(-w, y, FLOOR_MIDDLE), (w, y, FLOOR_MIDDLE), (w, y, CEILING_MIDDLE), (-w, y, CEILING_MIDDLE)], "lining", (0, 1, 0))
    for x0, x1, z0, z1 in ((-0.02, 0.70, FLOOR_MIDDLE + 0.03, 3.21),):
        flat(m, [(x0, y + 0.004, z0), (x1, y + 0.004, z0), (x1, y + 0.004, z1), (x0, y + 0.004, z1)], "seat", (0, 1, 0))
    for x0, x1, z0, z1 in ((0.07, 0.61, 2.30, 3.11), (-0.48, -0.16, 2.30, 3.20)):
        flat(m, [(x0, y + 0.008, z0), (x1, y + 0.008, z0), (x1, y + 0.008, z1), (x0, y + 0.008, z1)], "leather", (0, 1, 0))


def build(m, sides, vehicle, front):
    """`vehicle`: first, second or trailer."""
    left, right = Mesh(), Mesh()
    lining(left, sides["left"], front)
    lining(right, sides["right"], front)
    m.extend(left)
    m.extend(right, MIRROR_X)
    decks(m, front)
    # Upper deck: at its height the wall already leans, so the seats stand further in.
    # Where the stairs come up there are none at the ends.
    x = INNER - 0.06
    if vehicle == "first":
        two, one = dict(wide=0.50, cloth="leather", pitch=0.98), dict(wide=0.52, n=1, cloth="leather", pitch=0.98)
        rows(m, -x, FLOOR_UP, 0, 6, **two)
        rows(m, x, FLOOR_UP, 0, 5, **one)
        rows(m, -INNER, FLOOR_LOW, 0, 6, **two)
        rows(m, INNER, FLOOR_LOW, 0, 6, **one)
    else:
        rows(m, -x, FLOOR_UP, 0, 7)
        rows(m, x, FLOOR_UP, 0, 6)
    if vehicle == "second":
        for x in (-INNER, INNER):
            rows(m, x, FLOOR_LOW, 0, 7)
    if vehicle == "trailer":
        # On the left the bicycles, the toilet for wheelchairs without a window, and a few seats
        rows(m, -INNER, FLOOR_LOW, 1.82, 4)
        folding(m, -INNER, FLOOR_LOW, -5.3, 6)
        folding(m, INNER, FLOOR_LOW, -5.3, 6)
        rows(m, INNER, FLOOR_LOW, 3.55, 2)
        cupboard(m, -0.15, INNER - 0.002, -1.75, 1.20, FLOOR_LOW, CEILING_LOW)
        for x in (-INNER, INNER):
            pair(m, x, -9.95, FLOOR_MIDDLE, 1)
            bays(m, x, FLOOR_MIDDLE, 9.10, 1)
        cupboard(m, 0.62, INNER - 0.002, 11.10, 12.80, FLOOR_MIDDLE, CEILING_MIDDLE)
        partition(m)
    else:
        # Behind the entrances: the cupboards and a toilet at one end, a toilet and a place for luggage at the other. [3] wood, rails
        for s in (-1, 1):
            for x in (-1, 1):
                if (s, x) == (1, 1):
                    a, b = 11.12, 12.84
                else:
                    a, b = 11.14, 11.24  # only the wall towards the entrance, because the windows show the room behind
                u, v = sorted((s * a, s * b))
                p, q = sorted((x * 0.45, x * (INNER - 0.002)))
                cupboard(m, p, q, u, v, FLOOR_MIDDLE, CEILING_MIDDLE)
            for x in (-0.92, 0.92):
                m.tube([(x, s * 10.0, FLOOR_MIDDLE), (x, s * 10.0, FLOOR_MIDDLE + 0.85), (x * 1.18, s * 10.0, FLOOR_MIDDLE + 0.80), (x * 1.24, s * 10.0, FLOOR_MIDDLE)], 0.019, "rail", 6, caps=False)
