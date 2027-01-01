"""What you see through the windows: floors, walls, ceilings, seats, rails and lamps. Floor heights from [1]; the colors of the seats and walls
are from photos of the inside (https://commons.wikimedia.org/wiki/File:DBAG_Class_620_Interior_second_class.JPG). The places of the seats are estimates.
It is one mesh with few triangles, because a train can have many of these cars.
"""
import math
import numpy as np
from measures import *
from section import arch, offset, s_of, wall
from shapes import *
from shell import DEEP, FLAT, FRAME, leaves, panes

INNER = SIDE - DEEP


def flat(m, pts, mat, n):
    """A flat piece that points to n."""
    p = np.array(pts, float)
    m.add(p if newell(p) @ V(*n) > 0 else p[::-1], mat)


def plate(m, a, b, mat, up=1):
    (x0, y0), (x1, y1), z = a, b[:2], b[2]
    flat(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat, (0, 0, up))


def lining(m, car, front, end):
    """x > 0: the inside of the wall with the edges of the windows and the doors."""
    f = offset(wall, -DEEP)
    holes = []
    for y0, y1, z, _, place in panes(car):
        h = rect(y0 + 0.03, z[0] + 0.03, y1 - 0.03, z[1] - 0.03)
        holes.append(h)
        m.rim(offset(wall, -0.012), h, "hood", DEEP - 0.012)
        if place is not None:
            # The back of the display
            a, b = sorted((place - 0.72, place + 0.72))
            m.box((SIDE - 0.16, a, SIGN_SIDE[2] - 0.17), (SIDE - 0.03, b, SIGN_SIDE[2] + 0.17), "hood")
    for s in (-1, 1):
        y0, y1 = sorted((s * DOOR[0], s * DOOR[1]))
        holes.append(rect(y0, FLOOR_LOW, y1, DOOR[3] - 0.03))
        m.surface(offset(wall, -0.055), rect(y0, FLOOR_LOW, y1, DOOR[3]), "hood", holes=[inset(g, 0.02) for _, _, g in leaves(s)], step=FLAT, flip=True)
    m.surface(f, rect(front, FLOOR_LOW - 0.05, end, BEND), "lining", holes=holes, step=FLAT, flip=True)
    top = s_of(3.50)
    m.grid(np.array([[f(y, s) for s in np.linspace(BEND, top, 4)] for y in (front, end)]), "lining", flip=True)
    x, z = f(0, top)[0], f(0, top)[2]
    # Ceiling: a slanting part with a band of light beside the middle
    flat(m, [(x, front, z), (x, end, z), (0.42, end, CEILING + 0.10), (0.42, front, CEILING + 0.10)], "lining", (0, 0, -1))
    flat(m, [(0.42, front, CEILING + 0.10), (0.42, end, CEILING + 0.10), (0.13, end, CEILING + 0.10), (0.13, front, CEILING + 0.10)], "lining", (0, 0, -1))
    flat(m, [(0.13, front, CEILING + 0.07), (0.13, end, CEILING + 0.07), (0, end, CEILING + 0.07), (0, front, CEILING + 0.07)], "lamp", (0, 0, -1))
    # The rack for luggage above the windows
    for a, b in ((4.5, min(end, 12.2)), (max(front, -12.2), -4.5)):
        m.box((0.92, a, 3.085), (1.25, b, 3.10), "rail")
        m.box((0.90, a, 3.08), (0.925, b, 3.14), "seat", skip="-z")


def floors(m, front, end):
    w = INNER
    plate(m, (-w, -RAMP), (w, RAMP, FLOOR_LOW), "floor")
    for s, far in ((-1, front), (1, end)):
        a, b = sorted((s * (RAMP + 0.60), far))
        plate(m, (-w, a), (w, b, FLOOR_HIGH), "floor")
        # Two steps
        for i in range(2):
            z0 = FLOOR_LOW + (FLOOR_HIGH - FLOOR_LOW) * i / 2
            z1 = FLOOR_LOW + (FLOOR_HIGH - FLOOR_LOW) * (i + 1) / 2
            y0, y1 = s * (RAMP + 0.30 * i), s * (RAMP + 0.30 * (i + 1))
            flat(m, [(-w, y0, z0), (w, y0, z0), (w, y0, z1), (-w, y0, z1)], "feet", (0, -s, 0))
            flat(m, [(-w, y0, z1), (w, y0, z1), (w, y1, z1), (-w, y1, z1)], "floor", (0, 0, 1))
        for x in (-1, 1):
            # Glass screens with a rail beside the doors
            y = s * 4.16
            m.cyl((x * 0.50, y, FLOOR_LOW), (x * 0.50, y, 3.35), 0.018, "rail", 6, caps=False)
            a, b = sorted((x * 0.50, x * INNER))
            m.box((a, y - 0.02, FLOOR_LOW), (b, y + 0.02, 1.75), "hood")
            y = s * 2.10
            m.cyl((x * 0.62, y, FLOOR_LOW), (x * 0.62, y, 3.35), 0.018, "rail", 6, caps=False)
            m.tube([(x * 0.62, s * 2.1, 2.72), (x * 0.62, 0, 2.72)], 0.016, "rail", 6, caps=False)


# ---- Seats

LEAN = 0.17  # of the backs


def _outline(low, high, z0, z1, r):
    return rounded([(-low / 2, z0), (low / 2, z0), (high / 2, z1), (-high / 2, z1)], [0.0, 0.0, r, r], 2)


