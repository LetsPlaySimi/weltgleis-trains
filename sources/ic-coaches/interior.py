"""What can be seen through the windows: floor, lining, ceiling with lamps, luggage racks, seats, tables, partitions and toilets.

Everything along the coach is from the seating plans [2] in measures.py; heights are estimates from photos.
"""
import math
import numpy as np
from measures import *
from shapes import *

I = "interior"
WALL, CEILING, CARPET = (0.60, 0.59, 0.56), (0.66, 0.66, 0.64), (0.050, 0.060, 0.085)
CLOTH, HEAD, SHELL = (0.030, 0.045, 0.120), (0.060, 0.085, 0.200), (0.20, 0.205, 0.215)
WOOD, METAL, DARK = (0.36, 0.22, 0.11), (0.42, 0.43, 0.44, 0.8), (0.035, 0.036, 0.038)
FRAME, CABINET, BLUE = (0.30, 0.31, 0.32), (0.47, 0.47, 0.45), (0.10, 0.16, 0.27)
RUBBISH = (0.12, 0.125, 0.13)


def slab(m, line, x0, x1, tint):
    """An outline in (y, z) made thick along x, looking round."""
    m.prism(line, I, (x0, 0, 0), (0, 1, 0), (0, 0, 1), x1 - x0, tint=tint, smooth=50)


def seat():
    """A double seat for people who look towards -Y. The origin is on the floor, in the middle of its place along the coach, beside the
    wall at x = 0; it reaches to x = SEAT_WIDTH."""
    m = Mesh()
    w = SEAT_WIDTH
    # Profiles seen from the side: y towards the back
    back = rounded([(0.10, 0.40), (0.24, 0.40), (0.345, 1.02), (0.375, 1.17), (0.31, 1.19), (0.255, 1.02), (0.17, 0.62)], [0.04, 0.03, 0.05, 0.03, 0.03, 0.2, 0.1], 2)
    shell = [(0.20, 0.30), (0.265, 0.30), (0.385, 1.00), (0.35, 1.02), (0.255, 0.42)]
    cushion = rounded([(-0.30, 0.31), (0.16, 0.29), (0.18, 0.43), (-0.24, 0.475), (-0.315, 0.43)], [0.03, 0, 0, 0.05, 0.04], 2)
    ear = rounded([(0.265, 0.98), (0.345, 0.98), (0.375, 1.17), (0.31, 1.19), (0.235, 1.15)], 0.03, 1)
    for a in (0.065, w / 2 + 0.025):
        b = a + w / 2 - 0.09
        slab(m, back, a, b, CLOTH)
        slab(m, cushion, a - 0.005, b + 0.005, CLOTH)
        for e in (a - 0.004, b - 0.040):
            slab(m, ear, e, e + 0.044, HEAD)
    slab(m, shell, 0.045, w - 0.045, SHELL)
    # Armrests: beside the wall, in the middle and at the aisle
    for x in (0.02, w / 2 - 0.02, w - 0.055):
        m.box((x, -0.21, 0.615), (x + 0.04, 0.25, 0.650), I, tint=DARK)
    m.box((w - 0.052, 0.12, 0.30), (w - 0.022, 0.24, 0.62), I, tint=SHELL)
    m.box((0.10, -0.12, 0.05), (w - 0.12, 0.16, 0.30), I, tint=DARK, skip="+z-z")
    # The folding table and the net at the back
    m.box((0.12, 0.345, 0.70), (0.48, 0.372, 0.93), I, tint=SHELL, skip="-y")
    m.box((w / 2 + 0.06, 0.345, 0.70), (w - 0.10, 0.372, 0.93), I, tint=SHELL, skip="-y")
    return m


def table(m, y, s):
    """Between two seats that face each other, s: side."""
    x0, x1 = s * (INSIDE - 0.02), s * (INSIDE - 0.98)
    m.box((x0, y - 0.235, FLOOR + 0.70), (x1, y + 0.235, FLOOR + 0.73), I, tint=WOOD)
    m.cyl((s * (INSIDE - 0.80), y, FLOOR), (s * (INSIDE - 0.80), y, FLOOR + 0.70), 0.03, I, 8, caps=False, tint=METAL)


def partition(m, y, tint=WALL, door=0.41, t=0.05, glass=True):
    """A wall across the coach with a door of glass in the middle."""
    top = CEILING_Z
    for s in (-1, 1):
        m.box((s * door, y - t / 2, FLOOR), (s * INSIDE, y + t / 2, top), I, tint=tint, skip="-z+z")
    m.box((-door, y - t / 2, FLOOR + 2.02), (door, y + t / 2, top), I, tint=tint, skip="+z-x+x")
    if glass:
        for s in (-1, 1):
            m.box((s * (door - 0.035), y - 0.02, FLOOR), (s * door, y + 0.02, FLOOR + 2.02), I, tint=METAL, skip="-z+z")


