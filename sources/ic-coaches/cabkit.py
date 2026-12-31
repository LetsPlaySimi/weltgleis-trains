"""Small parts of a cab: panels with signs, buttons, levers, displays and soft things. From the class 193, with gauges added.

u is to the right of the driver (-x), v forwards (-y). What moves is a part of its own with its pivot as origin.
"""
import math
import numpy as np
from mathutils import Matrix
from scene import TILED
from shapes import *
from sheet import COLOURS, SCALE, WHITE, Sheet

INK = (0.15, 0.15, 0.15)


class Frame:
    """A flat place: `right` and `up` as the driver sees it, and out of it towards the driver."""

    def __init__(self, origin, right, up, view=None):
        self.o, self.right = V(*origin), unit(V(*right))
        self.up = unit(V(*up) - self.right * (V(*up) @ self.right))
        self.out, self.view = np.cross(self.right, self.up), view

    def __call__(self, u, v, h=0.0):
        return self.o + self.right * u + self.up * v + self.out * h

    def pivot(self, u, v, h=0.0):
        """For parts on an upright panel: X to the right, Y into the panel, Z up. A positive angle around Y is clockwise for the driver."""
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
        # Flat pieces that do not move: the panels, and what lies on them. The shadows of the levers are baked there.
        self.flat = Mesh(), Mesh()

    def part(self, name, matrix):
        m = Mesh()
        self.parts.append((name, m, matrix))
        return m

    def plate(self, m, f, outline, h, holes=(), layer=0):
        """A flat piece at height h that shows what is drawn at its place."""
        pts, tris = triangulate(outline, holes)
        for t in tris:
            q = [pts[i] for i in t]
            face = [f(a, b, h) for a, b in q], "cab_panel", None, None, None, [f.view.uv(a, b) for a, b in q]
            m.add(*face)
            if m is self.base and layer is not None:
                self.flat[layer].add(*face)

    def slab(self, m, f, outline, h0, h1, side="bezel", hole=None, layer=1):
        """The same with edges down to h0, and maybe a hole for a screen."""
        outline = ccw(outline)
        self.plate(m, f, outline, h1, [hole] if hole else [], layer)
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
                elif mat in TILED and uv is None:
                    # Seen from the side that it faces most, in metres
                    a = int(np.argmax(np.abs(newell(p))))
                    uv = [tuple(q) for q in np.delete(p, a, 1) / TILED[mat][1]]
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
        block(m, at, (-0.0085, -0.0045, 0.028), (0.0085, 0.0045, 0.046), "sw_" + colour)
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
    if top == "ball":
        ball(m, at(0, 0, reach + 0.012), 0.0185, z, "sw_black", 14)
        return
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
    m.lathe([(r, 0), (r * 0.9, r * 0.22), (r * 0.42, r * 0.38), (r * 0.36, r * 0.1), (0, r * 0.1)], mat, o, out, 8, 60)


def band(m, at, line, profile, mat):
    """A ridge, a frame or a seal along a closed line. The profile has pairs: how far inside the line, and how high."""
    rows = [inset(line, d) for d, _ in profile]
    P = np.array([[at(*row[i], h) for row, (_, h) in zip(rows, profile)] for i in range(len(rows[0]))])
    j = int(np.argmax([abs(b[0] - a[0]) for a, b in zip(profile, profile[1:])]))
    out = at(0, 0, 1) - at(0, 0, 0)
    m.grid(P, mat, closed_u=True, flip=np.cross(P[1][j] - P[0][j], P[0][j + 1] - P[0][j]) @ out < 0)


