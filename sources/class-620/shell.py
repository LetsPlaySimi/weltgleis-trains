"""The body: walls with windows and doors, roof, end wall with the bellows, and the floor pans below."""
import math
import numpy as np
from measures import *
from section import EDGE, MID, ROOF_STEPS, offset, s_of, section, wall
from shapes import *

U = "underframe"
GREY, DARK, BLACK = (0.075, 0.080, 0.085), (0.024, 0.0245, 0.026), (0.012, 0.012, 0.013)
SKIRT = (0.095, 0.108, 0.112)
LIGHT, STEEL, ALU = (0.30, 0.31, 0.32), (0.30, 0.30, 0.30, 0.8), (0.42, 0.42, 0.41, 0.6)
FLAT = (30, 30)  # a step for surfaces that do not bend
DEEP = 0.07  # from the skin to the lining
FRAME = 0.045  # the black edge of the windows
ROUND = 0.05


def both(m, build, *args):
    """Calls `build` for x > 0 and adds the mirror image."""
    a = Mesh()
    build(a, *args)
    m.extend(a)
    m.extend(a, MIRROR_X)


def pane(m, y0, y1, z, opening=False, sign=None, glass="glass"):
    """A window that is glued into the wall: a dark joint, a black edge, and the clear glass. `opening`: the upper part is a hinged pane."""
    line = rect(y0, z[0], y1, z[1], ROUND, 3)
    frit = inset(line, 0.010)
    m.surface(wall, line, "rubber", holes=[frit], step=FLAT)
    clear = [rect(y0 + FRAME, z[0] + FRAME, y1 - FRAME, z[1] - FRAME, 0.02, 1)]
    if opening:
        bar = z[1] - 0.47  # [2]
        clear = [rect(y0 + FRAME, z[0] + FRAME, y1 - FRAME, bar - 0.03, 0.02, 1), rect(y0 + FRAME + 0.02, bar + 0.03, y1 - FRAME - 0.02, z[1] - FRAME - 0.02, 0.02, 1)]
    f = offset(wall, -0.004)
    m.surface(f, frit, "black", holes=clear, step=FLAT)
    for c in clear:
        m.surface(offset(wall, -0.007), c, glass, step=FLAT)
    if opening:
        # The frame of the hinged pane is a little in front of the glass
        o = rect(y0 + 0.02, z[1] - 0.47, y1 - 0.02, z[1] - 0.02, 0.03, 2)
        m.surface(offset(wall, 0.001), o, "rubber", holes=[inset(o, 0.022)], step=FLAT)
    if sign is not None:
        w, h, zc = SIGN_SIDE
        a, b, c, d = sign - w / 2 - 0.03, sign + w / 2 + 0.03, zc - h / 2 - 0.03, zc + h / 2 + 0.03
        m.surface(offset(wall, -0.0035), rect(a, c, b, d), "screen", step=FLAT)


