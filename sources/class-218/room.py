"""The room around the desk: lining, windows from inside, doors, the wall to the machine room, seats. The places of windows and doors are
those of the outside; the wall behind the driver and the ceiling are estimates."""
import math
import numpy as np
from mathutils import Matrix
import body
import cab
import roof
from body import corner, front, offset, side_x
from measures import *
from scene import TILED
from shapes import *

YELLOW, BLACK = "sw_yellow", "sw_dark"


def band(m, at, line, profile, mat):
    """A ridge, a frame or a seal along a closed line. The profile has pairs: how far inside the line, and how high."""
    rows = [inset(line, d) for d, _ in profile]
    P = np.array([[at(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(rows[0]))])
    j = int(np.argmax([abs(b[0] - a[0]) for a, b in zip(profile, profile[1:])]))
    out = at(0, 0, 1) - at(0, 0, 0)
    m.grid(P, mat, closed_u=True, flip=np.cross(P[1][j] - P[0][j], P[0][j + 1] - P[0][j]) @ out < 0)


def flat(m, at, outline, h, mat, holes=()):
    pts, tris = triangulate(outline, holes)
    out = at(0, 0, 1) - at(0, 0, 0)
    for t in tris:
        q = np.array([at(*pts[i], h) for i in t])
        m.add(q if newell(q) @ out > 0 else q[::-1], mat)


def leaf(m, at, outline, h, mat, edge=0.004):
    """A flat piece with a round edge."""
    flat(m, at, inset(outline, edge), h, mat)
    band(m, at, outline, [(0, 0), (0, h - edge), (edge * 0.3, h - edge * 0.3), (edge, h)], mat)


def screw(m, at, u, v, r=0.0085, mat="sw_steel"):
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r, 0), (r * 0.85, r * 0.25), (r * 0.40, r * 0.36), (0, r * 0.05)], mat, o, out, 7, 60)


def hazard(m, at, u0, u1, v0, v1, h):
    """Black and yellow stripes."""
    w = v1 - v0
    n = round((u1 - u0) / (w * 1.1))
    d = (u1 - u0) / n
    for i in range(n):
        for a, b, mat in ((0, 0.5, YELLOW), (0.5, 1, BLACK)):
            q = [(u0 + d * (i + a), v0), (u0 + d * (i + b), v0), (min(u0 + d * (i + b) + w * 0.6, u1), v1), (min(u0 + d * (i + a) + w * 0.6, u1), v1)]
            flat(m, at, q, h, mat) if abs(q[2][0] - q[3][0]) > 1e-4 else m.add([at(*p, h) for p in q[:3]], mat)


def rail(m, a, b, out, r=0.0125, mat="sw_steel", far=0.055):
    """A bar to hold on to, with round feet."""
    a, b, out = V(*a), V(*b), V(*out)
    e = unit(b - a)
    path = [a, a + out * far * 0.7, a + out * far * 0.93 + e * 0.012, a + out * far + e * 0.035, b + out * far - e * 0.035, b + out * far * 0.93 - e * 0.012, b + out * far * 0.7, b]
    m.tube(path, r, mat, 8, caps=False)
    for p in (a, b):
        m.lathe([(0.026, 0), (0.025, 0.004), (0.014, 0.006)], mat, p, out, 10, 50)


def bolt(m, at, u, v, r):
    """With a washer and six sides."""
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r * 1.35, 0), (r * 1.3, r * 0.2), (r * 0.9, r * 0.22)], "sw_steel", o, out, 8)
    m.lathe([(r, r * 0.2), (r, r * 0.75), (r * 0.8, r * 0.9), (0, r * 0.9)], "sw_steel", o, out, 6)