def shelves(m, y0, y1, s):
    """The luggage rack beside the partition: shelves of steel tubes."""
    for z in (0.12, 0.72, 1.32):
        m.box((s * (INSIDE - 0.02), y0, FLOOR + z), (s * 0.50, y1, FLOOR + z + 0.025), I, tint=METAL)
    m.box((s * 0.47, y0, FLOOR), (s * 0.50, y0 + 0.03, CEILING_Z), I, tint=METAL, skip="-z+z")
    m.box((s * 0.47, y1 - 0.03, FLOOR), (s * 0.50, y1, CEILING_Z), I, tint=METAL, skip="-z+z")


def racks(m, y0, y1):
    """Above the seats: a shelf with its bar and carriers, and the strip of light below it."""
    for s in (-1, 1):
        m.box((s * (INSIDE - 0.01), y0, RACK), (s * (INSIDE - 0.44), y1, RACK + 0.018), I, tint=FRAME)
        m.box((s * (INSIDE - 0.44), y0, RACK - 0.012), (s * (INSIDE - 0.47), y1, RACK + 0.045), I, tint=METAL)
        n = max(2, round((y1 - y0) / WINDOW_PITCH) + 1)
        for y in np.linspace(y0 + 0.02, y1 - 0.02, n):
            m.prism([(0, 0), (0.42, 0), (0.42, 0.02), (0, 0.13)] if s > 0 else [(0, 0), (0, 0.13), (-0.42, 0.02), (-0.42, 0)][::1], I,
                    (s * INSIDE, y + 0.012, RACK + 0.13), (-1, 0, 0), (0, 0, -1), 0.024, tint=METAL) if False else None
            m.box((s * (INSIDE - 0.01), y - 0.012, RACK - 0.05), (s * (INSIDE - 0.42), y + 0.012, RACK), I, tint=METAL, skip="+z")


def shellroom(m, y0, y1, windows, ends=True):
    """Floor, ceiling and the lined walls with holes for the windows. windows: for each side a list of outlines in (y, z)."""
    m.add([V(-INSIDE, y0, FLOOR), V(INSIDE, y0, FLOOR), V(INSIDE, y1, FLOOR), V(-INSIDE, y1, FLOOR)], I, tint=CARPET)
    for s in (-1, 1):
        f = lambda y, z, s=s: V(s * INSIDE, y, z)
        # Below the edge of the ceiling the lining is flat, above it bends inwards.
        m.surface(f, [(y0, FLOOR), (y1, FLOOR), (y1, BEND_Z), (y0, BEND_Z)], I, holes=windows[s], step=(99, 99), tint=WALL, flip=s > 0)
        for h in windows[s]:
            # The deep frame between lining and glass
            line = ccw(h)
            for a, b in zip(line, line[1:] + line[:1]):
                q = [V(s * INSIDE, *a), V(s * INSIDE, *b), V(s * (HALF - 0.05), *b), V(s * (HALF - 0.05), *a)]
                n = newell(np.array(q))
                c = np.array([0, np.mean([p[0] for p in line]), np.mean([p[1] for p in line])]) - np.mean(q, 0)
                m.add(q if n[1] * c[1] + n[2] * c[2] > 0 else q[::-1], I, tint=WALL)
        edge = [(INSIDE, BEND_Z), (INSIDE - 0.09, BEND_Z + 0.20), (INSIDE - 0.34, CEILING_Z - 0.03), (LAMP + 0.09, CEILING_Z)]
        for (a, za), (b, zb) in zip(edge, edge[1:]):
            q = [V(s * a, y0, za), V(s * a, y1, za), V(s * b, y1, zb), V(s * b, y0, zb)]
            m.add(q if newell(np.array(q))[2] < 0 else q[::-1], I, tint=CEILING)
        q = [V(s * (LAMP + 0.09), y0, CEILING_Z), V(s * (LAMP - 0.09), y0, CEILING_Z), V(s * (LAMP - 0.09), y1, CEILING_Z), V(s * (LAMP + 0.09), y1, CEILING_Z)]
        m.add(q if newell(np.array(q))[2] < 0 else q[::-1], "lamp")
    x = LAMP - 0.09
    m.add([V(-x, y0, CEILING_Z), V(-x, y1, CEILING_Z), V(x, y1, CEILING_Z), V(x, y0, CEILING_Z)], I, tint=CEILING)


def toilet(m, y0, y1, s, x=-0.02):
    """A box as high as the room. s: the side it is on."""
    a, b = s * INSIDE, s * x
    m.box((min(a, b), y0, FLOOR), (max(a, b), y1, CEILING_Z), I, tint=CABINET, skip="-z+z" + ("+x" if s > 0 else "-x"))


def seats(places):
    """Where the seats are: a matrix for each. places: (y, side, direction); direction -1 looks to the front."""
    out = []
    for y, s, d in places:
        t = move(s * INSIDE, y, FLOOR)
        # The seat lies at x > 0 beside a wall at x = 0 and looks to -y. Mirrored or turned it fits everywhere.
        a = Matrix.Diagonal((-s, 1 if d < 0 else -1, 1, 1))
        out.append(t @ a)
    return out