def bolt(m, at, u, v, r):
    """With a washer and six sides."""
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r * 1.35, 0), (r * 1.3, r * 0.2), (r * 0.9, r * 0.22)], "sw_steel", o, out, 12)
    m.lathe([(r, r * 0.2), (r, r * 0.75), (r * 0.8, r * 0.9), (0, r * 0.9)], "sw_steel", o, out, 6)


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
    return [(0.90, 0.0), (0.985, 0.012), (1.0, t * 0.30), (1.0, t * 0.62), (0.985, t * 0.80), (0.94, t * 0.93), (0.88, t * 0.99), (seam + 0.02, t), (seam, t - 0.006), (seam - 0.02, t), (0.55, t * 1.05), (0.25, t * 1.07)]


def gauge(k, f, u, v, r, name, top, step, numbers, unit, start=130, low=0.0, second=None, size=None):
    """A round instrument with a scale from `low` at `start` degrees to the left of the top to `top` as far to the right."""
    g = f.view
    g.disc(u, v, r, (0.016, 0.016, 0.018))
    angle = lambda x: math.radians(90 + start - 2 * start * (x - low) / (top - low))
    size = size or r * 0.20
    n = round((top - low) / step)
    for i in range(n + 1):
        x = low + step * i
        a = angle(x)
        big = abs(x / numbers - round(x / numbers)) < 1e-6
        inner = r * (0.74 if big else 0.82)
        g.stroke([(u + inner * math.cos(a), v + inner * math.sin(a)), (u + r * 0.90 * math.cos(a), v + r * 0.90 * math.sin(a))], r * (0.026 if big else 0.014))
        if big:
            q = r * 0.58
            g.text(f"{abs(x):g}", u + q * math.cos(a), v + q * math.sin(a) - size * 0.35, size)
    if unit:
        g.text(unit, u, v - r * 0.42, size * 0.95)
    # The ring, and the glass is left out
    k.base.lathe([(r * 1.10, 0.003), (r * 1.10, 0.008), (r * 1.04, 0.0125), (r * 1.00, 0.0125), (r * 0.975, 0.0036)], "sw_black", f(u, v), f.out, 32, 40)
    for i, called in enumerate([name] + ([second] if second else [])):
        h = 0.0062 + 0.0018 * i
        m = k.part(called, f.pivot(u, v, h))
        colour = "sw_orange" if i else "sw_white"
        w, l = r * (0.040 if i else 0.050), r * (0.70 if i else 0.80)
        m.add([f(u - w, v - r * 0.20, h), f(u + w, v - r * 0.20, h), f(u + w * 0.35, v + l, h), f(u - w * 0.35, v + l, h)], colour)
        m.lathe([(r * 0.10, 0.0), (r * 0.09, 0.002), (0, 0.002)], "sw_soft", f(u, v, h + 0.0002), f.out, 12, 40)


def indicator(k, f, u, v, w, h, name, text, colour):
    """A lamp behind a coloured pane with a sign on it. The game lets the pane above and below the sign shine."""
    g = f.view
    dark = tuple(0.05 + 0.13 * c for c in colour)
    g.box(u, v, w, h, dark)
    g.box(u, v, w, h, (0.012, 0.012, 0.012), 0.0014)
    lines = text.split("|")
    for i, t in enumerate(lines):
        g.text(t, u, v - 0.0024 + (len(lines) - 1) * 0.0045 - i * 0.0090, 0.0068, tuple(0.35 + 0.35 * c for c in colour))
    pane = lambda low, high: rect(u - w / 2 + 0.0008, v + low, u + w / 2 - 0.0008, v + high)
    e = h / 2 - 0.0008
    if not name:
        k.slab(k.base, f, pane(-e, e), 0.003, 0.0055, "dark")
        return
    # The game paints the whole part in one colour, so the strip with the sign stays out of it.
    m = k.part(name, f.pivot(u, v, 0.0055))
    s = 0.0055 * len(lines)
    k.slab(k.base, f, pane(-s, s), 0.003, 0.0055, "dark")
    k.slab(m, f, pane(s, e), 0.003, 0.0055, "dark")
    k.slab(m, f, pane(-e, -s), 0.003, 0.0055, "dark")