def handle(m, at, y, z):
    """A lever of steel on a long plate with the lock below it."""
    out = at(0, 0, 1) - at(0, 0, 0)
    plate = rounded(rect(y - 0.026, z - 0.115, y + 0.026, z + 0.095), 0.024, 6)
    leaf(m, at, plate, 0.0085, "sw_silver", 0.003)
    top = lambda a, b, d=0.0: at(a, b, d + 0.0085)
    for b in (-0.095, 0.075):
        screw(m, top, y, z + b, 0.0065, "sw_dark")
    c = z + 0.030
    m.lathe([(0.0175, 0), (0.0175, 0.004), (0.0125, 0.007), (0.0115, 0.020)], "sw_steel", top(y, c), out, 16, 50)
    # From the axle around the corner and along the door, thinner and rounded at its end
    path = [top(y, c, 0.018), top(y, c, 0.034), top(y + 0.004, c, 0.044), top(y + 0.014, c, 0.051), top(y + 0.030, c, 0.053), top(y + 0.075, c - 0.001, 0.052), top(y + 0.118, c - 0.004, 0.050), top(y + 0.130, c - 0.005, 0.0485), top(y + 0.1345, c - 0.005, 0.048)]
    m.tube(path, [0.0110, 0.0110, 0.0112, 0.0112, 0.0108, 0.0100, 0.0098, 0.0075, 0.0030], "sw_steel", 12)
    m.lathe([(0.0135, 0), (0.0130, 0.003), (0.0100, 0.0035), (0.0100, 0.002), (0, 0.002)], "sw_steel", top(y, z - 0.052), out, 16, 40)
    flat(m, top, rect(y - 0.0013, z - 0.059, y + 0.0013, z - 0.045), 0.0028, "sw_dark")


def cupboard(m, at, x0, x1, z0, z1, slots=None, columns=1):
    o = rect(x0, z0, x1, z1, 0.012, 3)
    band(m, at, inset(o, -0.005), [(0, 0.0008), (0.006, 0.0008)], "sw_dark")
    leaf(m, at, o, 0.016, "lining", 0.005)
    top = lambda x, z, d=0.0: at(x, z, d + 0.016)
    for q in inset(rect(x0, z0, x1, z1), 0.028):
        screw(m, top, *q, 0.0075)
    for z in (z0 + (z1 - z0) * 0.2, z0 + (z1 - z0) * 0.8):
        # Turned by a quarter they open
        m.lathe([(0.019, 0), (0.019, 0.010), (0.016, 0.017), (0.0, 0.018)], "sw_black", top(x0 + 0.040, z), (0, -1, 0), 10, 40)
        cab.block(m, lambda a, b, d: top(x0 + 0.040 + a, z + b, 0.017 + d), (-0.0035, -0.015, 0), (0.0035, 0.015, 0.008), "sw_black")
    if slots:
        wide = (x1 - x0 - 0.16) / columns
        for c in range(columns):
            for i in range(int((slots[1] - slots[0]) / 0.018)):
                a, z = x0 + 0.08 + wide * c + 0.012, slots[0] + 0.018 * i
                # A slot, and the lip above it
                flat(m, top, [(a, z), (a + wide - 0.024, z), (a + wide - 0.024, z + 0.007), (a, z + 0.007)], 0.0008, "sw_dark")
                q = [top(a, z + 0.0125, 0.0002), top(a, z + 0.0055, 0.005), top(a + wide - 0.024, z + 0.0055, 0.005), top(a + wide - 0.024, z + 0.0125, 0.0002)]
                m.add(q if newell(np.array(q))[1] < 0 else q[::-1], "lining")


def extinguisher(m, x, y):
    z = FLOOR + 0.06
    m.lathe([(0.0, 0.0), (0.060, 0.0), (0.070, 0.012), (0.071, 0.02), (0.071, 0.40), (0.066, 0.435), (0.048, 0.465), (0.022, 0.480), (0.022, 0.500), (0.0, 0.500)], "sw_red", (x, y, z), (0, 0, 1), 16, 50)
    m.lathe([(0.0715, 0.14), (0.0718, 0.145), (0.0718, 0.30), (0.0715, 0.305)], "sw_white", (x, y, z), (0, 0, 1), 16)
    m.box((x - 0.016, y - 0.016, z + 0.495), (x + 0.016, y + 0.016, z + 0.535), "sw_steel")
    m.box((x - 0.011, y - 0.10, z + 0.535), (x + 0.011, y + 0.02, z + 0.545), "sw_black")
    m.tube([(x, y - 0.012, z + 0.520), (x + 0.05, y - 0.03, z + 0.52), (x + 0.088, y - 0.03, z + 0.45), (x + 0.086, y - 0.03, z + 0.30), (x + 0.082, y - 0.03, z + 0.18)], 0.009, "sw_soft", 8)
    for h in (0.10, 0.36):
        m.lathe([(0.0735, h), (0.0745, h + 0.002), (0.0745, h + 0.023), (0.0735, h + 0.025)], "sw_soft", (x, y, z), (0, 0, 1), 16)
        m.box((x - 0.03, y + 0.06, z + h), (x + 0.03, y + 0.095, z + h + 0.025), "sw_soft")


