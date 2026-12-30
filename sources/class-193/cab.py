"""The cab. Its layout and signs are from the photos in "Siemens Vectron driving cab" on Wikimedia Commons, its sizes estimated from them
with the displays (10.4 inches) for the scale. No names of makers, and no signs in any language: the signs are pictures, as in the real one.

u is to the right of the driver (-x), v forwards (-y). What moves is a part of its own with its pivot as origin.
"""
import math
import numpy as np
from mathutils import Matrix
import body
from body import CHEEK, LAMP_BOX, MASK, S_END, SECTION, SIDE_LINE, both, offset, panes, upper
from measures import *
from shapes import *
from sheet import COLOURS, SCALE, WHITE, Sheet

FLOOR, BACK, CEILING = 1.62, -6.02, 3.66
DESK, TOP = 2.44, 2.725  # height of the desk and of the panels behind it
EYE = -0.62, -7.47, 2.88
WALL, LIGHT, BLUE, HOOD, GROUND, KICK = (0.74, 0.71, 0.63), (0.36, 0.37, 0.38), (0.012, 0.115, 0.36), (0.50, 0.51, 0.51), (0.10, 0.12, 0.14), (0.03, 0.03, 0.032)
IN = 0.045  # the lining inside the skin
BEHIND = BACK + 0.06  # ceiling and walls go on behind the rear wall, or the sun would shine through the joint

# Where the panels stand on the desk, from the left to the right of the driver
L, C, R1, R0 = (-0.31, 8.05), (0.31, 8.53), (0.93, 8.50), (1.335, 8.26)
EDGE = [(1.375, 7.74), (1.12, 7.95), (0.80, 8.08), (0.45, 8.04), (0.14, 7.86), (-0.07, 7.675), (-0.165, 7.655), (-0.25, 7.71), (-0.42, 7.92), (-0.56, 7.99), (-0.80, 8.0), (-1.375, 8.0)]


class Frame:
    """A flat place: `right` and `up` as the driver sees it, and out of it towards the driver."""

    def __init__(self, origin, right, up, view=None):
        self.o, self.right = V(*origin), unit(V(*right))
        self.up = unit(V(*up) - self.right * (V(*up) @ self.right))
        self.out, self.view = np.cross(self.right, self.up), view

    def __call__(self, u, v, h=0.0):
        return self.o + self.right * u + self.up * v + self.out * h

    def pivot(self, u, v, h=0.0):
        """For parts on an upright panel: X to the right, Y into the panel, Z up."""
        return self._matrix(self.right, -self.out, self.up, self(u, v, h))

    def stand(self, u, v, h=0.0, angle=0.0):
        """For parts that stand on it: Z out of it, X to the left, so that turning around X pushes the top away from the driver."""
        a = math.radians(angle)
        right = self.right * math.cos(a) + self.up * math.sin(a)
        return self._matrix(-right, np.cross(self.out, -right), self.out, self(u, v, h))

    @staticmethod
    def _matrix(x, y, z, o):
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o
        return Matrix(m.tolist())


class Kit:
    """What does not move, what does, and the picture for the panels."""

    def __init__(self):
        self.base, self.parts, self.sheet = Mesh(), [], Sheet()

    def part(self, name, matrix):
        m = Mesh()
        self.parts.append((name, m, matrix))
        return m

    def plate(self, m, f, outline, h, holes=()):
        """A flat piece at height h that shows what is drawn at its place."""
        pts, tris = triangulate(outline, holes)
        for t in tris:
            q = [pts[i] for i in t]
            m.add([f(a, b, h) for a, b in q], "cab_panel", uv=[f.view.uv(a, b) for a, b in q])

    def slab(self, m, f, outline, h0, h1, side="bezel", hole=None):
        """The same with edges down to h0, and maybe a hole for a screen."""
        outline = ccw(outline)
        self.plate(m, f, outline, h1, [hole] if hole else [])
        for a, b in zip(hole or [], (hole or [])[1:] + (hole or [])[:1]):
            m.add([f(*b, h0), f(*a, h0), f(*a, h1), f(*b, h1)], "sw_soft")
        for a, b in zip(outline, outline[1:] + outline[:1]):
            m.add([f(*a, h0), f(*b, h0), f(*b, h1), f(*a, h1)], "sw_" + side)

    def finish(self):
        """Plain colours become places in the picture, and parts move to their pivots."""
        def done(m, matrix=None):
            out = Mesh()
            for p, n, mat, isl, tint, uv in m.faces:
                if mat.startswith("sw_"):
                    uv, mat = [self.sheet.swatch(mat[3:])] * len(p), "cab_panel"
                out.faces.append((p, n, mat, isl, tint, uv))
            return Mesh().extend(out, matrix.inverted()) if matrix else out
        return done(self.base), [(name, done(m, matrix), matrix) for name, m, matrix in self.parts]


# ---- Small things


def button(k, f, u, v, name=None, colour="white", draw=None, r=0.0115, lamp=None):
    """A round button in a light ring. What is drawn on it is drawn at its place in the picture."""
    k.base.lathe([(r + 0.0062, 0), (r + 0.0052, 0.004), (r + 0.001, 0.0045), (r + 0.001, 0.001)], "sw_ring", f(u, v), f.out, 18, 30)
    f.view.disc(u, v, r + 0.001, COLOURS[colour])
    if draw:
        draw(f.view.at(u, v))
    m = k.part(name, f.stand(u, v)) if name else k.base
    k.slab(m, f, circle(u, v, r, 14), 0.0, 0.0065, colour)
    if lamp:
        # A shining ring around it
        k.part(lamp, f.stand(u, v)).lathe([(r + 0.0044, 0.0044), (r + 0.0036, 0.0054), (r + 0.0012, 0.0054), (r + 0.0010, 0.003)], "sw_white", f(u, v), f.out, 18, 60)



def toggle(k, f, u, v, name=None, shape="bar", angle=0.0, colour="black", tilt=0.0):
    """A small lever in a light ring."""
    k.base.lathe([(0.0178, 0), (0.0168, 0.004), (0.0125, 0.0045), (0.0118, 0.002), (0.0, 0.002)], "sw_ring", f(u, v), f.out, 18, 30)
    k.base.lathe([(0.0118, 0.0025), (0.006, 0.009), (0.0, 0.009)], "sw_soft", f(u, v), f.out, 12, 40)
    pivot = f.stand(u, v, 0.0, angle)
    m = k.part(name, pivot) if name else Mesh()
    o, x, y, z = f(u, v), *[np.array(pivot.col[i][:3]) for i in range(3)]
    at = lambda a, b, c: o + x * a + y * b + z * c
    if shape == "bar":
        m.cyl(at(0, 0, 0.004), at(0, 0, 0.030), 0.0045, "sw_black", 8, caps=False)
        block(m, at, (-0.0085, -0.0045, 0.028), (0.0085, 0.0045, 0.046), "sw_black")
    elif shape == "ball":
        m.cyl(at(0, 0, 0.004), at(0, 0, 0.034), 0.0040, "sw_black", 8, caps=False)
        ball(m, at(0, 0, 0.042), 0.0115, z, "sw_" + colour)
    else:
        # A knob to turn
        m.lathe([(0.0112, 0.002), (0.0104, 0.012), (0.0, 0.012)], "sw_black", o, z, 14, 30)
        block(m, at, (-0.0022, -0.0105, 0.012), (0.0022, 0.0105, 0.020), "sw_black")
        block(m, at, (-0.0008, -0.0100, 0.0201), (0.0008, -0.002, 0.0204), "sw_white")
    if not name:
        k.base.extend(m)