CUSHION, HEAD, SHELL = _outline(0.43, 0.42, 0.42, 0.90, 0.02), _outline(0.435, 0.34, 0.88, 1.20, 0.10), _outline(0.455, 0.44, 0.34, 0.92, 0.03)


def pair(m, x, y, z, d, wide=0.455, n=2):
    """n seats beside each other. Their backs are at y and they face d (1: towards +y). x is that of the wall side, its sign is the side."""
    s = math.copysign(1, x)
    up = (0, -LEAN * d, 1)
    for i in range(n):
        c = s * (abs(x) - 0.02 - wide / 2 - i * (wide + 0.012))

        def part(line, mat, ahead, depth, back=False):
            m.prism([(d * a, b - 0.42) for a, b in line], mat, (c, y + d * ahead, z + 0.42), (d, 0, 0), up, depth, back=back, smooth=50)
        part(SHELL, "seat", 0.005, 0.030, True)
        part(CUSHION, "cloth", 0.075, 0.070)
        part(HEAD, "leather", 0.085, 0.110, True)
        line = [(0.495, 0.375), (0.490, 0.440), (0.460, 0.455), (0.060, 0.430), (0.060, 0.350)]
        m.prism([(d * a, b) for a, b in line], "cloth", (c - 0.215, y, z), (0, 1, 0), (0, 0, 1), 0.43, smooth=60)
    # Light gray arm at the aisle with a wood pad, and the leg
    b = abs(x) - 0.02 - n * (wide + 0.012)
    x0, x1 = sorted((s * (b + 0.012), s * (b - 0.028)))
    u, v = sorted((y + d * 0.08, y + d * 0.42))
    m.box((x0, u, z + 0.625), (x1, v, z + 0.650), "wood")
    m.box((x0, u, z + 0.600), (x1, v, z + 0.625), "arm", skip="+z")
    m.box((x0, y + d * 0.005, z + 0.35), (x1, y + d * 0.06, z + 0.625), "arm")
    c = s * (abs(x) - 0.02 - n * wide / 2)
    u, v = sorted((y + d * 0.14, y + d * 0.34))
    m.box((c - 0.04, u, z), (c + 0.04, v, z + 0.35), "seat", skip="-z+z")


def rows(m, x, z, y0, y1, groups):
    """Seats from y0 to y1: groups of four, with a row behind them if there is space."""
    pitch = (y1 - y0) / groups
    for i in range(groups):
        a = y0 + pitch * i
        pair(m, x, a + 0.06, z, 1)
        pair(m, x, a + pitch - 0.06, z, -1)


def folding(m, x, z, y0, n):
    """Folding seats along the wall, where there is space for bicycles."""
    s = math.copysign(1, x)
    for i in range(n):
        y = y0 + i * 0.50
        a, b = sorted((s * abs(x), s * (abs(x) - 0.08)))
        m.box((a, y, z + 0.42), (b, y + 0.45, z + 0.95), "cloth")
        a, b = sorted((s * (abs(x) - 0.08), s * (abs(x) - 0.13)))
        m.box((a, y, z + 0.44), (b, y + 0.45, z + 0.84), "seat")


def wall_end(m, y, s, passage):
    """The wall at the end of the room. s is its side: 1 for the rear. `passage`: with the opening to the next car, as wide as the bellows."""
    z = FLOOR_LOW
    edge = arch(z, 3.50, DEEP)
    top = edge[-1][1]
    if passage:
        for k in (-1, 1):
            flat(m, [(k * 0.66, y, z), *((k * a, y, b) for a, b in edge), (k * 0.66, y, top)], "lining", (0, -s, 0))
        flat(m, [(-0.66, y, 3.08), (0.66, y, 3.08), (0.66, y, top), (-0.66, y, top)], "lining", (0, -s, 0))
    else:
        flat(m, [*((a, y, b) for a, b in edge), *((-a, y, b) for a, b in edge[::-1])], "lining", (0, -s, 0))


def build(m, car, front):
    end = END - 0.10
    start = -end if car == "c" else -10.20
    half = Mesh()
    lining(half, car, start, end)
    m.extend(half)
    m.extend(half, MIRROR_X)
    floors(m, start, end)
    wall_end(m, end, 1, True)
    wall_end(m, start, -1, car == "c")
    x = INNER
    for s in (-1, 1):
        # High floor: to the rear four groups, towards the cab three
        for k in (-1, 1):
            if s > 0 or car == "c":
                a, b = sorted((s * 5.05, s * 12.30))
                rows(m, k * x, FLOOR_HIGH, a, b, 4)
            else:
                rows(m, k * x, FLOOR_HIGH, -10.12, -5.05, 3)
    # Low floor between the doors: on the left folding seats, on the right seats in rows
    folding(m, x, FLOOR_LOW, -1.95, 7)
    rows(m, -x, FLOOR_LOW, -1.95, 1.95, 2)
    if car == "c":
        # The toilet with its curved wall takes the place of some seats [3]
        line = rounded([(0.25, 5.0), (INNER, 5.0), (INNER, 6.25), (0.25, 6.25)], [0.25, 0, 0, 0.25], 4)
        m.prism(line, "lining", (0, 0, FLOOR_LOW), (1, 0, 0), (0, 1, 0), 2.42, back=False, smooth=40)