def pillow(m, at, outline, rings, mat="cloth"):
    """Something soft: rings around the middle, each with its size and height, from the lower edge to the middle of the top."""
    p = np.array(ccw(outline))
    c = p.mean(0)
    size = np.linalg.norm(p - c, axis=1).mean()
    way, P, T = 0.0, [], []
    for i, (s, h) in enumerate(rings):
        if i:
            way += math.hypot((s - rings[i - 1][0]) * size, h - rings[i - 1][1])
        P.append([at(*(c + (q - c) * s), h) for q in p])
        T.append(way)
    # The cloth begins in the middle, so that the ribs are straight there.
    T = [(way - t) / size + rings[-1][0] for t in T]
    uv = np.array([[((q - c) * t + c) / TILED["cloth"][1] for q in p] for t in T])
    P, out = np.array(P), at(0, 0, 1) - at(0, 0, 0)
    n = len(rings)
    flip = np.cross(P[n - 1][0] - P[n - 2][0], P[n - 2][1] - P[n - 2][0]) @ out < 0
    m.grid(P, mat, closed_v=True, flip=flip, uv=uv)
    q = P[-1]
    m.add(q if newell(q) @ out > 0 else q[::-1], mat, uv=uv[-1] if newell(q) @ out > 0 else uv[-1][::-1])


def soft(thick, seam=0.80):
    """The side of a cushion with its piping, a round edge, and a sewn line on top."""
    t = thick
    return [(0.90, 0.0), (0.99, 0.014), (1.0, t * 0.55), (0.98, t * 0.82), (0.93, t * 0.95), (seam + 0.02, t), (seam, t - 0.006), (seam - 0.02, t), (0.55, t * 1.05), (0.25, t * 1.07)]