def block(m, at, a, b, mat):
    t = Mesh()
    t.box(a, b, mat)
    for p, _, ma, isl, tint, uv in t.faces:
        q = np.array([at(*c) for c in p])
        m.add(q if newell(q) @ (q.mean(0) - at(*((np.array(a) + b) / 2))) > 0 else q[::-1], ma, tint=tint)


def ball(m, c, r, axis, mat, n=10):
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    m.lathe([(r * math.cos(t), r * math.sin(t)) for t in a], mat, c, axis, n, 80)


def lever(k, f, u, v, name, reach=0.120, top="silver", w=0.034, l=0.084):
    """A large lever: a disc that turns in a slot, with the stick on it."""
    outline = rect(u - w, v - l, u + w, v + l, 0.010, 3)
    g = f.view
    g.fill(outline, (0.11, 0.113, 0.116))
    g.box(u, v, 0.030, l * 1.62, (0.012, 0.012, 0.012))
    for a in (-1, 1):
        for b in (-1, 1):
            g.disc(u + a * (w - 0.008), v + b * (l - 0.009), 0.0028, (0.03, 0.03, 0.03))
    k.slab(k.base, f, outline, 0.0, 0.008, "bezel")
    m = k.part(name, f.stand(u, v, -0.012))
    o, x, y, z = f(u, v, -0.012), -f.right, -f.up, f.out
    at = lambda a, b, c: o + x * a + y * b + z * c
    r = 0.062
    arc = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(math.radians(-12), math.radians(192), 24)]
    for s in (-1, 1):
        p = [at(s * 0.0115, a, b) for a, b in arc]
        for i in range(1, len(p) - 1):
            q = [p[0], p[i], p[i + 1]]
            m.add(q if newell(np.array(q)) @ x * s > 0 else q[::-1], "sw_black")
    for a, b in zip(arc, arc[1:]):
        q = [at(-0.0115, *a), at(0.0115, *a), at(0.0115, *b), at(-0.0115, *b)]
        n = [y * c[0] / r + z * c[1] / r for c in (a, a, b, b)]
        if newell(np.array(q)) @ n[0] < 0:
            q, n = q[::-1], n[::-1]
        m.add(q, "sw_black", n)
    block(m, at, (-0.0117, -0.0009, 0.034), (0.0117, 0.0009, 0.0627), "sw_white")
    m.cyl(at(0, 0, 0.058), at(0, 0, reach), 0.0072, "sw_black", 10, caps=False)
    m.lathe([(0.0075, reach - 0.012), (0.0125, reach - 0.004), (0.0165, reach + 0.026), (0.0160, reach + 0.032), (0.0140, reach + 0.035)], "sw_soft", o, z, 14, 50)
    m.lathe([(0.0140, reach + 0.035), (0.0120, reach + 0.0365), (0, reach + 0.037)], "sw_" + top, o, z, 14, 50)


def screws(f, outline, d=0.016, every=0.24):
    p = inset(outline, d)
    for a, b in zip(p, p[1:] + p[:1]):
        n = max(1, round(math.dist(a, b) / every))
        for i in range(n):
            f.view.screw(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)


# ---- Displays

KEY = 0.0165


def display(k, f, u, v, id, keys=(), width=0.285, sides=True):
    """A screen of 10.4 inches with keys around it. `keys` do something and are parts of their own."""
    g, w, h = f.view.at(u, v), width / 2, 0.1115
    grey = (0.190, 0.195, 0.200)
    outline = rect(u - w, v - h, u + w, v + h, 0.006, 2)
    f.view.fill(outline, grey)
    # The screens lie deeper than their frames: far from the origin of the world the game cannot tell tenths of a millimetre apart.
    k.slab(k.base, f, outline, 0.0, 0.011, "bezel", rect(u - 0.106, v - 0.0795, u + 0.106, v + 0.0795))
    g.box(0, 0, 0.2200, 0.1665, (0.03, 0.03, 0.032))
    all_keys = {}

    def key(name, x, y, draw, tall=KEY):
        g.box(x, y, KEY, tall, (0.150, 0.155, 0.160))
        g.box(x, y, KEY, tall, WHITE, 0.0008)
        draw(g.at(x, y))
        all_keys[name] = x, y, tall

    label = lambda s, z=0.0068: lambda q: q.text(s, -0.0062, 0.0008, z, align=0)
    tops = [("power", lambda q: (q.ring(0, 0, 0.0035, 0.0008, start=-240, end=60), q.stroke([(0, 0.001), (0, 0.0048)], 0.0008))),
            ("flag", lambda q: (q.stroke([(-0.003, -0.005), (-0.003, 0.004)], 0.0008), q.stroke([(-0.003, 0.004), (0.004, 0.003), (0.002, 0.0015), (0.004, 0), (-0.003, 0)], 0.0008))),
            ("info", lambda q: q.text("i", 0, -0.0035, 0.011)),
            ("page", lambda q: (q.box(0, 0, 0.007, 0.0095, WHITE, 0.0008), [q.stroke([(-0.002, y), (0.002, y)], 0.0006) for y in (-0.0025, -0.0008, 0.0009, 0.0026)])),
            ("tool", lambda q: (q.stroke([(-0.004, -0.004), (0.002, 0.002)], 0.0020), q.ring(0.003, 0.003, 0.0022, 0.0012, start=90, end=360))),
            ("empty_1", lambda q: None), ("empty_2", lambda q: None),
            ("bright", lambda q: (q.disc(0, 0, 0.0018), [q.at(0, 0, a).stroke([(0.003, 0), (0.0048, 0)], 0.0007) for a in range(0, 360, 45)])),
            ("contrast", lambda q: (q.ring(0, 0, 0.0035, 0.0008), q.fill([(0.0035 * math.cos(a), 0.0035 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 12)]))),
            ("swap", lambda q: (q.arrow(-0.002, 0, 180, 0.008), q.arrow(0.002, 0, 0, 0.008)))]
    for i, (name, draw) in enumerate(tops):
        key(name, -0.0965 + 0.0220 * i, 0.0965, draw)
    for i in range(10):
        key(str((i + 1) % 10), -0.0965 + 0.0220 * i, -0.0975, label(str((i + 1) % 10)))
    if sides:
        for i in range(6):
            key(f"f{i + 1}", -0.1245, 0.0580 - 0.0225 * i, label(f"F{i + 1}", 0.0060))
    tri = lambda a: lambda q: q.at(0, 0, a).fill([(0.003, 0), (-0.002, 0.0028), (-0.002, -0.0028)])
    for i, (name, draw) in enumerate((("c", label("C")), ("left", tri(180)), ("right", tri(0)), ("up", tri(90)), ("down", tri(-90)))):
        key(name, 0.1245, 0.0580 - 0.0225 * i, draw)
    key("e", 0.1245, -0.0600, lambda q: (q.text("E", -0.0062, 0.0055, 0.0068, align=0), q.stroke([(0.004, 0.003), (0.004, -0.004), (0, -0.004)], 0.0009), q.at(-0.002, -0.004, 180).fill([(0.003, 0), (-0.001, 0.002), (-0.001, -0.002)])), 0.0290)
    g.disc(-0.1245, 0.0905, 0.0015, (0.9, 0.45, 0.05))
    for x in (-1, 1):
        for y in (-1, 1):
            g.disc(x * (w - 0.006), y * (h - 0.006), 0.0022, (0.05, 0.05, 0.05))
    for name in keys:
        x, y, tall = all_keys[name]
        k.slab(k.part(f"{id}_key_{name}", f.pivot(u + x, v + y, 0.011)), f, rect(u + x - KEY / 2, v + y - tall / 2, u + x + KEY / 2, v + y + tall / 2), 0.011, 0.0128, "bezel")
    screen(k, f, u, v, 0.2120, 0.1590, f"screen_{id}", 0.0075)


