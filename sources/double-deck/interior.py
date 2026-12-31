"""What is seen through the windows: both decks, the rooms above the bogies, stairs, seats, rails and lamps. Heights from [2], the rest are
estimates after photos. It is one mesh with few triangles, because there may be ten coaches in a train.

Seats: two and two, most of them facing each other, two rows for 1.76 m.
"""
import math
import numpy as np
from measures import *
from shapes import *
from shell import DEEP, JOIN, RUBBER, offset, s_of, wall, window

BACK = 0.25  # how much a seat back leans, as a slope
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
    doors = [rect(*(sorted((s * DOOR[0], s * DOOR[1]))[0], DOOR_Z[0] + 0.02, sorted((s * DOOR[0], s * DOOR[1]))[1], DOOR_Z[1] - 0.02)) for s in (-1, 1)]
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
        y0, y1 = sorted((s * DOOR[0], s * DOOR[1]))
        glass = [rounded(rect(*(sorted((s * g[0], s * g[1]))[0], DOOR_WINDOW_Z[0], sorted((s * g[0], s * g[1]))[1], DOOR_WINDOW_Z[1])), 0.15, 2) for g in DOOR_WINDOWS]
        m.surface(offset(wall, -DEEP + 0.008), rect(y0, DOOR_Z[0], y1, DOOR_Z[1]), "hood", holes=[inset(g, 0.02) for g in glass], step=(9, 9), flip=True)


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
        for lx in (-0.42, 0.42):
            plate(m, (lx - 0.05, -DECK), (lx + 0.05, DECK, CEILING_UP - 0.006), "lamp", -1)
            plate(m, (lx - 0.05, -5.9), (lx + 0.05, 5.9, CEILING_LOW - 0.006), "lamp", -1)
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

# y away from the back, z from the floor
_seat = rounded([(0.46, 0.33), (0.50, 0.44), (0.12, 0.415), (0.075, 0.55), (-0.055, 1.02), (-0.075, 1.16), (-0.125, 1.16), (-0.120, 1.00), (0.0, 0.44), (0.02, 0.33)], [0.03, 0.05, 0.07, 0, 0.05, 0.025, 0.02, 0, 0, 0], 2)


def pair(m, x, y, z, d, wide=0.465, n=2):
    """n seats beside each other whose backs are at y and that face d (1: towards +y). x is that of the wall side, its sign the side."""
    s = math.copysign(1, x)
    for i in range(n):
        a = abs(x) - 0.01 - i * (wide + 0.012)
        x0, x1 = sorted((s * a, s * (a - wide)))
        line = [(p[0] * d, p[1]) for p in _seat]
        m.prism(clean(line), "cloth", (x0, y, z), (0, 1, 0), (0, 0, 1), x1 - x0, smooth=50)
        # The back of the seat is a shell of plastic.
        q = [(x0 + 0.015, y - d * 0.012, z + 0.36), (x1 - 0.015, y - d * 0.012, z + 0.36), (x1 - 0.015, y - d * 0.140, z + 1.10), (x0 + 0.015, y - d * 0.140, z + 1.10)]
        flat(m, q, "hood", (0, -d, 0))
    b = abs(x) - 0.01 - n * (wide + 0.012)
    # Arm at the aisle and the leg
    x0, x1 = sorted((s * b, s * (b - 0.035)))
    m.box((x0, *sorted((y + d * 0.02, y + d * 0.34))[:1], z + 0.60), (x1, sorted((y + d * 0.02, y + d * 0.34))[1], z + 0.635), "hood")
    x0, x1 = sorted((s * (abs(x) - 0.25 * n / 2), s * (abs(x) - 0.35 * n)))
    m.box((x0, *sorted((y + d * 0.10, y + d * 0.32))[:1], z), (x1, sorted((y + d * 0.10, y + d * 0.32))[1], z + 0.34), "feet", skip="-z+z")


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
            m.box((x0, c - 0.20, z + 0.69), (x1, c + 0.20, z + 0.715), "hood")


def folding(m, x, z, y0, n):
    """Folding seats along the wall, where bicycles and prams stand."""
    s = math.copysign(1, x)
    for i in range(n):
        y = y0 + i * 0.52
        x0, x1 = sorted((s * abs(x), s * (abs(x) - 0.09)))
        m.box((x0, y, z + 0.42), (x1, y + 0.46, z + 0.86), "cloth", 0.02)


def cupboard(m, x0, x1, y0, y1, z0, z1):
    for a, b, n in (((x0, y0), (x1, y0), (0, -1, 0)), ((x0, y1), (x1, y1), (0, 1, 0)), ((x0, y0), (x0, y1), (-1, 0, 0)), ((x1, y0), (x1, y1), (1, 0, 0))):
        flat(m, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "lining", n)


def build(m, sides, trailer, front):
    left, right = Mesh(), Mesh()
    lining(left, sides["left"], front)
    lining(right, sides["right"], front)
    m.extend(left)
    m.extend(right, MIRROR_X)
    decks(m, front)
    # Upper deck: at its height the wall already leans, so the seats stand further in.
    for x in (-INNER + 0.06, INNER - 0.06):
        # Where the stairs come up there are no seats at the end.
        bays(m, x, FLOOR_UP, -6.16, 7)
    for x in (-INNER, INNER):
        if trailer and x > 0:
            folding(m, x, FLOOR_LOW, -5.3, 6)
            bays(m, x, FLOOR_LOW, 1.90, 2)
        elif trailer:
            bays(m, x, FLOOR_LOW, -1.70, 4)
            folding(m, x, FLOOR_LOW, -5.3, 6)
        else:
            bays(m, x, FLOOR_LOW, -3.42, 5)
            folding(m, x, FLOOR_LOW, -5.45, 3)
    # Rooms above the bogies
    for s in (-1, 1):
        if trailer and s < 0:
            for x in (-INNER, INNER):
                pair(m, x, -9.95, FLOOR_MIDDLE, 1)
            continue
        for x in (-INNER, INNER):
            y0, y1 = sorted((s * 9.40, s * 11.16))
            bays(m, x, FLOOR_MIDDLE, y0, 1)
    if trailer:
        # The toilet for wheelchairs, without a window
        cupboard(m, -0.15, INNER - 0.002, -1.72, -0.10, FLOOR_LOW, CEILING_LOW)
        cupboard(m, 0.62, INNER - 0.002, 11.18, 12.80, FLOOR_MIDDLE, CEILING_MIDDLE)
    else:
        cupboard(m, 0.62, INNER - 0.002, 11.18, 12.80, FLOOR_MIDDLE, CEILING_MIDDLE)
        cupboard(m, -INNER + 0.002, -0.62, 12.25, 12.80, FLOOR_MIDDLE, CEILING_MIDDLE)