def seat(m, x, y, turn=0.0):
    """On a sprung foot, looking towards -Y."""
    s = Mesh()
    # The foot leans, on a plate with four bolts.
    up = lambda a, b, h: V(a, b, h)
    leaf(s, up, rect(-0.17, -0.17, 0.17, 0.17, 0.01, 2), 0.012, "sw_black", 0.003)
    for a in (-0.135, 0.135):
        for b in (-0.135, 0.135):
            bolt(s, lambda u, v, h=0.0: V(u, v, 0.012 + h), a, b, 0.012)
    low, high = np.array(rect(-0.10, -0.11, 0.10, 0.09)), np.array(rect(-0.15, -0.15, 0.15, 0.15))
    for i in range(4):
        j = (i + 1) % 4
        s.add([up(*low[i], 0.012), up(*low[j], 0.012), up(*high[j], 0.17), up(*high[i], 0.17)], "sw_black")
    # Bellows
    folds = 5
    profile = [(0.0, 0.165)]
    for i in range(folds):
        z = 0.165 + 0.024 * i
        profile += [(0.030, z + 0.002), (0.0, z + 0.012), (0.030, z + 0.022)]
    o = rounded(rect(-0.215, -0.215, 0.215, 0.215), 0.05, 2)
    rows = [inset(o, d) for d, _ in profile]
    s.grid(np.array([[up(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(o))]), "sw_soft", closed_u=True)
    s.box((-0.205, -0.215, 0.285), (0.205, 0.205, 0.325), "sw_black", 0.012)
    for a, b in ((-1, -0.10), (1, 0.02)):
        # Handles for height and place
        s.tube([(a * 0.19, b, 0.30), (a * 0.25, b, 0.30), (a * 0.265, b - 0.02, 0.295), (a * 0.265, b - 0.10, 0.285)], 0.007, "sw_black", 8)
    cushion = rounded([(-0.245, -0.26), (0.245, -0.26), (0.240, 0.22), (-0.240, 0.22)], [0.11, 0.11, 0.05, 0.05], 5)
    # The sides of the cushion are higher than its middle.
    dish = lambda a, b, h: V(a, b, 0.325 + h + (0.020 * smooth(0.08, 0.22, abs(a)) - 0.012 * smooth(-0.15, -0.27, b)) * smooth(0.05, 0.12, h))
    pillow(s, dish, cushion, soft(0.125))
    lean = unit(V(0, 0.17, 1))
    side = np.cross(V(1, 0, 0), lean)
    o = V(0, 0.285, 0.41)
    back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b + side * (h + (0.022 * smooth(0.09, 0.21, abs(a)) + 0.014 * smooth(0.30, 0.05, b)) * smooth(0.05, 0.10, h))
    spine = rounded([(-0.215, 0.0), (0.215, 0.0), (0.245, 0.34), (0.185, 0.60), (-0.185, 0.60), (-0.245, 0.34)], [0.06, 0.06, 0.12, 0.09, 0.09, 0.12], 3)
    pillow(s, back, spine, soft(0.110))
    # Its back is a shell.
    shell_back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b - side * h
    pillow(s, shell_back, inset(spine, 0.012), [(1.0, -0.02), (1.0, 0.008), (0.96, 0.022), (0.85, 0.030), (0.4, 0.034)], "sw_black")
    head = rounded(rect(-0.140, 0.0, 0.140, 0.225), 0.075, 5)
    top = o + lean * 0.612 - side * 0.004
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b + side * h, head, soft(0.085, 0.72))
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b - side * h, head, [(0.90, 0.0), (0.99, 0.006), (0.96, 0.016), (0.80, 0.024), (0.4, 0.026)])
    for a in (-0.06, 0.06):
        s.cyl(o + V(a, 0, 0) + lean * 0.56 + side * 0.035, o + V(a, 0, 0) + lean * 0.66 + side * 0.035, 0.007, "sw_steel", 8, caps=False)
    for a in (-1, 1):
        arm = rounded(rect(-0.043, -0.18, 0.043, 0.18), 0.036, 4)
        pillow(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 + h), arm, [(0.90, 0.0), (0.99, 0.006), (1.0, 0.030), (0.97, 0.052), (0.88, 0.064), (0.5, 0.068)])
        flat(s, lambda p, q, h, a=a: V(a * 0.292 + p, 0.035 + q, 0.585 - h), inset(arm, 0.003), 0.0, "sw_black")
        s.tube([(a * 0.225, 0.30, 0.52), (a * 0.275, 0.27, 0.53), (a * 0.290, 0.21, 0.56), (a * 0.292, 0.16, 0.583)], 0.013, "sw_black", 8)
        s.lathe([(0.026, 0), (0.026, 0.012), (0.020, 0.018), (0, 0.018)], "sw_black", (a * 0.245, 0.275, 0.52), (a, 0, 0), 12, 40)
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


# ---- The room of the class 218

def inside_wall(s, d=0.0):
    """The lining of one side, s = 1 for the left one. `h` is how far into the room."""
    return lambda y, z, h=0.0: V(s * (side_x(y, z) - IN - d - h), y, z)


def openings(s):
    """Window and door of one side of this cab, in its own places."""
    if s > 0:
        return rounded(body.CAB_WINDOW, [0.07, 0.09, 0.09, 0.10, 0.06], 5), rect(*DOOR, 0.02, 2)
    return [(-y, z) for y, z in rounded(body.CAB_WINDOW_R, [0.09, 0.10, 0.10, 0.09], 5)[::-1]], None