def screen(k, f, u, v, w, h, name, up):
    m = k.part(name, f.pivot(u, v, up))
    m.add([f(u - w / 2, v - h / 2, up), f(u + w / 2, v - h / 2, up), f(u + w / 2, v + h / 2, up), f(u - w / 2, v + h / 2, up)], "screen", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def radio(k, f, u, v):
    g, w, h = f.view.at(u, v), 0.132, 0.066
    outline = rect(u - w, v - h, u + w, v + h, 0.006, 2)
    f.view.fill(outline, (0.19, 0.195, 0.20))
    k.slab(k.base, f, outline, 0.0, 0.011, "bezel", rect(u - 0.082, v - 0.0345, u + 0.088, v + 0.0505))
    for i in range(10):
        q = g.at(-0.083 + 0.0166 * i, -0.0515)
        q.box(0, 0, 0.0125, 0.0125, WHITE, 0.0007)
        q.text(str((i + 1) % 10), 0, -0.0028, 0.0075)
    for i, s in enumerate(("R", "<", ">", "E")):
        q = g.at(0.114, 0.046 - 0.0166 * i)
        q.box(0, 0, 0.0125, 0.0125, WHITE, 0.0007)
        q.text(s, 0, -0.0028, 0.0075)
    for i in range(4):
        for j in range(2):
            q = g.at(-0.121 + 0.0150 * j, 0.012 - 0.0160 * i)
            q.box(0, 0, 0.0115, 0.0115, WHITE, 0.0007)
            q.text(f"{'NF'[j]}{i + 1}", 0, -0.0018, 0.0050)
    g.disc(-0.116, 0.047, 0.0070, (0.55, 0.05, 0.05))
    screen(k, f, u + 0.003, v + 0.008, 0.170, 0.085, "screen_radio", 0.0075)


# ---- Signs beside the controls


def wheel(q, s=1.0):
    q.ring(0, 0, 0.0040 * s, 0.0008)
    q.ring(0, 0, 0.0016 * s, 0.0007)
    q.stroke([(-0.0065 * s, -0.0058 * s), (0.0065 * s, -0.0058 * s)], 0.0008)


def brake(q, away, s=1.0):
    """A wheel with blocks that go to it or away from it."""
    wheel(q, s)
    for a in (-1, 1):
        q.arrow(a * 0.0092 * s, 0, 0 if (a > 0) == away else 180, 0.0075 * s, 0.0009, head=0.003)


def signal(q):
    q.stroke([(x, y) for x, y in rect(-0.0075, -0.0032, 0.0075, 0.0032, 0.003, 3)], 0.0008, closed=True)
    for x in (-0.0045, 0, 0.0045):
        q.ring(x, 0, 0.0014, 0.0006)


def lamp_sign(q, rays=3, low=False):
    q.stroke([(0, -0.0035), (0, 0.0035), (0.003, 0.0025), (0.0042, 0), (0.003, -0.0025), (0, -0.0035)], 0.0008)
    for i in range(rays):
        y = (i - (rays - 1) / 2) * 0.0024
        q.stroke([(-0.0015, y), (-0.0062, y - (0.0015 if low else 0))], 0.0007)


def pantograph(q, struck=False):
    q.stroke([(-0.004, -0.005), (0.004, -0.001), (-0.002, 0.004)], 0.0009)
    q.stroke([(-0.006, 0.0046), (0.003, 0.0046)], 0.0010)
    if struck:
        q.stroke([(-0.006, -0.005), (0.006, 0.006)], 0.0008)


def horn(q, high):
    q.box(-0.004, 0, 0.0055, 0.0045, WHITE, 0.0008)
    q.stroke([(-0.001, 0.0015), (0.005, 0.0038), (0.005, -0.0038), (-0.001, -0.0015)], 0.0008)
    q.text("1" if high else "2", 0.0085, -0.0025, 0.0065)


def doors(q):
    for a in (-1, 1):
        q.box(a * 0.0028, 0, 0.0048, 0.0085, WHITE, 0.0008)
        q.box(a * 0.0028, 0.0018, 0.0020, 0.0022, WHITE, 0.0005)
        q.arrow(a * 0.0095, 0, 0 if a > 0 else 180, 0.006, 0.0008, head=0.0028)


def big_arrow(q, angle):
    q = q.at(0, 0, angle)
    q.stroke([(-0.0055, 0.0018), (0.0005, 0.0018), (0.0005, 0.0045), (0.0060, 0), (0.0005, -0.0045), (0.0005, -0.0018), (-0.0055, -0.0018)], 0.0008, (0.15, 0.15, 0.15), closed=True)


INK = (0.15, 0.15, 0.15)


# ---- The desk


def back_panels(k):
    """The three panels with the displays: blue frames, black plates."""
    line = np.array([L, C, R1, R0])
    lean = 0.125
    away = []
    for a, b in zip(line, line[1:]):
        d = unit(b - a)
        away.append(np.array([-d[1], d[0]]))
    top = [line[0] + away[0] * lean]
    for i in (1, 2):
        s = away[i - 1] + away[i]
        top.append(line[i] + s * lean / (1 + away[i - 1] @ away[i]))
    top.append(line[3] + away[2] * lean)
    z0 = DESK
    frames = []
    x = 4
    for i in range(3):
        a, b, c, d = V(-line[i][0], -line[i][1], z0), V(-line[i + 1][0], -line[i + 1][1], z0), V(-top[i + 1][0], -top[i + 1][1], TOP), V(-top[i][0], -top[i][1], TOP)
        f = Frame(a, b - a, d - a)
        quad = [(float((p - a) @ f.right), float((p - a) @ f.up)) for p in (a, b, c, d)]
        k.base.add([a, b, c, d], "cab", tint=BLUE)
        lo, w, h = min(q[0] for q in quad), max(q[0] for q in quad) - min(q[0] for q in quad), quad[2][1]
        f.view = k.sheet.region(x, 4, lo, 0, w, h)
        x += math.ceil(w * SCALE) + 8
        black = inset(quad, 0.011)
        black = rounded(black, 0.006, 2)
        k.plate(k.base, f, black, 0.0035)
        screws(f, quad, 0.022)
        f.quad = quad
        frames.append(f)
    return frames, top


def left_panel(k, f):
    k.phone = f
    radio(k, f, 0.265, 0.085)
    display(k, f, 0.590, 0.152, "table", width=0.285, sides=False)
    # The handset hangs on the left end.
    g = lambda u, v, h: f(u, v, h)
    m = k.base
    for a, b, h0, h1 in (((0.030, 0.050), (0.092, 0.258), 0.0, 0.022), ((0.032, 0.190), (0.090, 0.262), 0.022, 0.056), ((0.032, 0.046), (0.090, 0.112), 0.022, 0.052)):
        block(m, lambda u, v, h: f(u, v, h), (a[0], a[1], h0), (b[0], b[1], h1), "sw_soft")
    m.tube([g(0.061, 0.068, 0.045), g(0.061, 0.11, 0.066), g(0.061, 0.16, 0.070), g(0.061, 0.21, 0.066), g(0.061, 0.25, 0.048)], [0.018, 0.018, 0.017, 0.018, 0.018], "sw_black", 8)
    coil = spline([g(0.061, 0.045, 0.030), g(0.055, 0.000, 0.050), g(0.105, -0.020, 0.090), g(0.150, 0.005, 0.090), g(0.135, 0.030, 0.050), g(0.105, 0.038, 0.004)])
    turns = 26
    p = []
    for i in range(turns * 6 + 1):
        t = i / (turns * 6)
        c, d = coil(t), unit(coil(min(t + 0.01, 1)) - coil(max(t - 0.01, 0)))
        a = unit(np.cross(d, V(0, 0, 1)))
        w = 2 * math.pi * i / 6
        p.append(c + (a * math.cos(w) + np.cross(d, a) * math.sin(w)) * 0.0075)
    m.tube(p, 0.0021, "sw_black", 4, caps=False)


def centre_panel(k, f):
    g = f.view
    display(k, f, 0.395, 0.150, "ccd", keys=("1", "3"))
    button(k, f, 0.085, 0.240, colour="red")
    button(k, f, 0.122, 0.240, colour="blue", draw=lambda q: q.text("Ü", 0, -0.0045, 0.013))
    button(k, f, 0.103, 0.137, colour="red", draw=lambda q: q.ring(0, 0, 0.004, 0.0009))
    button(k, f, 0.055, 0.079, colour="white", draw=lambda q: (q.box(0, 0, 0.005, 0.010, INK, 0.0008), q.stroke([(-0.006, -0.006), (0.006, 0.006)], 0.0008, INK)))
    button(k, f, 0.092, 0.079, colour="red")
    button(k, f, 0.585, 0.253, colour="red", draw=lambda q: q.stroke([(-0.006, -0.004), (0.006, 0.004)], 0.0012))
    # The line of lights of the train control
    outline = rect(0.147, 0.098, 0.207, 0.262, 0.003, 1)
    g.fill(outline, (0.022, 0.022, 0.024))
    f.view.stroke(inset(outline, 0.002), 0.0012, (0.16, 0.165, 0.17), closed=True)
    for i in range(3):
        g.box(0.164 + 0.013 * i, 0.112, 0.0105, 0.012, (0.72, 0.74, 0.74))
    g.text("LZB", 0.176, 0.086, 0.0075)
    k.slab(k.base, f, outline, 0, 0.012, "soft")
    toggle(k, f, 0.170, 0.062, "switch_train_control", "knob")
    g.text("0", 0.198, 0.0595, 0.0070)
    g.text("I", 0.170, 0.036, 0.0070)


def right_panel(k, f):
    g = f.view
    display(k, f, 0.182, 0.150, "tdd", keys=("1", "2", "3"))
    toggle(k, f, 0.372, 0.118, "switch_compressor", "knob")
    g.text("0", 0.349, 0.128, 0.0070)
    g.text("I", 0.395, 0.128, 0.0070)
    g.ring(0.372, 0.150, 0.0045, 0.0008)
    g.arrow(0.372, 0.158, 90, 0.008)
    button(k, f, 0.385, 0.062, "button_overcharge", draw=lambda q: (q.text("+5", 0, 0.0005, 0.0058, INK), q.text("bar", 0, -0.0052, 0.0050, INK)))


def along(edge, a, b):
    """The points of the edge between two places u."""
    i, j = [min(range(len(edge)), key=lambda n: abs(edge[n][0] - u) + (0 if edge[n][1] < 9 else 9)) for u in (a, b)]
    return edge[i:j + 1] if i <= j else edge[j:i + 1][::-1]


def desk_top(k):
    m = k.base
    curve = spline(EDGE)
    # Closer points where it bends
    edge = [tuple(curve(t)) for t in np.concatenate([np.linspace(0, 0.74, 50), np.linspace(0.76, 1, 5)])]
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    f.view = k.sheet.region(4, 540, -0.40, 7.645, 1.78, 0.885)
    whole = edge + [(-1.375, 8.46), (-0.31, 8.46), L, C, R1, R0, (1.375, 8.26)]
    pts, tris = triangulate(whole)
    for t in tris:
        m.add([f(*pts[i]) for i in t], "cab", tint=BLUE)
    # The thick round edge
    p = np.array(edge)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if n[25][1] > 0:
        n = -n
    profile = [(0.0, 0.0), (0.012, -0.004), (0.020, -0.014), (0.022, -0.030), (0.016, -0.105), (0.008, -0.118), (-0.06, -0.120)]
    m.grid(np.array([[f(*(q + w * a), h) for a, h in profile] for q, w in zip(p, n)]), "cab", tint=BLUE, flip=_faces_out(f, p, n, profile))
    inner = [tuple(q - w * 0.016) for q, w in zip(p, n)]

    def field(outline, plate=True):
        o = rounded(inset(outline, 0.010), 0.008, 2) if len(outline) < 6 else inset(outline, 0.010)
        k.plate(m, f, o, 0.003) if plate else None
        return o

    left = [L, C] + along(inner, 0.14, -0.175)
    centre = [C, R1] + along(inner, 1.05, 0.14)
    right = [R1, R0, (1.365, 8.24)] + along(inner, 1.36, 1.05)
    for o in (left, centre, right):
        field(o)
    for q in ((0.24, 8.40), (0.155, 7.93), (-0.245, 8.05), (-0.12, 7.71), (0.33, 8.46), (0.62, 8.50), (0.90, 8.46), (0.21, 7.95), (0.50, 8.08), (0.78, 8.115), (1.02, 8.03), (0.965, 8.43), (1.32, 8.22), (1.33, 7.82), (1.09, 8.02)):
        f.view.screw(*q)
    # The desk of the second person has a plain plate.
    second = [(-1.36, 8.03), (-0.60, 8.03), (-0.60, 8.40), (-1.36, 8.40)]
    for t in [triangulate(rounded(second, 0.008, 2))]:
        for i in t[1]:
            m.add([f(*t[0][j], 0.003) for j in i], "sw_black")
    return f


def _faces_out(f, p, n, profile):
    a, b = [np.array([f(*(p[i] + n[i] * q[0]), q[1]) for q in profile]) for i in (20, 21)]
    return np.cross(b[3] - a[3], a[4] - a[3]) @ (f(*(p[20] + n[20])) - f(*p[20])) < 0


def left_desk(k, f):
    """The controls stand along the panel, in a slanting row."""
    e = unit(np.array(C) - L)
    angle = math.degrees(math.atan2(e[1], e[0]))
    at = lambda s, d: tuple(np.array(L) + e * s + np.array([e[1], -e[0]]) * d)
    g = f.view
    # Emergency brake
    u, v = at(0.075, 0.275)
    k.base.lathe([(0.038, 0), (0.037, 0.010), (0.033, 0.012), (0.0, 0.012)], "sw_yellow", f(u, v), f.out, 24, 30)
    m = k.part("button_emergency", f.stand(u, v))
    m.lathe([(0.016, 0.012), (0.016, 0.026), (0.024, 0.032), (0.026, 0.042), (0.022, 0.050), (0.0, 0.054)], "sw_red", f(u, v), f.out, 20, 45)
    g.at(*at(0.140, 0.305), angle).text("SOS", 0, -0.004, 0.0100)
    # Train protection: order, free, watchful
    for s, d, name, shape, colour in ((0.205, 0.250, None, None, "red"), (0.265, 0.228, "switch_pzb_free", "bar", "black"), (0.325, 0.206, "switch_pzb_watchful", "ball", "orange")):
        u, v = at(s, d)
        if shape:
            toggle(k, f, u, v, name, shape, angle, colour)
        else:
            button(k, f, u, v, "button_pzb_order", "red", r=0.0135)
        q = g.at(*at(s + 0.018, d + 0.030), angle)
        signal(q)
        if colour == "red":
            q.arrow(0, 0.006, 90, 0.007, head=0.003)
        elif colour == "black":
            q.arrow(0, -0.0065, 180, 0.012, head=0.003)
        else:
            q.stroke([(-0.003, 0.0085), (-0.001, 0.006), (0.004, 0.012)], 0.0010)
    # Pantograph, main switch and heating of the train
    for s, name, shape in ((0.400, "switch_pantograph", "bar"), (0.462, "switch_main", "bar"), (0.524, "switch_heating", "knob")):
        u, v = at(s, 0.095)
        toggle(k, f, u, v, name, shape, angle)
    pantograph(g.at(*at(0.385, 0.062), angle))
    pantograph(g.at(*at(0.385, 0.134), angle), True)
    q = g.at(*at(0.455, 0.064), angle)
    q.stroke([(-0.007, 0), (-0.002, 0), (0.003, 0.004)], 0.0009)
    q.stroke([(0.003, 0), (0.007, 0)], 0.0009)
    q = g.at(*at(0.520, 0.065), angle)
    q.box(0, 0, 0.013, 0.006, WHITE, 0.0008)
    q.stroke([(-0.004, -0.0015), (-0.002, 0.0015), (0, -0.0015), (0.002, 0.0015), (0.004, -0.0015)], 0.0007)
    g.at(*at(0.552, 0.100), angle).text("I", 0, -0.003, 0.0065)
    g.at(*at(0.498, 0.098), angle).text("0", 0, -0.003, 0.0065)


def centre_desk(k, f):
    g = f.view
    # Speed for the automatic drive, with a scale that widens
    u, v = 0.345, 8.215
    lever(k, f, u, v, "lever_afb")
    g.stroke([(u + 0.044, v - 0.060), (u + 0.044, v + 0.066), (u + 0.066, v + 0.066)], 0.0009, closed=True)
    g.text("0", u + 0.046, v - 0.074, 0.0080)
    g.text("V", u + 0.053, v + 0.050, 0.0080)
    # Traction and electric brake
    u, v = 0.485, 8.205
    lever(k, f, u, v, "lever_power")
    g.stroke([(u + 0.044, v + 0.010), (u + 0.044, v + 0.072), (u + 0.064, v + 0.072)], 0.0009, closed=True)
    g.stroke([(u + 0.044, v - 0.010), (u + 0.044, v - 0.072), (u + 0.064, v - 0.072)], 0.0009, closed=True)
    g.text("T", u + 0.053, v + 0.058, 0.0070)
    g.text("0", u + 0.049, v - 0.003, 0.0075)
    g.text("B", u + 0.052, v - 0.067, 0.0070)
    # Doors
    for i, (name, colour, draw) in enumerate((("button_doors_left", "yellow", lambda q: q.arrow(0, 0, 180, 0.012, 0.0012, INK, 0.0045)), ("button_doors_close", "red", lambda q: q.stroke([(0, -0.005), (0, 0.005)], 0.0014, (0.2, 0, 0))),
                                              ("button_doors_right", "yellow", lambda q: q.arrow(0, 0, 0, 0.012, 0.0012, INK, 0.0045)))):
        button(k, f, 0.480 + 0.041 * i, 8.420, name, colour, draw)
    doors(g.at(0.521, 8.392))
    # Sand, release of the brake, headlamps, light in the cab
    for i, (name, shape) in enumerate((("switch_sand", "ball"), ("switch_release", "bar"), ("switch_lamps", "bar"), ("switch_light", "bar"))):
        toggle(k, f, 0.655 + 0.052 * i, 8.425, name, shape)
    q = g.at(0.655, 8.392)
    wheel(q)
    for x in (-0.0045, -0.0055, -0.0065):
        q.disc(x, -0.0045 + (x + 0.0055) * 2, 0.0006)
    brake(g.at(0.707, 8.392), True)
    for y, rays, low in ((8.440, 3, False), (8.424, 3, True), (8.408, 2, True)):
        lamp_sign(g.at(0.7335, y, scale=0.85), rays, low)
    lamp_sign(g.at(0.759, 8.393))
    q = g.at(0.811, 8.393)
    q.ring(0, 0, 0.0028, 0.0008)
    for a in range(0, 360, 60):
        q.at(0, 0, a).stroke([(0.0042, 0), (0.0066, 0)], 0.0008)
    # Two clips for paper
    for u, v in ((0.605, 8.365), (0.800, 8.335)):
        block(k.base, lambda a, b, h: f(u + a, v + b, h), (-0.016, -0.014, 0), (0.016, 0.014, 0.010), "sw_soft")
        block(k.base, lambda a, b, h: f(u + a, v + b, h), (-0.013, -0.026, 0.010), (0.013, 0.004, 0.017), "sw_black")
    # Train brake: filling, running, seven steps, emergency
    u, v = 0.935, 8.190
    lever(k, f, u, v, "lever_brake", l=0.092)
    x = u - 0.046
    g.text(">5 bar", x - 0.020, v + 0.066, 0.0068, align=1)
    g.text("5 bar", x - 0.020, v + 0.048, 0.0068, align=1)
    g.arrow(x - 0.008, v + 0.068, 90, 0.013)
    for i, s in enumerate(("1A", "1B", "2", "3", "4", "5", "6", "7")):
        y = v + 0.034 - 0.0105 * i
        g.stroke([(x, y + 0.005), (x - 0.007 - 0.0014 * i, y + 0.005), (x - 0.007 - 0.0014 * i, y - 0.0055), (x, y - 0.0055)], 0.0006)
        g.text(s, x - 0.010 - 0.0014 * i, y - 0.0025, 0.0055, align=1)
    g.text("max.", x - 0.010, v - 0.058, 0.0068, align=1)
    g.box(x - 0.0175, v - 0.0555, 0.020, 0.0095, WHITE, 0.0007)
    g.text("SOS", x - 0.004, v - 0.075, 0.0080, align=1)
    # The rail that papers lie against
    edge = [(0.575, 8.108), (0.65, 8.118), (0.72, 8.124), (0.79, 8.125)]
    for a, b in zip(edge, edge[1:]):
        h, c, d = 0.009, (a[0], a[1] + 0.014), (b[0], b[1] + 0.014)
        k.base.add([f(*a, h), f(*b, h), f(*d, h), f(*c, h)], "sw_black")
        k.base.add([f(*a, 0), f(*b, 0), f(*b, h), f(*a, h)], "sw_black")
        k.base.add([f(*d, 0), f(*c, 0), f(*c, h), f(*d, h)], "sw_black")


def right_desk(k, f):
    g = f.view
    # Direction
    for i, (name, a) in enumerate((("forward", 90), ("neutral", None), ("reverse", -90))):
        u, v = 1.045, 8.300 - 0.042 * i
        draw = (lambda q, a=a: big_arrow(q, a)) if a else lambda q: (big_arrow(q, 90), q.stroke([(-0.006, -0.005), (0.006, 0.005)], 0.0010, INK))
        button(k, f, u, v, f"button_{name}", "white", draw, r=0.0125, lamp=f"lamp_{name}")
    button(k, f, 1.110, 8.285, "button_brake_off", "white", lambda q: (q.ring(0, 0, 0.0035, 0.0008, INK), q.stroke([(-0.006, -0.005), (0.006, 0.005)], 0.0010, INK)))
    # The key
    k.base.lathe([(0.0165, 0), (0.0155, 0.004), (0.0110, 0.0045), (0.0110, 0.006), (0.0, 0.006)], "sw_steel", f(1.110, 8.240), f.out, 18, 30)
    m = k.part("switch_key", f.stand(1.110, 8.240))
    block(m, lambda a, b, h: f(1.110 + a, 8.240 + b, h), (-0.0012, -0.004, 0.006), (0.0012, 0.004, 0.018), "sw_steel")
    block(m, lambda a, b, h: f(1.110 + a, 8.240 + b, h), (-0.0015, -0.010, 0.018), (0.0015, 0.010, 0.038), "sw_soft")
    # Direct brake: a stick in a bellows
    u, v = 1.185, 8.135
    k.base.lathe([(0.030, 0), (0.030, 0.006), (0.026, 0.008), (0.0, 0.008)], "sw_black", f(u, v), f.out, 20, 30)
    m = k.part("lever_direct", f.stand(u, v))
    m.lathe([(0.026, 0.006), (0.023, 0.014), (0.025, 0.018), (0.019, 0.026), (0.021, 0.030), (0.015, 0.038), (0.017, 0.042), (0.010, 0.050), (0.0075, 0.052), (0.0075, 0.074)], "sw_soft", f(u, v), f.out, 14, 20)
    m.lathe([(0.0075, 0.072), (0.013, 0.078), (0.021, 0.086), (0.021, 0.098), (0.015, 0.104), (0.0, 0.106)], "sw_black", f(u, v), f.out, 16, 50)
    brake(g.at(1.118, 8.170), True)
    g.stroke([(1.100, 8.157), (1.137, 8.157)], 0.0008)
    g.text("0", 1.118, 8.1465, 0.0075)
    g.stroke([(1.100, 8.141), (1.137, 8.141)], 0.0008)
    brake(g.at(1.118, 8.129), False)
    # Horn
    toggle(k, f, 1.290, 8.065, "switch_horn", "ball")
    horn(g.at(1.247, 8.080), True)
    horn(g.at(1.247, 8.052), False)


def around(k, f, top):
    """Everything of the desk below and behind the panels."""
    m = k.base
    line = np.array([L, C, R1, R0])
    # The light cover, level, up to the windscreen
    toward = [np.array(t) + 0.040 * unit(np.array(l) - t) for l, t in zip(line, top)]
    lip = [tuple(toward[0]), tuple(toward[1]), tuple(toward[2]), tuple(toward[3]), (1.372, 8.33)]
    round_end = [(-0.545, 8.62), (-0.550, 8.45), (-0.530, 8.32), (-0.490, 8.225), (-0.435, 8.165)]
    window = [(1.372, 8.50), (1.27, 8.675), (1.09, 8.825), (0.60, 8.885), (0.0, 8.915), (-0.545, 8.888)]
    cover = lip + window + round_end
    z0, z1 = TOP - 0.004, TOP + 0.022
    pts, tris = triangulate(cover)
    P = lambda q, z: V(-q[0], -q[1], z)
    for t in tris:
        q = [P(pts[i], z1) for i in t]
        q = q if newell(np.array(q))[2] > 0 else q[::-1]
        m.add(q, "cab", tint=HOOD)
        m.add([p - V(0, 0, z1 - z0) for p in q][::-1], "cab", tint=KICK)
    c = ccw(cover)
    centre = np.mean(c, 0)
    for a, b in zip(c, c[1:] + c[:1]):
        # A round nose at the edge
        n = unit(np.array([b[1] - a[1], a[0] - b[0]]))
        for (h0, o0), (h1, o1) in (((z0, 0.0), (z0 + 0.009, 0.007)), ((z0 + 0.009, 0.007), (z0 + 0.018, 0.007)), ((z0 + 0.018, 0.007), (z1, 0.0))):
            q = np.array([P(np.array(a) + n * o0, h0), P(np.array(b) + n * o0, h0), P(np.array(b) + n * o1, h1), P(np.array(a) + n * o1, h1)])
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "cab", tint=HOOD)
    # Slots for the warm air
    e = unit(np.array(C) - L)
    n = np.array([-e[1], e[0]])
    for i in range(4):
        for j in range(10):
            o = np.array(L) + e * (0.13 + i * 0.115 + j * 0.0095) + n * (0.225 + 0.0)
            q = [o, o + e * 0.0042, o + e * 0.0042 + n * 0.055, o + n * 0.055]
            m.add([P(a, z1 + 0.0006) for a in q][::-1], "sw_dark")
    # Below the windscreen, seen from outside
    for a, b in zip(window, window[1:]):
        m.add([P(b, z0), P(a, z0), P(a, 2.50), P(b, 2.50)], "cab", tint=HOOD)
        m.add([P(b, z0), P(a, z0), P(a, 2.50), P(b, 2.50)][::-1], "cab", tint=KICK)
    # The blue left end
    foot = [L, (-0.365, 8.035), (-0.440, 8.070), (-0.500, 8.150), (-0.530, 8.280), (-0.545, 8.46)]
    head = [tuple(top[0]), (-0.430, 8.180), (-0.480, 8.235), (-0.515, 8.325), (-0.535, 8.45), (-0.535, 8.52)]
    rows = np.array([[P(a, DESK), P((np.array(a) * 0.54 + np.array(b) * 0.46), DESK + 0.13), P(b, z1 - 0.004)] for a, b in zip(foot, head)])
    out = V(0.55, 8.0, 0) - V(0.31, 8.05, 0)
    m.grid(rows, "cab", tint=BLUE, flip=np.cross(rows[2][0] - rows[1][0], rows[1][1] - rows[1][0]) @ V(1, 0.4, 0) < 0)
    # Sill and plate in front of the second person
    sill = 2.615
    s = [(-1.372, 8.455), (-0.54, 8.455), (-0.54, 8.905), (-0.60, 8.905), (-1.09, 8.845), (-1.27, 8.70), (-1.372, 8.53)]
    pts, tris = triangulate(s)
    for t in tris:
        q = np.array([P(pts[i], sill) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "cab", tint=HOOD)
    for (a, h0), (b, h1), tint in (((8.455, sill), (8.449, sill - 0.012), HOOD), ((8.449, sill - 0.012), (8.455, sill - 0.026), HOOD), ((8.462, sill - 0.026), (8.44, DESK), BLUE)):
        m.add([P((-1.372, a), h0), P((-1.372, b), h1), P((-0.52, b), h1), P((-0.52, a), h0)], "cab", tint=tint)
    m.add([P((-1.355, 8.456), sill - 0.036), P((-1.355, 8.438), DESK + 0.012), P((-0.575, 8.438), DESK + 0.012), P((-0.575, 8.456), sill - 0.036)], "sw_black")
    # What carries it
    low = DESK - 0.12
    for foot in ([(-0.37, 7.93), (-0.15, 7.72), (0.09, 7.92), (0.03, 8.45), (-0.40, 8.45)], [(1.20, 8.45), (1.20, 7.97), (1.375, 7.83), (1.375, 8.45)]):
        c = ccw(foot)
        for a, b in zip(c, c[1:] + c[:1]):
            n = np.array([b[1] - a[1], a[0] - b[0]])
            q = np.array([P(a, FLOOR), P(b, FLOOR), P(b, low), P(a, low)])
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "cab", tint=LIGHT)
    for u0, u1 in ((-1.375, -0.40), (0.03, 1.20)):
        m.add([P((u0, 8.45), FLOOR), P((u1, 8.45), FLOOR), P((u1, 8.45), DESK - 0.01), P((u0, 8.45), DESK - 0.01)], "cab", tint=KICK)
    pts, tris = triangulate([(-1.375, 8.05), (-0.45, 8.05), (0.05, 8.0), (0.8, 8.14), (1.375, 7.85), (1.375, 8.46), (-1.375, 8.46)])
    for t in tris:
        q = np.array([P(pts[i], low - 0.002) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "cab", tint=KICK)
    # Where the feet stand: plate with raised drops
    r = k.sheet.region(3130, 540, 0, 0, 0.50, 0.50)
    r.box(0.25, 0.25, 0.50, 0.50, (0.20, 0.20, 0.195))
    for i in range(21):
        for j in range(21):
            r.at(0.0125 + 0.024 * i, 0.0125 + 0.024 * j, 45 if (i + j) % 2 else -45).stroke([(-0.007, 0), (0.007, 0)], 0.0042, (0.36, 0.36, 0.35))
    for u0, u1 in ((0.10, 0.60), (0.60, 1.10), (-1.30, -0.80)):
        h = 0.05 if u0 > 0 else 0.0
        q = [((u0, 7.99), FLOOR + h + 0.003), ((u1, 7.99), FLOOR + h + 0.003), ((u1, 8.44), FLOOR + 0.17), ((u0, 8.44), FLOOR + 0.17)]
        m.add([P(*a) for a in q], "cab_panel", uv=[r.uv(a, b) for a, b in ((0.002, 0.02), (0.498, 0.02), (0.498, 0.48), (0.002, 0.48))])
        m.add([P((u0, 7.99), FLOOR), P((u1, 7.99), FLOOR), P((u1, 7.99), FLOOR + h + 0.003), P((u0, 7.99), FLOOR + h + 0.003)], "sw_grey")
        for u, s in ((u0, 1), (u1, -1)):
            q = [P((u, 7.99), FLOOR), P((u, 7.99), FLOOR + h + 0.003), P((u, 8.44), FLOOR + 0.17), P((u, 8.44), FLOOR)]
            m.add(q if newell(np.array(q))[0] * s > 0 else q[::-1], "sw_grey")
    # Fresh and warm air, on the left foot of the desk
    a, b = V(0.15, -7.72, 0), V(-0.09, -7.92, 0)
    f = Frame(V(a[0], a[1], 1.85), b - a, (0, 0, 1), k.sheet.region(4020 - 420, 1430, 0, 0, 0.23, 0.32))
    outline = rounded(rect(0.05, 0.02, 0.21, 0.30), 0.006, 2)
    k.plate(m, f, outline, 0.003)
    for u, v in ((0.085, 0.215), (0.130, 0.235), (0.175, 0.255), (0.130, 0.170)):
        toggle(k, f, u, v, None, "knob")
    q = f.view.at(0.085, 0.250)
    for i in range(3):
        q.at(0, 0, 60 * i).stroke([(-0.006, 0), (0.006, 0)], 0.0008)
    f.view.stroke([(0.130, 0.262), (0.130, 0.275)], 0.0016)
    f.view.disc(0.130, 0.262, 0.0022)
    for u, v in ((0.058, 0.028), (0.202, 0.028), (0.202, 0.292), (0.058, 0.292)):
        f.view.screw(u, v)


def side_strip(k):
    """The second set of controls beside the door, and two buttons for the parking brake (their place is an estimate)."""
    f = Frame((-(SIDE - IN) + 0.001, -7.20, 2.45), (0, 1, 0), (0, 0, 1), k.sheet.region(3130, 1430, -0.065, 0, 0.13, 0.33))
    g = f.view
    k.slab(k.base, f, rounded(rect(-0.060, 0.005, 0.060, 0.325), 0.010, 3), 0.0, 0.004, "black")
    f = Frame(f(0, 0, 0.004), f.right, f.up, g)
    button(k, f, -0.024, 0.270, "button_parking_on", "red", lambda q: q.text("P", 0, -0.0045, 0.012), lamp="lamp_parking")
    button(k, f, 0.024, 0.270, "button_parking_off", "white", lambda q: q.text("P", 0, -0.0045, 0.012, INK))
    g.arrow(-0.024, 0.300, -90, 0.010)
    g.arrow(0.024, 0.300, 90, 0.010)
    for v, n in ((0.200, 3), (0.145, 3), (0.090, 3)):
        for i in range(n):
            toggle(k, f, -0.036 + 0.036 * i, v, None, "knob")
    for q in ((-0.050, 0.015), (0.050, 0.015), (0.050, 0.315), (-0.050, 0.315)):
        g.screw(*q)


# ---- The room


def shell(m):
    """Lining, floor and ceiling. Seen from inside, the outer skin has no back."""
    inn = lambda f: offset(f, -IN)
    holes = [inset(p, -0.004) for p in panes()] + [rect(-LAMP_BOX[0], LAMP_BOX[1], LAMP_BOX[0], LAMP_BOX[2])]
    sides = [S_END * body._k(i) for i in range(len(CHEEK))]
    line = [(-MASK, 0.02), (MASK, 0.02)] + [(MASK, s) for s in sides[1:]] + [(-MASK, s) for s in sides[:0:-1]]
    m.surface(inn(upper), line, "cab", holes=holes, step=(0.2, 0.2), flip=True, tint=WALL)
    # The box of the third headlamp comes through the lining, so it has a cover.
    w, l0, l1 = LAMP_BOX
    c = np.array([upper(*q) for q in ((-w, l0), (w, l0), (w, l1), (-w, l1))])
    m.box((-w - 0.02, c[:, 1].min() + 0.02, c[:, 2].min() - 0.05), (w + 0.02, c[:, 1].max() + 0.035, c[:, 2].max() - 0.01), "cab", 0.012, tint=WALL, skip="-y")
    # The frames of the windows, between lining and glass
    for p in panes():
        m.rim(offset(upper, -0.02), inset(p, -0.004), "cab", 0.03, tint=WALL)

    def half(h):
        P = CHEEK[:, ::2].copy()
        away = np.linspace(0, 1, P.shape[1])[None, :, None]
        # The edge of the lining at the windscreen, and the wall at the side
        edge = np.array([inn(upper)(MASK, max(s, 0.02)) for s in sides]) - P[:, 0]
        P += (1 - away) * edge[:, None] + away * V(-IN, IN * 0.6, -IN * 0.5)
        h.grid(P, "cab", tint=WALL)
        s = np.array([[V(p[0] - IN, y, p[2] - IN * 0.5) for p in SECTION[::2]] for y in (SEAM - 0.05, BEHIND)])
        h.grid(s, "cab", tint=WALL)
        line = [(-8.62, FLOOR), (BACK, FLOOR), (BACK, SHOULDER), (SEAM, SHOULDER)] + SIDE_LINE[::-1][1:]
        win = inset(rect(*DOOR_WINDOW, 0.07, 4), 0.012)
        flat = lambda y, z: V(SIDE - IN, y, z)
        h.surface(flat, line, "cab", holes=[win], step=(0.6, 0.6), flip=True, tint=WALL)
        # Frame of the window in the door
        w = ccw(win)
        for a, b in zip(w, w[1:] + w[:1]):
            q = np.array([V(SIDE - IN, *a), V(SIDE - IN, *b), V(SIDE - 0.004, *b), V(SIDE - 0.004, *a)])
            c = V(SIDE, np.mean([t[0] for t in w]), np.mean([t[1] for t in w]))
            h.add(q if newell(q) @ (c - q.mean(0)) > 0 else q[::-1], "sw_black")
        arch = sorted((p[0] - IN, p[2] - IN * 0.5) for p in SECTION if p[0] > IN)
        x = float(np.interp(-CEILING, [-q[1] for q in arch], [q[0] for q in arch]))
        h.add([V(0, BEHIND, CEILING), V(x, BEHIND, CEILING), V(x, SEAM - 0.06, CEILING), V(0, SEAM - 0.06, CEILING)], "cab", tint=WALL)
        over = [V(q, SEAM - 0.06, z) for q, z in [(0.0, arch[0][1])] + arch if z > CEILING]
        for q, w in zip(over, over[1:] + [V(x, SEAM - 0.06, CEILING)]):
            f = [V(q[0], q[1], CEILING), V(w[0], w[1], CEILING), w, q]
            h.add(f if newell(np.array(f))[1] > 0 else f[::-1], "cab", tint=WALL)
        # The door: its gap, a handle and a bar to hold
        y0, y1, z0, z1, s = DOOR[0] - 0.01, DOOR[2] + 0.01, FLOOR + 0.02, 3.25, SIDE - IN - 0.001
        for a, b in (((y0, z0), (y0 + 0.008, z1)), ((y1 - 0.008, z0), (y1, z1)), ((y0, z1 - 0.008), (y1, z1))):
            h.add([V(s, a[0], a[1]), V(s, a[0], b[1]), V(s, b[0], b[1]), V(s, b[0], a[1])], "sw_dark")
        h.box((s - 0.045, y0 + 0.05, 2.33), (s, y0 + 0.085, 2.42), "sw_black")
        h.box((s - 0.055, y0 + 0.05, 2.37), (s - 0.04, y0 + 0.17, 2.392), "sw_steel")
        h.tube([(s, y0 - 0.05, 2.25), (s - 0.05, y0 - 0.05, 2.27), (s - 0.05, y0 - 0.05, 2.93), (s, y0 - 0.05, 2.95)], 0.012, "sw_steel", 7)
        # Lamps in the ceiling, and a blind that is rolled up
        h.add([V(0.42, -7.45, CEILING - 0.002), V(0.42, -6.75, CEILING - 0.002), V(0.72, -6.75, CEILING - 0.002), V(0.72, -7.45, CEILING - 0.002)], "sw_white")
        for y in (-7.46, -6.75):
            h.add([V(0.41, y, CEILING - 0.0015), V(0.41, y + 0.01, CEILING - 0.0015), V(0.73, y + 0.01, CEILING - 0.0015), V(0.73, y, CEILING - 0.0015)], "sw_grey")
        s1 = panes()[0]
        high = max(q[1] for q in s1)
        a, b = [offset(upper, -0.075)(x, high - 0.02) for x in (0.055, 1.03)]
        h.cyl(a, b, 0.024, "sw_grey", 10)
        a, b = [offset(upper, -0.082)(x, high - 0.075) for x in (0.055, 1.03)]
        h.cyl(a, b, 0.008, "sw_steel", 6)
        a0, b0 = [offset(upper, -0.086)(x, high - 0.02) for x in (0.055, 1.03)]
        h.add([a0, a, b, b0], "sw_grey")
        h.add([a0, a, b, b0][::-1], "sw_grey")

    t = Mesh()
    half(t)
    # Left and right are the same except for the way of the door.
    m.extend(t)
    m.extend(t, MIRROR_X)
    # The wall to the machine room with its door and cupboards
    arch = [(p[0] - 0.02, p[2] - 0.02) for p in SECTION]
    wall = [(-1.40, FLOOR), (1.40, FLOOR)] + arch[::-1] + [(-x, z) for x, z in arch]
    m.add([V(x, BACK, z) for x, z in wall], "cab", tint=WALL)
    for x0, x1, z0, z1 in ((-0.33, 0.33, FLOOR + 0.03, 3.55), (0.40, 1.02, 2.62, 3.45), (0.40, 1.02, FLOOR + 0.10, 2.56), (-1.02, -0.40, 2.62, 3.45), (-1.02, -0.40, FLOOR + 0.10, 2.56)):
        o = ccw(rounded(rect(x0, z0, x1, z1), 0.02, 2))
        for r, h in ((o, 0.004),):
            i = inset(r, 0.007)
            for a, b, c, d in zip(r, r[1:] + r[:1], i[1:] + i[:1], i):
                q = np.array([V(p[0], BACK - 0.001, p[1]) for p in (a, b, c, d)])
                m.add(q if newell(q)[1] < 0 else q[::-1], "sw_grey")
        m.box((x0 + 0.04, BACK - 0.02, (z0 + z1) / 2 - 0.05), (x0 + 0.07, BACK, (z0 + z1) / 2 + 0.05), "sw_black")
    m.add([V(-1.38, BACK, FLOOR), V(-1.38, -8.46, FLOOR), V(1.38, -8.46, FLOOR), V(1.38, BACK, FLOOR)][::1], "cab", tint=GROUND)
    # Fire extinguisher
    m.lathe([(0.0, 0.0), (0.065, 0.0), (0.070, 0.02), (0.070, 0.42), (0.045, 0.48), (0.018, 0.50), (0.018, 0.54), (0.0, 0.54)], "sw_red", (1.22, BACK - 0.09, FLOOR + 0.04), (0, 0, 1), 14, 40)


def seat(m, x, y, turn=0.0):
    """A sprung seat with armrests, looking towards -Y."""
    s = Mesh()
    s.box((-0.20, -0.18, 0.0), (0.20, 0.18, 0.05), "sw_black")
    for i in range(5):
        s.box((-0.15 - 0.012 * (i % 2), -0.15 - 0.012 * (i % 2), 0.05 + 0.045 * i), (0.15 + 0.012 * (i % 2), 0.15 + 0.012 * (i % 2), 0.095 + 0.045 * i), "sw_soft")
    s.box((-0.20, -0.22, 0.275), (0.20, 0.20, 0.33), "sw_black", 0.012)
    cushion = rounded([(-0.245, -0.27), (0.245, -0.27), (0.235, 0.22), (-0.235, 0.22)], [0.10, 0.10, 0.05, 0.05], 5)
    s.prism(cushion, "sw_cloth", (0, 0, 0.33), (1, 0, 0), (0, 1, 0), 0.125, 0.035, smooth=60)
    s.prism(inset(cushion, 0.085), "sw_cloth2", (0, 0, 0.455), (1, 0, 0), (0, 1, 0), 0.006, 0.0, back=False)
    # Back and head lean a little.
    lean = unit(V(0, 0.16, 1))
    back = rounded([(-0.22, 0.0), (0.22, 0.0), (0.235, 0.38), (0.17, 0.60), (-0.17, 0.60), (-0.235, 0.38)], [0.05, 0.05, 0.10, 0.09, 0.09, 0.10], 4)
    s.prism(back, "sw_cloth", (0, 0.27, 0.40), (1, 0, 0), lean, 0.11, 0.035, smooth=60)
    s.prism(inset(back, 0.075), "sw_cloth2", V(0, 0.27, 0.40) + np.cross(V(1, 0, 0), lean) * 0.11, (1, 0, 0), lean, 0.006, 0.0, back=False)
    head = rounded(rect(-0.135, 0.0, 0.135, 0.20), 0.07, 4)
    s.prism(head, "sw_cloth", V(0, 0.26, 0.40) + lean * 0.625, (1, 0, 0), lean, 0.085, 0.030, smooth=60)
    for a in (-1, 1):
        s.box((a * 0.285 - 0.032, -0.16, 0.60), (a * 0.285 + 0.032, 0.20, 0.65), "sw_cloth", 0.020)
        s.box((a * 0.285 - 0.018, 0.17, 0.40), (a * 0.285 + 0.018, 0.23, 0.62), "sw_black")
    m.extend(s, Matrix.Translation((x, y, FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build():
    """Everything of one cab: what stands still, the parts as (name, shape, place), and the picture of the panels."""
    k = Kit()
    shell(k.base)
    frames, top = back_panels(k)
    left_panel(k, frames[0])
    centre_panel(k, frames[1])
    right_panel(k, frames[2])
    f = desk_top(k)
    left_desk(k, f)
    centre_desk(k, f)
    right_desk(k, f)
    around(k, f, top)
    side_strip(k)
    seat(k.base, EYE[0], -7.12)
    seat(k.base, 0.80, -7.10, 6)
    base, parts = k.finish()
    return base, parts, k.sheet.image