def sign(side, y):
    """The lit part of the display on one side (1 is the left side). The game writes the text."""
    m = Mesh()
    w, h, z = SIGN_SIDE
    m.add([V(side * (SIDE - 0.001), y + side * a * w / 2, z + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "sign", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return m


LEAF_GLASS = 0.145, 0.975, 2.800  # the margin beside the glass of a door leaf, and the height [3]


def leaves(s):
    a, b, z0, z1 = DOOR
    mid = (a + b) / 2
    for u, v in ((a + 0.022, mid - 0.012), (mid + 0.012, b - 0.022)):
        y0, y1 = sorted((s * u, s * v))
        yield y0, y1, rect(y0 + LEAF_GLASS[0], LEAF_GLASS[1], y1 - LEAF_GLASS[0], LEAF_GLASS[2], 0.05, 2)


def door(m, s):
    """Two leaves that move out and slide. [3]"""
    a, b, z0, z1 = DOOR
    f = offset(wall, -0.014)
    for y0, y1, glass in leaves(s):
        line = rect(y0, z0 + 0.012, y1, z1 - 0.022)
        m.surface(f, line, "paint", holes=[glass], step=FLAT, isl="wall")
        m.rim(f, line, "rubber", 0.04, inward=False)
        m.surface(offset(wall, -0.015), glass, "black", holes=[inset(glass, 0.022)], step=FLAT)
        m.surface(offset(wall, -0.018), inset(glass, 0.020), "glass", step=FLAT)
        m.rim(offset(wall, -0.018), inset(glass, 0.022), "hood", 0.03)
    y0, y1 = sorted((s * a, s * b))
    hole = rect(y0, z0, y1, z1)
    m.rim(wall, hole, "rubber", 0.05)
    mid = s * (a + b) / 2
    for u, v in ((y0, y0 + 0.03), (mid - 0.014, mid + 0.014), (y1 - 0.03, y1)):
        m.add([V(SIDE - 0.032, u, z0), V(SIDE - 0.032, v, z0), V(SIDE - 0.032, v, z1), V(SIDE - 0.032, u, z1)], "rubber")
    # Push button on the leaf that is nearer to the end of the car
    y = mid + 0.075
    m.lathe([(0.042, 0), (0.042, 0.006), (0.034, 0.011), (0.028, 0.011)], "trim", (SIDE - 0.014, y, 1.62), (1, 0, 0), 14)
    m.lathe([(0.028, 0.011), (0.024, 0.016), (0, 0.017)], "button", (SIDE - 0.014, y, 1.62), (1, 0, 0), 12)
    # The sill, and the box with the sliding step below it
    m.box((SIDE - 0.06, y0 + 0.02, z0 - 0.012), (SIDE + 0.006, y1 - 0.02, z0 + 0.008), "trim", skip="-x")
    m.box((SIDE - 0.25, y0 + 0.06, z0 - 0.125), (SIDE + 0.010, y1 - 0.06, z0 - 0.045), U, 0.008, tint=GREY)
    # A gutter above it
    m.box((SIDE - 0.02, y0 - 0.05, z1 + 0.014), (SIDE + 0.014, y1 + 0.05, z1 + 0.030), "paint", 0.0, isl="wall", skip="-x")


def panes(car):
    """The windows of one side: y0, y1, heights, does a part open, place of the display."""
    out = []
    place = SIGN_PLACE if car == "c" else -SIGN_PLACE
    for s in (-1, 1):
        for i, (a, b, z) in enumerate(WINDOWS):
            if s < 0 and car != "c" and i == 4:
                continue
            y0, y1 = sorted((s * a, s * b))
            out.append((y0, y1, z, i == 1, place if y0 < place < y1 else None))
    return out


def side(m, car, front):
    """x > 0, from y = `front` to the rear end."""
    holes = [rect(y0, z[0], y1, z[1], ROUND, 3) for y0, y1, z, _, _ in panes(car)]
    for s in (-1, 1):
        y0, y1 = sorted((s * DOOR[0], s * DOOR[1]))
        holes.append(rect(y0, DOOR[2], y1, DOOR[3]))
        door(m, s)
    end = END - BEVEL
    rear = GAP + [(END, 0.50)]
    # Two halves, because they are in different rows of the texture
    for a, b in ((front, 0.0), (0.0, end)):
        if a < 0 and car != "c":
            low = [(front, 0.93), (-GAP[1][0], 0.93), (-GAP[0][0], SILL), (0, SILL)]
        elif a < 0:
            low = [(-end, 0.50), *[(-y, z) for y, z in GAP[:-1][::-1]], (0, SILL)]
        else:
            low = [(0, SILL), *GAP[:-1], (end, 0.50)]
        line = low + [(b, BEND), (a, BEND)]
        m.surface(wall, line, "paint", holes=[h for h in holes if a <= np.mean([p[0] for p in h]) < b], step=FLAT, isl="wall")
        ss = np.linspace(BEND, EDGE, 6)
        P = np.array([[wall(y, s) for s in ss] for y in (a, b)])
        m.grid(P, "paint", isl="wall", normals=np.array([[normal(s) for s in ss]] * 2))
        # The lower edge has a flange
        q = [V(SIDE, y, z) for y, z in low]
        for p0, p1 in zip(q, q[1:]):
            d = V(0.05, 0, 0)
            m.add([p0, p0 - d, p1 - d, p1], U, tint=GREY)
    for p in panes(car):
        pane(m, *p)
    small(m, car)


def normal(s):
    e = 1e-3
    (x0, z0), (x1, z1) = section(max(s - e, 0)), section(min(s + e, MID))
    return unit(V(z1 - z0, 0, x0 - x1))


def small(m, car):
    """Small parts on the wall. [3]"""
    # The handles for an emergency, behind small lids between the doors
    for y in (-2.06, 2.06):
        m.box((SIDE - 0.004, y - 0.075, 1.07), (SIDE + 0.006, y + 0.075, 1.23), "rubber", skip="-x")
        m.box((SIDE, y - 0.055, 1.09), (SIDE + 0.009, y + 0.055, 1.21), "trim", skip="-x")
    # Lids in the gray skirt
    for y0, y1 in ((-7.35, -6.25), (-5.95, -4.55), (-1.75, -0.45), (0.45, 1.75), (4.55, 5.95), (6.25, 7.35)):
        line = rect(y0, 0.655, y1, 0.90, 0.015, 1)
        for y in (y0 + 0.07, y1 - 0.07):
            m.lathe([(0.016, 0), (0.016, 0.004), (0, 0.004)], "rubber", (SIDE, y, 0.86), (1, 0, 0), 8)


def roof(m, front):
    """x > 0: one strip, because the cross-section does not change."""
    P = np.array([[wall(y, s) for s in ROOF_STEPS] for y in (front, END - BEVEL)])
    N = np.array([[normal(s) if s < MID else V(0, 0, 1) for s in ROOF_STEPS]] * 2)
    m.grid(P, "paint", isl="roof", normals=N)
    # The gutter at the edge of the roof
    x, z = section(EDGE)
    for a, b in ((front, 0.0), (0.0, END - BEVEL)):
        m.box((x - 0.02, a, z - 0.016), (x + 0.014, b, z + 0.002), "paint", isl="wall", skip="-x-y+y")


# ---- End wall, bellows

BEVEL = 0.04


def outline(d=0.0, low=0.50):
    """The cross-section, smaller by d, from the lower edge at x > 0 across the roof to the other side: x, z."""
    s = [low + d, 1.2, 2.2, *np.linspace(BEND, EDGE, 6), *ROOF_STEPS[1:]]
    pts = []
    for q in s:
        x, z = section(q)
        n = normal(q) if q < MID else V(0, 0, 1)
        pts.append((x - n[0] * d, z - n[2] * d if q > low + d else z))
    return pts + [(-x, z) for x, z in pts[-2::-1]]


PASSAGE = 0.64, FLOOR_HIGH + 0.02, 3.10  # half of the width, floor, ceiling


def ring(w, low, high, r, n=4):
    return rounded([(w, low), (w, high), (-w, high), (-w, low)], r, n)


def end_wall(m):
    """At the rear, y = END, with one half of the bellows. [2], [3]"""
    big, small_ = outline(), outline(BEVEL)
    y = END - BEVEL
    back = V(0, 1, 0)
    for i in range(len(big) - 1):
        a, b, c, d = big[i], big[i + 1], small_[i + 1], small_[i]
        na, nb = (unit(V(p[0] - q[0], 0, p[1] - q[1])) for p, q in ((a, d), (b, c)))
        m.add([V(a[0], y, a[1]), V(b[0], y, b[1]), V(c[0], END, c[1]), V(d[0], END, d[1])][::-1], "paint", [back, back, nb, na], isl="end")
    hole = ring(1.02, 0.86, 3.34, 0.20)
    m.prism([(-x, z) for x, z in small_], "paint", (0, END - 0.002, 0), (-1, 0, 0), (0, 0, 1), 0.002, isl="end", back=False, holes=[hole])
    # The folds: wide and narrow rings in turn
    n = 5
    ys = np.linspace(END - 0.03, JOINT, 2 * n + 1)
    rings = []
    for i, q in enumerate(ys):
        d = 0.0 if i % 2 else 0.055
        rings.append([V(x, q, z) for x, z in ring(1.055 - d, 0.83 + d, 3.37 - d, 0.24 - d, 3)])
    k = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for j in range(k):
            m.add([a[j], b[j], b[(j + 1) % k], a[(j + 1) % k]], "bellows")
    # Inside: a lining of gray ribs around the passage
    w, z0, z1 = PASSAGE
    tube = ring(w, z0, z1, 0.16, 2)
    q0, q1 = END - 0.10, JOINT
    for j in range(len(tube)):
        (xa, za), (xb, zb) = tube[j], tube[(j + 1) % len(tube)]
        m.add([V(xa, q0, za), V(xa, q1, za), V(xb, q1, zb), V(xb, q0, zb)][::-1], "hood")
    face = ring(1.03, 0.85, 3.35, 0.20)
    m.prism([(-x, z) for x, z in face], "bellows", (0, END - 0.02, 0), (-1, 0, 0), (0, 0, 1), 0.004, holes=[[(-x, z) for x, z in tube]], back=False)
    m.add([V(-w, q0, z0 + 0.004), V(w, q0, z0 + 0.004), V(w, q1, z0 + 0.004), V(-w, q1, z0 + 0.004)], "feet")
    # Drawbar between the cars, dampers and cables
    m.cyl((0, END - 0.35, 0.58), (0, JOINT, 0.58), 0.075, U, 12, tint=DARK)
    m.box((-0.30, END - 0.10, 0.42), (0.30, END + 0.02, 0.76), U, 0.02, tint=DARK)
    for x in (-1, 1):
        m.cyl((x * 1.16, END - 0.05, 2.1), (x * 1.16, JOINT, 2.1), 0.035, U, 8, tint=DARK)
        m.cable([(x * 0.72, END, 0.74), (x * 0.74, END + 0.22, 0.52), (x * 0.74, JOINT, 0.46)], 0.022, "rubber", 6, 6)
        m.cable([(x * 0.84, END, 0.74), (x * 0.86, END + 0.20, 0.55), (x * 0.86, JOINT, 0.50)], 0.022, "rubber", 6, 6)


# ---- Below the floor

TUB = 7.60


def below(m, car, front):
    """x > 0: the closed pan between the bogies and the floor above them. [2], [3]"""
    x0, x1 = SIDE - 0.05, 1.20
    pan = [(x0, SILL + 0.02), (x0 - 0.02, 0.50), (x1, 0.36), (0.0, 0.36)]
    for (a, za), (b, zb) in zip(pan, pan[1:]):
        m.add([V(a, -TUB, za), V(a, TUB, za), V(b, TUB, zb), V(b, -TUB, zb)][::-1], U, tint=DARK)
    for s in (-1, 1):
        # The gray cover of the engine goes from the skirt down to the inside, and its lower corner points to the bogie [3]
        q = [V(SIDE - 0.002, s * 7.68, 0.625), V(1.19, s * 8.06, 0.42), V(1.15, s * 6.95, 0.33), V(1.15, s * 4.62, 0.33), V(SIDE - 0.002, s * 4.28, 0.625)]
        for t in ((0, 1, 2), (0, 2, 3), (0, 3, 4)):
            p = [q[i] for i in t]
            m.add(p if newell(np.array(p))[0] > 0 else p[::-1], U, tint=SKIRT)
            p = [v - V(0.03, 0, -0.01) for v in p]
            m.add(p if newell(np.array(p))[0] < 0 else p[::-1], U, tint=DARK)
        y = s * TUB
        face = [V(0, y, 0.36), V(x1, y, 0.36), V(x0 - 0.02, y, 0.50), V(x0, y, SILL + 0.02), V(x0, y, 0.95), V(0, y, 0.95)]
        m.add(face if s < 0 else face[::-1], U, tint=DARK)
        end = END - 0.02 if s > 0 or car == "c" else -front
        ya, yb = sorted((s * TUB, s * end))
        m.add([V(0, ya, 0.95), V(SIDE - 0.02, ya, 0.95), V(SIDE - 0.02, yb, 0.95), V(0, yb, 0.95)][::-1], U, tint=DARK)
        # A beam along the edge, and pipes above the bogie
        m.box((SIDE - 0.16, ya, 0.87), (SIDE - 0.06, yb, 0.95), U, tint=DARK, skip="+z")
        for x, z, r in ((0.60, 0.90, 0.024), (0.68, 0.91, 0.016), (0.45, 0.89, 0.030)):
            m.cyl((x, ya, z), (x, yb, z), r, U, 6, tint=DARK, caps=False)
        # The gray bracket for the yaw damper [3]
        y = s * 8.40
        m.prism([(y - 0.24, 0.95), (y + 0.24, 0.95), (y + 0.05, 0.60), (y - 0.05, 0.60)][:: 1], U, (1.245, 0, 0), (0, 1, 0), (0, 0, 1), 0.05, 0.007, tint=GREY)
        m.box((1.13, y - 0.05, 0.60), (1.25, y + 0.05, 0.95), U, tint=GREY)
        if s > 0 or car == "c":
            # Behind the skirt at the end of the car
            ya, yb = sorted((s * 10.80, s * 12.78))
            m.box((0.0, ya, 0.56), (1.24, yb, 0.95), U, tint=DARK, skip="-x+z")


def engine(m, s):
    """One engine with its gearbox and cooler hangs below the high floor at the end s, between the door and the bogie. [1], [2]"""
    ya, yb = sorted((s * 4.15, s * 7.35))
    m.box((-1.08, ya, 0.27), (1.08, yb, 0.40), U, 0.03, tint=GREY)
    for i in range(3):
        y = ya + (yb - ya) * (i + 0.5) / 3
        m.box((-0.95, y - 0.44, 0.245), (0.95, y + 0.44, 0.28), U, 0.012, tint=DARK)


def tanks(m, s):
    """Where a car has no engine: fuel tank, batteries and air tanks."""
    for i, (a, b) in enumerate(((4.3, 5.6), (5.8, 7.2))):
        ya, yb = sorted((s * a, s * b))
        m.box((-1.15, ya, 0.33), (1.15, yb, 0.42), U, 0.03, tint=DARK)