def lining(m):
    """Seen from inside, the outer skin has no back."""
    inner = offset(front, -IN)
    zs = list(np.linspace(2.45, EAVES, 12))
    right = [(corner(z)[0] - 0.01, z) for z in zs]
    panes = [inset(p, 0.016) for p in body.panes()]
    extra = [(s * x, z) for z in zs[1:-1] for s in (-1, 1) for x in (0.02, 0.5, 0.8, 1.0, 1.1, 1.2, 1.28) if x < corner(z)[0] - 0.04 and not any(inside((s * x, z), p) or distance((s * x, z), p) < 0.03 for p in panes)]
    m.surface(inner, [(-x, z) for x, z in right[::-1]] + right, "lining", holes=panes, step=(0.25, 0.2), flip=True, extra=extra)
    for p in panes:
        m.rim(offset(front, -0.008), p, "sw_soft", IN + 0.004)
    for s in (-1, 1):
        wall = inside_wall(s)
        win, door = openings(s)
        hole = inset(win, 0.014)
        low = [(corner(z)[1] + 0.045, z) for z in (EAVES, 3.4, 3.2, 3.0, 2.85, 2.7, 2.6, 2.45)]
        line = [(-7.25, FLOOR), (BACK, FLOOR), (BACK, EAVES), *low, (-7.25, 2.45)]
        pts, tris = triangulate(line, [hole] + ([door] if door else []), (0.45, 0.20), [(y, z) for y in (-7.15, -7.0, -6.8) for z in (2.55, 2.75)])
        for t in tris:
            q = np.array([wall(*pts[i]) for i in t])
            m.add(q if newell(q)[0] * s < 0 else q[::-1], "lining")
        # The depth of the window, its rubber, and the bar below it
        c = np.mean(hole, 0)
        for a, b in zip(hole, hole[1:] + hole[:1]):
            q = np.array([wall(*a), wall(*b), wall(*b, -IN + 0.008), wall(*a, -IN + 0.008)])
            m.add(q if newell(q) @ (wall(*c) - q.mean(0)) > 0 else q[::-1], "sw_soft")
        band(m, wall, inset(hole, -0.030), [(0, 0), (0.003, 0.012), (0.014, 0.018), (0.030, 0.012), (0.036, -0.01)], "sw_soft")
        y0, y1 = min(p[0] for p in win), max(p[0] for p in win)
        rail(m, wall(y0 + 0.10, 2.875), wall(y1 - 0.02, 2.875), (-s, 0, 0), 0.0125, "sw_green", 0.050)
        for y in ((-6.66,) if s > 0 else (-6.000, -6.600)):
            m.tube([wall(y, 2.97, -IN + 0.012), wall(y, 3.23, -IN + 0.012), wall(y, 3.49, -IN + 0.012)], 0.013, "sw_silver", 6)
        # A holed sheet beside the desk, as in the photo
        o = rect(-7.00, 2.56, -6.24, 2.84, 0.01, 2)
        pts, tris = triangulate(o, (), (0.2, 0.2))
        for t in tris:
            q = np.array([wall(*pts[i], 0.004) for i in t])
            m.add(q if newell(q)[0] * s < 0 else q[::-1], "perforated")
        for p in ((-5.25, 2.1), (-5.25, 3.3), (-6.18, 2.1), (-6.18, 3.3)):
            screw(m, wall, *p)
        if door:
            way_out(m, wall, door)
    m.add([V(-side_x(-7.25, 1.9), -7.25, FLOOR), V(side_x(-7.25, 1.9), -7.25, FLOOR), V(SIDE - 0.02, -CAB, FLOOR), V(SIDE - 0.02, BACK, FLOOR), V(-SIDE + 0.02, BACK, FLOOR), V(-SIDE + 0.02, -CAB, FLOOR)], "floor")


def way_out(m, wall, line):
    """The door on the left, which leads outside from the cab. It begins below the floor."""
    (y0, _), (y1, z1) = np.min(line, 0), np.max(line, 0)
    z0 = FLOOR + 0.02
    at = lambda y, z, d=0.0: wall(y, z, d - 0.030)
    pts, tris = triangulate(rect(y0, FLOOR, y1, z1), (), (0.5, 0.15))
    for t in tris:
        q = np.array([at(*pts[i]) for i in t])
        m.add(q if newell(q)[0] < 0 else q[::-1], "lining")
    band(m, wall, dense_rect(y0, z0, y1, z1), [(-0.013, 0.0), (-0.010, 0.006), (-0.002, 0.009), (0.007, 0.006), (0.011, -0.030)], "sw_soft")
    handle(m, at, y0 + 0.060, 2.55)
    for z in (2.05, 3.05):
        leaf(m, wall, rect(y1 + 0.018, z - 0.060, y1 + 0.060, z + 0.060, 0.006, 2), 0.008, "sw_silver", 0.003)
        m.cyl(wall(y1 + 0.010, z - 0.050, 0.014), wall(y1 + 0.010, z + 0.050, 0.014), 0.011, "sw_silver", 10)
    for y in (y0 - 0.060,):
        rail(m, wall(y, 2.05), wall(y, 2.70), (-1, 0, 0), 0.0125, "sw_steel", 0.050)
    floor = lambda y, x, d=0.0: V(x, y, FLOOR + d)
    x = SIDE - IN
    q = np.array([floor(y0, x - 0.12, 0.003), floor(y1, x - 0.12, 0.003), floor(y1, x + 0.02, 0.003), floor(y0, x + 0.02, 0.003)])
    m.add(q if newell(q)[2] > 0 else q[::-1], "chequer")


def dense_rect(y0, z0, y1, z1):
    zs = np.linspace(z0, z1, 8)
    return [(y0, z) for z in zs[::-1]] + [(y1, z) for z in zs]


def ceiling(m):
    """Vaulted like the roof, 7 cm below it."""
    ts = np.linspace(-1, 1, 15)
    d0 = -corner(EAVES)[1]
    ds = [0.05, 0.10, 0.18, 0.30, 0.5, 0.8, 1.2, d0 + BACK]
    P = [[V(t * (corner(EAVES)[0] - 0.01), body.front_y(t * corner(EAVES)[0], EAVES) + IN - 0.02, EAVES - 0.020) for t in ts]]
    for d in ds:
        row = []
        for t in ts:
            p = roof.point(d, t)
            row.append(V(p[0] * 0.965, p[1], EAVES - 0.005 + (p[2] - EAVES) * 0.86))
        P.append(row)
    m.grid(np.array(P).transpose(1, 0, 2), "lining", flip=True)
    # Strips over the joints of the lining
    for s in (-1, 1):
        m.tube([V(s * (corner(z)[0] - 0.035), corner(z)[1] + 0.045, z) for z in np.linspace(2.60, EAVES, 9)], 0.032, "lining", 8)
        m.tube([inside_wall(s)(y, EAVES - 0.01, -0.01) for y in np.linspace(corner(EAVES)[1] + 0.045, BACK, 10)], 0.030, "lining", 8)
    m.tube([offset(front, -IN)(x, EAVES - 0.01) for x in np.linspace(-corner(EAVES)[0] + 0.03, corner(EAVES)[0] - 0.03, 13)], 0.030, "lining", 8)
    # A lamp over the middle, and one for reading over the driver
    for x, y, r in ((0.0, -6.0, 0.10), (-0.62, -6.55, 0.045)):
        z = EAVES - 0.005 + (roof.height(x, y) - EAVES) * 0.86 - 0.004
        m.lathe([(r, 0), (r, 0.020), (r * 0.9, 0.032), (r * 0.6, 0.042), (0, 0.046)], "sw_white", (x, y, z), (0, 0, -1), 20, 50)
    # Sun blinds, rolled up over the windscreens
    for s in (-1, 1):
        y = body.front_y(s * 0.5, 3.52) + 0.115
        m.cyl((s * 0.10, y, 3.52), (s * 0.88, y + 0.02, 3.52), 0.022, "blind", 12)
        m.box((s * 0.12, y + 0.012, 3.46), (s * 0.86, y + 0.020, 3.515), "blind")


def rear(k):
    m = k.base
    at = lambda x, z, d=0.0: V(x, BACK - d, z)
    ts = np.linspace(1, -1, 15)
    d0 = -corner(EAVES)[1] + BACK
    top = [(p[0] * 0.98, EAVES - 0.005 + (p[2] - EAVES) * 0.94) for p in (roof.point(d0, t) for t in ts)]
    flat(m, at, [(-SIDE + 0.03, FLOOR), (SIDE - 0.03, FLOOR), (SIDE - 0.03, BELT)] + top + [(-SIDE + 0.03, BELT)], 0.0, "lining")
    # The door to the gangway beside the engine, with a small window
    door = rounded(rect(0.52, FLOOR + 0.03, 1.10, 3.52), 0.06, 4)
    band(m, at, inset(door, -0.018), [(0, 0), (0.002, 0.008), (0.010, 0.012), (0.018, 0.008), (0.022, 0.001)], "sw_soft")
    leaf(m, at, inset(door, 0.003), 0.018, "lining", 0.005)
    pane = rounded(rect(0.66, 2.98, 0.96, 3.36), 0.05, 4)
    band(m, lambda a, b, h=0.0: at(a, b, h + 0.018), pane, [(0, 0), (0.002, 0.006), (0.012, 0.008), (0.020, 0.001)], "sw_soft")
    flat(m, lambda a, b, h=0.0: at(a, b, h + 0.018), inset(pane, 0.018), 0.001, "sw_dark")
    m.cyl(at(0.585, 2.62, 0.018), at(0.585, 2.62, 0.065), 0.011, "sw_steel", 12)
    m.tube([at(0.585, 2.62, 0.060), at(0.64, 2.62, 0.066), at(0.70, 2.615, 0.062)], 0.011, "sw_steel", 10)
    # Cupboards behind the driver, one of them with the fuses
    cupboard(m, at, -1.42, -0.84, FLOOR + 0.08, 2.72)
    cupboard(m, at, -0.80, -0.22, FLOOR + 0.08, 2.72)
    cupboard(m, at, -1.38, -0.84, 2.78, 3.50, slots=(3.20, 3.42), columns=2)
    cupboard(m, at, -0.18, 0.44, FLOOR + 0.08, 2.30)
    fuses(k, at)
    extinguisher(m, 1.30, BACK - 0.10)
    for x in (0.02, 0.24):
        m.lathe([(0.016, 0), (0.015, 0.004), (0.007, 0.006)], "sw_steel", at(x, 3.25, 0.0), (0, -1, 0), 10)
        m.tube([at(x, 3.25, 0.002), at(x, 3.245, 0.03), at(x, 3.25, 0.046), at(x, 3.275, 0.054)], [0.006, 0.006, 0.006, 0.007], "sw_steel", 6)


def fuses(k, at):
    """A black panel with rows of fuses, and the switches that cut out the safety systems. An estimate."""
    g = k.sheet.region(2170, 1290, 0, 0, 0.56, 0.44)
    f0 = cab.Frame(at(-0.79, 2.90, 0.0), (1, 0, 0), (0, 0, 1), g)
    f0.right, f0.up, f0.out = V(1, 0, 0), V(0, 0, 1), V(0, -1, 0)
    k.slab(k.base, f0, rect(0, 0, 0.56, 0.44, 0.008, 2), 0.0, 0.010, "black", layer=0)
    f = cab.Frame(f0(0, 0, 0.010), (1, 0, 0), (0, 0, 1), g)
    for r in range(3):
        for i in range(11):
            u, v = 0.05 + i * 0.046, 0.385 - r * 0.085
            k.base.box(f(u - 0.011, v - 0.026, 0), f(u + 0.011, v + 0.026, 0.020), "sw_black")
            k.base.box(f(u - 0.005, v - 0.004, 0.020), f(u + 0.005, v + 0.016, 0.032), "sw_soft")
            g.text(f"F{r * 11 + i + 1}", u, v - 0.040, 0.0085)
    for i, (name, sign) in enumerate((("pzb", "PZB"), ("sifa", "Sifa"))):
        u = 0.12 + 0.16 * i
        cab.knob(k, f, u, 0.085, f"switch_{name}", 0.020)
        g.text(sign, u, 0.040, 0.014)
        g.text("0", u - 0.034, 0.080, 0.010)
        g.text("1", u, 0.113, 0.010)
    for name, u, c in (("on", 0.42, "green"), ("off", 0.48, "red")):
        cab.button(k, f, u, 0.085, f"button_battery_{name}", c)
    g.text("Batterie", 0.45, 0.040, 0.013)


def keep_inside(m, gap=0.014):
    """Moves what would stick out through the skin of the vehicle back behind it."""
    for i, (p, *rest) in enumerate(m.faces):
        q = p.copy()
        for a in q:
            z = min(max(a[2], SOLE), EAVES)
            cx, cy = corner(z)
            if abs(a[0]) < cx:
                a[1] = max(a[1], body.front_y(a[0], z) + gap)
            elif a[1] < cy:
                a[0], a[1] = math.copysign(cx - gap, a[0]), max(a[1], cy + gap)
            else:
                a[0] = math.copysign(min(abs(a[0]), side_x(a[1], z) - gap), a[0])
        if not np.array_equal(p, q):
            if np.abs(p - q).max() > 0.25:
                raise ValueError(f"Part of the cab in {rest[1]} is far outside, at {p.mean(0).round(2)}")
            m.faces[i] = (q, *rest)


def build(k):
    lining(k.base)
    ceiling(k.base)
    rear(k)
    seat(k.base, EYE[0], EYE[1] + 0.23)
    seat(k.base, 0.72, EYE[1] + 0.20, 4)
