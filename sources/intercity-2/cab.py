"""The driver's cab, after one photo of the desk of the older trailer (DBpbzfa 766) and two of the class 146.2, whose desk is nearly the same:

[a] http://www.bahnbilder-leipzig.de/fstand-dbpbzfa766-3.JPG
[b] "2013-09-15 12-11-27 E 146 Führerstand.jpg" and "2013-09-15 12-07-22 E 146.jpg" on Wikimedia Commons
[c] "2013-09-15 12-08-11 E 146 PZB Taster.jpg" on Wikimedia Commons: the shapes of the switches

[d] "J24 217 Schönefelder Gruppe, DBpbzfa 668.2.jpg" on Wikimedia Commons, in full size: through the windscreen of the Intercity 2 trailer
    itself it shows the hood over the panels, its slope with the outlets, the blind, the seat and the wall behind

No photo of the desk of this trailer was found. That it is the one of the older trailers is an estimate; the blue hood on [d] is the same.
The known size of the displays (10.4 inches) gave the camera of each photo, and the camera the places of everything else. [a] and [b] agree
to about 2 cm. What is not on [a] is an estimate: the panel for the train protection at the left end, and everything behind the driver.
The pieces that the desk is made of are those of the classes 193 and 245, whose cabs come from the same family.
No names of makers, and nearly no words: the signs are pictures, as in the real one.

u is to the right of the driver (-x), v forwards (-y). What moves is a part of its own with its pivot as origin.
"""
import math
import numpy as np
from mathutils import Matrix
import room
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, SCALE, WHITE, Sheet

S, C = math.sin, math.cos
INK = (0.10, 0.10, 0.10)


def at(u, v):
    """A place on the desk from the middle of the main display's lower edge, as it was measured, in the vehicle."""
    return DRIVER + u, AHEAD + v


# The line where the panels stand on the desk, from the left to the right [a]
FEET = [at(-0.777, -0.418), at(-0.537, -0.178), at(-0.222, -0.0185), at(0.202, -0.0185), at(0.615, -0.188), at(0.810, -0.466)]
RADIO, TECHNICAL, MAIN, TIMETABLE, GAUGES = range(5)
TOP = DESK + HIGH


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


def block(m, at, a, b, mat):
    t = Mesh()
    t.box(a, b, mat)
    for p, _, ma, isl, tint, uv in t.faces:
        q = np.array([at(*c) for c in p])
        m.add(q if newell(q) @ (q.mean(0) - at(*((np.array(a) + b) / 2))) > 0 else q[::-1], ma, tint=tint)


def ball(m, c, r, axis, mat, n=10):
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    m.lathe([(r * math.cos(t), r * math.sin(t)) for t in a], mat, c, axis, n, 80)


def screws(f, outline, d=0.016, every=0.24):
    p = inset(outline, d)
    for a, b in zip(p, p[1:] + p[:1]):
        n = max(1, round(math.dist(a, b) / every))
        for i in range(n):
            f.view.screw(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)


def screen(k, f, u, v, w, h, name, up):
    m = k.part(name, f.pivot(u, v, up))
    m.add([f(u - w / 2, v - h / 2, up), f(u + w / 2, v - h / 2, up), f(u + w / 2, v + h / 2, up), f(u - w / 2, v + h / 2, up)], "cab_screen", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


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


def base(k, f, u, v, angle, w=0.0145, l=0.0185):
    """The square frame of a switch. Gives its own place on the desk, turned by the angle."""
    a = math.radians(angle)
    t = Frame(f(u, v), f.right * C(a) + f.up * S(a), f.up)
    q = f.view.at(u, v, angle)
    q.box(0, 0, 2 * w, 2 * l, (0.115, 0.117, 0.120))
    q.box(0, 0, 2 * w - 0.007, 2 * l - 0.007, (0.03, 0.03, 0.032))
    p = [(-w, -l), (w, -l), (w, l), (-w, l)]
    for (a0, b0), (a1, b1) in zip(p, p[1:] + p[:1]):
        k.base.add([t(a0, b0, 0), t(a1, b1, 0), t(a1, b1, 0.0024), t(a0, b0, 0.0024)], "sw_bezel")
    x = inset(p, 0.0035)
    for i in range(4):
        j = (i + 1) % 4
        k.base.add([t(*p[i], 0.0024), t(*p[j], 0.0024), t(*x[j], 0.0024), t(*x[i], 0.0024)], "sw_bezel")
    return t


def toggle(k, f, u, v, name=None, shape="bar", angle=0.0, colour="soft"):
    """A small lever on a rocker in a square frame: a flat one, one with a ball, a T, or a thick ribbed one."""
    t = base(k, f, u, v, angle)
    pivot = t.stand(0, 0, -0.006)
    m = k.part(name, pivot) if name else Mesh()
    o, x, y, z = t(0, 0, -0.006), *[np.array(pivot.col[i][:3]) for i in range(3)]
    at_ = lambda a, b, c: o + x * a + y * b + z * c
    # The rocker
    r, w = 0.0155, 0.0095
    arc = [(r * S(b), r * C(b)) for b in np.radians(np.linspace(-62, 62, 7))]
    for p, q in zip(arc, arc[1:]):
        c = [at_(-w, *p), at_(w, *p), at_(w, *q), at_(-w, *q)]
        n = [y * s[0] / r + z * s[1] / r for s in (p, p, q, q)]
        m.add(c if newell(np.array(c)) @ n[0] > 0 else c[::-1], "sw_bezel", n if newell(np.array(c)) @ n[0] > 0 else n[::-1])
    for s in (-1, 1):
        c = [at_(s * w, *p) for p in arc]
        m.add(c if newell(np.array(c)) @ x * s > 0 else c[::-1], "sw_bezel")
    top = {"bar": 0.040, "ball": 0.036, "tee": 0.040, "ribbed": 0.030}[shape]
    low, high = (0.0062, 0.0048), (0.0050, 0.0034)
    ring = [[at_(a * p[0], b * p[1], h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, h in ((low, 0.012), (high, top))]
    for i in range(4):
        j = (i + 1) % 4
        c = [ring[0][i], ring[0][j], ring[1][j], ring[1][i]]
        mid = np.mean(c, 0) - at_(0, 0, 0.025)
        m.add(c if newell(np.array(c)) @ mid > 0 else c[::-1], "sw_" + colour)
    if shape == "bar":
        block(m, at_, (-0.0066, -0.0046, top - 0.002), (0.0066, 0.0050, top + 0.0075), "sw_" + colour)
    elif shape == "ball":
        ball(m, at_(0, 0, top + 0.009), 0.0118, z, "sw_" + colour, 12)
    elif shape == "tee":
        a, b = at_(-0.0165, 0, top + 0.004), at_(0.0165, 0, top + 0.004)
        m.lathe([(0.0, 0), (0.0062, 0), (0.0078, 0.0016), (0.0078, 0.0314), (0.0062, 0.033), (0, 0.033)], "sw_" + colour, a, b - a, 10, 60)
    else:
        p = [(0.006, top - 0.006)]
        for i in range(3):
            p += [(0.0096, top - 0.003 + 0.0055 * i), (0.0096, top + 0.0010 + 0.0055 * i), (0.0082, top + 0.0017 + 0.0055 * i)]
        p += [(0.0112, top + 0.016), (0.0118, top + 0.022), (0.0090, top + 0.0295), (0.0, top + 0.032)]
        m.lathe(p, "sw_" + colour, at_(0, 0, 0), z, 10, 45)
    if not name:
        k.base.extend(m)


def button(k, f, u, v, name=None, colour="white", draw=None, r=0.0110, lamp=None, square=False, angle=0.0):
    """A round button in a black collar, on a square plate if it is one of the older kind."""
    if square:
        t = base(k, f, u, v, angle, 0.0170, 0.0170)
        block(k.base, lambda a, b, h: t(a, b, h), (-0.0165, -0.0165, 0.0), (0.0165, 0.0165, 0.0085), "sw_bezel")
        low = 0.0085
    else:
        low = 0.0
    k.base.lathe([(r + 0.0042, low), (r + 0.0034, low + 0.0068), (r + 0.0012, low + 0.0076), (r + 0.0008, low + 0.0040)], "sw_soft", f(u, v), f.out, 12, 40)
    f.view.disc(u, v, r + 0.0008, COLOURS[colour])
    if draw:
        draw(f.view.at(u, v, angle))
    m = k.part(name, f.stand(u, v)) if name else k.base
    k.slab(m, f, circle(u, v, r, 12), low + 0.002, low + 0.0090, colour, layer=None)
    if lamp:
        k.part(lamp, f.stand(u, v)).lathe([(r + 0.0036, low + 0.0070), (r + 0.0030, low + 0.0084), (r + 0.0014, low + 0.0084), (r + 0.0010, low + 0.006)], "sw_white", f(u, v), f.out, 16, 60)


def knob(k, f, u, v, name, r=0.0135, angle=0.0):
    """A switch to turn, with a white mark on its bar."""
    t = Frame(f(u, v), f.right * C(math.radians(angle)) + f.up * S(math.radians(angle)), f.up)
    k.base.lathe([(r + 0.004, 0), (r + 0.003, 0.003), (r, 0.0035)], "sw_soft", f(u, v), f.out, 16, 40)
    m = k.part(name, t.stand(0, 0))
    m.lathe([(r, 0.0035), (r - 0.001, 0.0085), (0, 0.0085)], "sw_black", f(u, v), f.out, 14, 40)
    block(m, lambda a, b, h: t(a, b, h), (-0.0040, -r, 0.0085), (0.0040, r, 0.0195), "sw_black")
    block(m, lambda a, b, h: t(a, b, h), (-0.0012, 0.002, 0.0196), (0.0012, r - 0.001, 0.0201), "sw_white")


def lever(k, f, u, v, name, grip="ring", l=0.050):
    """A large lever: a wide wheel that turns in a slot, a round stick, and one of three grips so that hands know them apart."""
    w, r, deep = 0.0150, 0.056, 0.020
    f.view.box(u, v, 2 * w + 0.003, 2 * l + 0.006, (0.012, 0.012, 0.012))
    m = k.part(name, f.stand(u, v, -deep))
    o, x, y, z = f(u, v, -deep), -f.right, -f.up, f.out
    at_ = lambda a, b, c: o + x * a + y * b + z * c
    arc = [(r * C(t), r * S(t)) for t in np.radians(np.linspace(8, 172, 15))]
    for s in (-1, 1):
        p = [at_(s * w, a, b) for a, b in arc]
        for i in range(1, len(p) - 1):
            q = [p[0], p[i], p[i + 1]]
            m.add(q if newell(np.array(q)) @ x * s > 0 else q[::-1], "sw_black")
    for a, b in zip(arc, arc[1:]):
        q = [at_(-w, *a), at_(w, *a), at_(w, *b), at_(-w, *b)]
        n = [y * c[0] / r + z * c[1] / r for c in (a, a, b, b)]
        if newell(np.array(q)) @ n[0] < 0:
            q, n = q[::-1], n[::-1]
        m.add(q, "sw_black", n)
    m.cyl(at_(0, 0, r - 0.004), at_(0, 0, r + 0.052), 0.0085, "sw_black", 12, caps=False)
    h = r + 0.036
    if grip == "ring":
        # A waist, and at the top a ring around a sunk button
        p = [(0.0085, h), (0.0135, h + 0.002), (0.0140, h + 0.022), (0.0165, h + 0.050), (0.0190, h + 0.072), (0.0188, h + 0.080), (0.0170, h + 0.083), (0.0125, h + 0.081), (0.0118, h + 0.074), (0.0105, h + 0.074), (0, h + 0.0765)]
    elif grip == "star":
        p = [(0.0085, h), (0.0120, h + 0.003), (0.0135, h + 0.030), (0.0150, h + 0.040)]
    else:
        p = [(0.0085, h), (0.0135, h + 0.002), (0.0150, h + 0.030), (0.0205, h + 0.066), (0.0215, h + 0.072), (0.0205, h + 0.077), (0.0180, h + 0.079), (0, h + 0.0775)]
    m.lathe(p, "sw_soft", o, z, 18, 40)
    if grip == "star":
        # Six flutes
        ring = lambda q, c, d: [at_((q - d * (1 + C(6 * t)) / 2) * C(t), (q - d * (1 + C(6 * t)) / 2) * S(t), c) for t in np.arange(24) * math.pi / 12]
        rows = [ring(0.0150, h + 0.038, 0), ring(0.0185, h + 0.046, 0.0026), ring(0.0200, h + 0.070, 0.0032), ring(0.0185, h + 0.078, 0.0026), ring(0.0120, h + 0.0805, 0)]
        P = np.array(rows)
        m.grid(P, "sw_soft", closed_v=True, flip=np.cross(P[1][0] - P[0][0], P[0][1] - P[0][0]) @ (P[0][0] - o - z * h) < 0)
        m.add(rows[-1] if newell(P[-1]) @ z > 0 else rows[-1][::-1], "sw_soft")


KEY = 0.0182


def tile(q, x, y, w=KEY, h=KEY, draw=None, r=0.0022):
    p = rounded(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), r, 2)
    q.fill(p, (0.060, 0.062, 0.066))
    q.stroke(p, 0.0009, closed=True)
    if draw:
        draw(q.at(x, y))


def display(k, f, u, v, id, keys=(), other=False):
    """A screen of 10.4 inches with keys around it; (u, v) is the middle of the screen's lower edge. `keys` do something and are parts
    of their own. `other` is the one for the timetable, which comes from another maker."""
    g, w, h = f.view.at(u, v), 0.2112, 0.1584
    x0, x1, y0, y1 = (-0.157, 0.158, -0.028, 0.186) if other else (-0.152, 0.150, -0.027, 0.191)
    up = 0.013 if other else 0.010
    case = lambda d=0.0: [(u + a, v + b) for a, b in rounded(rect(x0 + d, y0 + d, x1 - d, y1 - d), 0.005, 2)]
    f.view.fill(case(), (0.085, 0.086, 0.090))
    k.slab(k.base, f, case(), 0.0, up, "bezel", rect(u - w / 2, v, u + w / 2, v + h))
    g.box(0, h / 2, w + 0.004, h + 0.004, (0.03, 0.03, 0.032))
    label = lambda s, z=0.0062: lambda q: q.text(s, -0.0066, 0.0016, z, align=0)
    tri = lambda a: lambda q: q.at(-0.002, 0.003, a).fill([(0.0030, 0), (-0.0018, 0.0034), (-0.0018, -0.0034)])
    sun = lambda q: (q.ring(-0.002, 0.0025, 0.0017, 0.0006), [q.at(-0.002, 0.0025, a).stroke([(0.0028, 0), (0.0042, 0)], 0.0006) for a in range(0, 360, 45)])
    spot = {}
    row = [("off", -0.101, lambda q: (sun(q), q.text("0", 0.0045, -0.0070, 0.0055))), ("s", -0.0785, label("S") if other else None), ("i", -0.056, label("i")), ("st", -0.0225, None), ("run", 0.010, label("V>0", 0.0050)), ("stand", 0.0325, label("V=0", 0.0050)),
           ("bright", 0.055, sun), ("contrast", 0.077, lambda q: (q.ring(-0.002, 0.0025, 0.0030, 0.0007), q.fill([(-0.002 + 0.0030 * C(a), 0.0025 + 0.0030 * S(a)) for a in np.linspace(-1.57, 1.57, 12)]))), ("ud", 0.0995, label("UD", 0.0055))]
    r = 0.0045 if other else 0.0022
    for name, x, draw in row:
        spot[name] = x, 0.1725, 0.0405 if name == "st" else KEY, KEY, draw or (label("St", 0.0055) if name == "st" else None)
    for i in range(10):
        spot[str((i + 1) % 10)] = -0.0995 + 0.0222 * i, -0.0125, KEY, KEY, label(str((i + 1) % 10))
    if other:
        side = [("c", 0.155, KEY, label("C")), ("left", 0.125, KEY, tri(180)), ("right", 0.095, KEY, tri(0)), ("up", 0.065, KEY, tri(90)), ("down", 0.035, KEY, tri(-90)), ("e", 0.005, KEY, label("E"))]
    else:
        side = [("c", 0.134, KEY, label("C")), ("up", 0.112, KEY, tri(90)), ("down", 0.090, KEY, tri(-90)), ("e", 0.0565, 0.0405, lambda q: q.text("E", -0.0066, 0.0125, 0.0062, align=0)), ("dot", 0.023, KEY, lambda q: q.disc(-0.0030, 0.0035, 0.0020))]
    for name, y, tall, draw in side:
        spot[name] = 0.1275, y, KEY, tall, draw
    for x, y, a, b, draw in spot.values():
        tile(g, x, y, a, b, draw, r)
    if other:
        # The slot for the card, and lamps for keyboard and temperature
        g.box(-0.133, 0.075, 0.0045, 0.062, (0.01, 0.01, 0.01))
        g.text("KBD TEMP", -0.132, 0.137, 0.0040, (0.6, 0.6, 0.6))
        g.disc(-0.133, 0.118, 0.0016, (0.35, 0.50, 0.85))
        block(k.base, lambda a, b, c: f(u + a, v + b, c), (-0.153, 0.142, 0.0), (-0.141, 0.170, 0.021), "sw_soft")
    for x in (x0 + 0.008, x1 - 0.008):
        for y in ((y0 + 0.008, y1 - 0.008) if other else (y1 - 0.009,)):
            g.screw(x, y)
    for name in keys:
        x, y, a, b, _ = spot[name]
        k.slab(k.part(f"{id}_key_{name}", f.pivot(u + x, v + y, up)), f, rect(u + x - a / 2, v + y - b / 2, u + x + a / 2, v + y + b / 2), up, up + 0.0016, "bezel")
    screen(k, f, u, v + h / 2, w - 0.0012, h - 0.0012, f"screen_{id}", up - 0.0075)


def radio(k, f, u, v):
    """(u, v) is the middle of its lower edge."""
    w, h, g = 0.294, 0.118, f.view.at(u, v)
    outline = rounded(rect(u - w / 2, v, u + w / 2, v + h), 0.004, 2)
    f.view.fill(outline, (0.115, 0.112, 0.112))
    sx, sy, sw, sh = 0.009, 0.0630, 0.176, 0.0650
    k.slab(k.base, f, outline, 0.0, 0.010, "bezel", rect(u + sx - sw / 2, v + sy - sh / 2, u + sx + sw / 2, v + sy + sh / 2))
    g.box(sx, sy, sw + 0.004, sh + 0.004, (0.03, 0.03, 0.032))
    small = 0.0118
    for i in range(10):
        tile(g, -0.050 + 0.0152 * i, 0.0160, small, small, lambda q, i=i: q.text(str((i + 1) % 10), 0, -0.0026, 0.0068), 0.0015)
    for i in range(4):
        tile(g, -0.0925, 0.0930 - 0.0152 * i, small, small, lambda q, i=i: q.text(str(11 + i), 0, -0.0024, 0.0058), 0.0015)
        tile(g, -0.1130, 0.0775 - 0.0152 * i, small, small, lambda q: q.stroke([(-0.003, 0), (0.003, 0)], 0.0010), 0.0015)
        tile(g, 0.1180, (0.0960, 0.0775, 0.0625, 0.0475)[i], small, small, (lambda q: q.text("R", 0, -0.0026, 0.0070), lambda q: q.fill([(-0.0032, -0.0025), (0.0032, -0.0025), (0, 0.0030)]), lambda q: q.fill([(-0.0032, 0.0025), (0, -0.0030), (0.0032, 0.0025)]), lambda q: q.text("E", 0, -0.0026, 0.0070))[i], 0.0015)
    g.box(-0.1195, 0.1010, 0.0230, 0.0210, (0.62, 0.05, 0.08))
    g.ring(-0.1195, 0.1010, 0.0065, 0.0010, (0.35, 0.02, 0.04))
    for x in (-0.140, 0.140):
        for y in (0.024, 0.086):
            g.screw(x, y)
    screen(k, f, u + sx, v + sy, sw - 0.001, sh - 0.001, "screen_radio", 0.0065)


def mitre(line, d):
    """The same line, d further away from the driver."""
    line = np.array(line)
    away = [np.array([-e[1], e[0]]) for e in (unit(b - a) for a, b in zip(line, line[1:]))]
    out = [line[0] + away[0] * d]
    for i in range(1, len(line) - 1):
        s = away[i - 1] + away[i]
        out.append(line[i] + s * d / (1 + away[i - 1] @ away[i]))
    return np.array(out + [line[-1] + away[-1] * d])


def gauge(k, f, u, v, r, kind, top, needles):
    """A round instrument with a scale from 0 bar. Its needles stand at 0 when they are not turned, at the lower left."""
    g = f.view.at(u, v)
    g.disc(0, 0, r, (0.035, 0.035, 0.037))
    turn = lambda x: math.radians(225 - 270 * x / top)
    for i in range(top * 5 + 1):
        a, long = turn(i / 5), i % 5 == 0
        g.stroke([((r * 0.93) * C(a), (r * 0.93) * S(a)), ((r * (0.76 if long else 0.84)) * C(a), (r * (0.76 if long else 0.84)) * S(a))], 0.0011 if long else 0.0006)
    for i in range(0, top + 1, 2):
        a = turn(i)
        g.text(str(i), r * 0.60 * C(a), r * 0.60 * S(a) - r * 0.085, r * 0.24)
    g.text("bar", 0, -r * 0.62, r * 0.22)
    (brake if kind == "cylinder" else wheel)(*((g.at(0, r * 0.34), False, r * 9) if kind == "cylinder" else (g.at(0, r * 0.34), r * 16)))
    k.base.lathe([(r + 0.0045, 0), (r + 0.0045, 0.010), (r + 0.0025, 0.0125), (r + 0.0005, 0.0125), (r, 0.0050)], "sw_black", f(u, v), f.out, 28, 40)
    k.plate(k.base, f, circle(u, v, r + 0.0002, 28), 0.0030)
    for i, (name, colour) in enumerate(needles):
        m = k.part(name, f.pivot(u, v, 0.0050 + 0.0015 * i))
        a = math.radians(225)
        d, n = np.array([C(a), S(a)]), np.array([-S(a), C(a)])
        tip, tail = r * 0.86, -r * 0.30
        p = [d * tip, d * r * 0.2 + n * 0.0016, d * tail + n * 0.0034, d * tail - n * 0.0034, d * r * 0.2 - n * 0.0016]
        room.flat(m, lambda x, y, h=0.0: f(u + x, v + y, 0.0050 + 0.0015 * i + h), [tuple(q) for q in p], 0.0006, "sw_" + colour)
        m.lathe([(r * 0.11, 0), (r * 0.10, 0.0022), (0, 0.0026)], "sw_orange", f(u, v, 0.0052 + 0.0015 * i), f.out, 10, 40)


ROUND = [(0.0, 0.0), (0.012, -0.003), (0.022, -0.012), (0.026, -0.026), (0.010, -0.128), (0.002, -0.137), (-0.080, -0.139)]


def lip(m, f, path, mat, profile):
    """A rounded edge along an open line; the outside is on the right of its way."""
    p = np.array(path)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    P = np.array([[f(*(q + w * a), h) for a, h in profile] for q, w in zip(p, n)])
    i = len(p) // 2
    out = f(*(p[i] + n[i])) - f(*p[i])
    m.grid(P, mat, flip=np.cross(P[i + 1][3] - P[i][3], P[i][4] - P[i][3]) @ out < 0)
    return P

# ---- The panels with the displays

HEADS = mitre(FEET, LEAN)
at3 = lambda q, z: V(-q[0], -q[1], z)


def wall(k):
    frames, x = {}, 4
    for i in range(len(FEET) - 1):
        a, b, c, d = at3(FEET[i], DESK), at3(FEET[i + 1], DESK), at3(HEADS[i + 1], TOP), at3(HEADS[i], TOP)
        f = Frame(a, b - a, d - a)
        quad = [(float((p - a) @ f.right), float((p - a) @ f.up)) for p in (a, b, c, d)]
        lo, wide = min(q[0] for q in quad), max(q[0] for q in quad) - min(q[0] for q in quad)
        f.view = k.sheet.region(x, 4, lo, 0, wide, quad[2][1])
        x += math.ceil(wide * SCALE) + 8
        f.view.fill(quad, COLOURS["slate"])
        k.plate(k.base, f, quad, 0.0)
        frames[i] = f
        if i:
            # A strip of metal at the joint
            k.base.tube([a + f.out * 0.0004, d + f.out * 0.0004], 0.0022, "sw_silver", 4, caps=False)
    f = frames[RADIO]
    radio(k, f, 0.158, 0.026)
    f = frames[TECHNICAL]
    display(k, f, 0.173, 0.029, "tdd", ("1", "2", "3"))
    f = frames[MAIN]
    m = 0.222
    display(k, f, m, 0.029, "ccd", ("1", "3"))
    button(k, f, m - 0.186, 0.106, "button_override", "blue", lambda q: q.text("Ü", 0, -0.0045, 0.0120), square=True)
    for u, v in ((m - 0.200, 0.030), (m - 0.180, 0.030), (m + 0.183, 0.030), (m + 0.200, 0.030), (m - 0.186, 0.196), (m + 0.186, 0.196)):
        f.view.screw(u, v)
    f = frames[TIMETABLE]
    display(k, f, 0.177, 0.030, "table", (), True)
    for u, v in ((0.010, 0.035), (0.010, 0.200), (0.350, 0.200), (0.425, 0.020)):
        f.view.screw(u, v)
    microphone(k, f, 0.405, 0.146)
    f = frames[GAUGES]
    gauge(k, f, 0.071, 0.128, 0.0640, "pipe", 12, (("needle_pipe", "yellow"),))
    gauge(k, f, 0.206, 0.160, 0.0350, "cylinder", 10, (("needle_cylinder", "yellow"),))
    knob(k, f, 0.113, 0.031, "switch_brightness", 0.0115)
    information(k, f, 0.238, 0.057)
    for u, v in ((0.012, 0.012), (0.012, 0.205), (0.325, 0.205)):
        f.view.screw(u, v)


def information(k, f, u, v):
    """The small box that tells the passengers the next station."""
    w, h, g = 0.142, 0.068, f.view.at(u, v)
    outline = rounded(rect(u - w / 2, v - h / 2, u + w / 2, v + h / 2), 0.003, 2)
    f.view.fill(outline, (0.075, 0.076, 0.080))
    k.slab(k.base, f, outline, 0.0, 0.012, "bezel", rect(u - 0.044, v - 0.021, u + 0.060, v + 0.019))
    for i in range(5):
        g.box(-0.058, 0.0245 - 0.0122 * i, 0.0105, 0.0085)
    g.text("FIS", -0.044, 0.0245, 0.0055, align=0)
    screen(k, f, u + 0.008, v - 0.001, 0.103, 0.039, "screen_info", 0.0085)


def microphone(k, f, u, v):
    """On a bent neck, to the right of the timetable."""
    m = k.base
    m.lathe([(0.017, 0), (0.016, 0.006), (0.011, 0.010), (0.010, 0.030)], "sw_soft", f(u, v), f.out, 14, 40)
    end = lambda a, b, z: at3(at(a, b), z)
    curve = spline([f(u, v, 0.012), f(u + 0.004, v + 0.004, 0.055), f(u + 0.030, v + 0.050, 0.110), end(0.790, -0.230, DESK + 0.36), end(0.880, -0.300, DESK + 0.48), end(0.895, -0.305, DESK + 0.56)])
    n = 64
    p = [curve(t) for t in np.linspace(0, 1, n)]
    # The neck has fine rings.
    m.tube(p, [0.0078 if i % 2 else 0.0070 for i in range(n)], "sw_soft", 7, caps=False)
    a, d = p[-1], unit(p[-1] - p[-3])
    m.lathe([(0.0080, -0.004), (0.0125, 0.002), (0.0130, 0.060), (0.0115, 0.066), (0, 0.068)], "sw_black", a, d, 14, 40)


# ---- The desk

def lever_big(k, f, u, v, name, grip, r=0.056, deep=0.020, w=0.0150, stick=0.052, rod=0.0085):
    """A half wheel of black plastic that turns in a slot, with a stick and one of the grips. Its place is the bottom of the wheel's half."""
    l = math.sqrt(r * r - deep * deep)
    f.view.box(u, v, 2 * w + 0.003, 2 * l + 0.004, (0.012, 0.012, 0.012))
    m = k.part(name, f.stand(u, v, -deep))
    o, x, y, z = f(u, v, -deep), -f.right, -f.up, f.out
    at_ = lambda a, b, c: o + x * a + y * b + z * c
    # The wheel is wider than what is seen, so that the slot stays filled when it turns.
    arc = [(r * C(t), r * S(t)) for t in np.radians(np.linspace(-34, 214, 27))]
    for s in (-1, 1):
        p = [at_(s * w, a, b) for a, b in arc]
        for i in range(1, len(p) - 1):
            q = [p[0], p[i], p[i + 1]]
            m.add(q if newell(np.array(q)) @ x * s > 0 else q[::-1], "sw_black")
    for a, b in zip(arc, arc[1:]):
        q = [at_(-w, *a), at_(w, *a), at_(w, *b), at_(-w, *b)]
        n = [y * c[0] / r + z * c[1] / r for c in (a, a, b, b)]
        if newell(np.array(q)) @ n[0] < 0:
            q, n = q[::-1], n[::-1]
        m.add(q, "sw_black", n)
    # A white line on its back shows where it stands.
    block(m, at_, (-w, -0.0008, r - 0.002), (w, 0.0008, r + 0.0004), "sw_white")
    h = r + stick
    m.cyl(at_(0, 0, r - 0.004), at_(0, 0, h + 0.004), rod, "sw_black", 12, caps=False)
    if grip == "cone":
        p = [(rod, h), (0.0150, h + 0.002), (0.0170, h + 0.010), (0.0215, h + 0.052), (0.0248, h + 0.078), (0.0245, h + 0.088), (0.0205, h + 0.095), (0.0120, h + 0.098), (0, h + 0.099)]
        m.lathe(p, "sw_soft", o, z, 20, 40)
    elif grip == "ball":
        ball(m, at_(0, 0, h + 0.014), 0.0185, z, "sw_black", 16)
    elif grip == "small":
        ball(m, at_(0, 0, h + 0.010), 0.0150, z, "sw_black", 14)
    else:
        # Two flat cheeks with bright faces on a thicker neck
        m.cyl(at_(0, 0, h - 0.052), at_(0, 0, h - 0.030), rod + 0.0035, "sw_steel", 12)
        m.lathe([(rod, h - 0.030), (0.0135, h - 0.026), (0.0145, h - 0.006), (0.0100, h)], "sw_black", o, z, 14, 50)
        for s in (-1, 1):
            block(m, at_, (s * 0.0165 - 0.0045, -0.0125, h - 0.012), (s * 0.0165 + 0.0045, 0.0125, h + 0.026), "sw_black")
            block(m, at_, (s * 0.0118 - 0.0003, -0.0070, h + 0.002), (s * 0.0118 + 0.0003, 0.0070, h + 0.022), "sw_steel")
        block(m, at_, (-0.0165, -0.0100, h - 0.012), (0.0165, 0.0100, h + 0.004), "sw_black")


def front(u):
    """The edge of the desk towards the driver: an arc [a]."""
    return -0.413 - (1.42 - math.sqrt(1.42 ** 2 - u * u))


def desk(k):
    m = k.base
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    right, left = at(0.905, front(0.905)), at(-0.875, front(0.875))
    line = [at(0.905, -0.478), right] + [at(u, front(u)) for u in np.linspace(0.80, -0.78, 34)] + [left, at(-0.875, -0.430)]
    r = [0] * len(line)
    r[1] = r[-2] = 0.075
    edge = rounded(line, r, 7)
    edge = [q for i, q in enumerate(edge) if i == 0 or i == len(edge) - 1 or 0 < i < len(edge) - 1]
    # `rounded` closes the line; its ends stay as they are because their radius is 0.
    whole = edge + FEET
    pts, tris = triangulate(whole)
    for t in tris:
        q = np.array([f(*pts[i]) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "cab_desk")
    lip(m, f, edge[::-1], "cab_desk", ROUND)
    strip(k, f)
    left_plate(k)
    drive(k, f)
    brakes(k, f)
    return f


def strip(k, f):
    """The row of switches in front of the main display, and two clips for paper [a] [b]."""
    m = k.base
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    g = f.view = k.sheet.region(4, 400, DRIVER - 0.205, AHEAD - 0.200, 0.445, 0.150)
    plate = [at(*q) for q in ((-0.192, -0.190), (0.222, -0.190), (0.226, -0.112), (0.188, -0.062), (-0.190, -0.062))]
    k.slab(m, f, rounded(plate, 0.004, 2), 0.0, 0.003, "black", layer=0)
    f = Frame(f(0, 0, 0.003), f.right, f.up, g)
    for q in ((-0.178, -0.074), (-0.178, -0.178), (0.015, -0.180), (0.205, -0.178), (0.176, -0.070)):
        g.screw(*at(*q))
    # Which doors are released
    u, v = at(-0.148, -0.118)
    knob(k, f, u, v, "switch_door_side", 0.0170)
    for a, b, s in ((-0.027, 0, "L"), (0.027, 0, "R"), (0, 0.0235, "0"), (0, -0.0290, "L+R")):
        g.text(s, u + a, v + b - 0.0025, 0.0070)
    doors(g.at(u, v - 0.043))
    y = -0.122
    row = [(-0.102, "switch_doors_close", "bar"), (-0.064, "switch_sand", "ball"), (-0.027, "switch_release", "bar"), (0.011, "switch_lamps", "bar"), (0.072, "switch_wiper", "bar"), (0.111, "switch_light", "bar")]
    for u, name, shape in row:
        u, v = at(u, y)
        toggle(k, f, u, v, name, shape)
        q = g.at(u, v - 0.0285)
        if name == "switch_doors_close":
            q.stroke([(-0.006, -0.005), (0.006, 0.005)], 0.0009)
            q.stroke([(-0.006, 0.005), (0.006, -0.005)], 0.0009)
            q.stroke([(-0.008, 0.0062), (0.008, 0.0062)], 0.0007)
        elif name == "switch_sand":
            wheel(q.at(-0.004, 0), 1.1)
            q.stroke([(0.004, 0.005), (0.012, 0.005)], 0.0008)
            q.stroke([(0.008, 0.005), (0.004, -0.004)], 0.0008)
        elif name == "switch_release":
            brake(q, True, 0.9)
        elif name == "switch_lamps":
            lamp_sign(q, 3)
            lamp_sign(g.at(u + 0.027, v + 0.010), 3, True)
            lamp_sign(g.at(u + 0.027, v - 0.006), 3)
        elif name == "switch_wiper":
            q.ring(0, -0.003, 0.0075, 0.0008, WHITE, 30, 150)
            q.stroke([(0, -0.004), (0.004, 0.003)], 0.0009)
        else:
            q.stroke([(-0.008, -0.005), (-0.008, 0.001), (-0.004, 0.006), (0.008, 0.006), (0.008, -0.005)], 0.0008, closed=True)
            q.ring(0.001, 0.001, 0.0018, 0.0007)
    for u, v, name, colour, s in ((0.158, -0.088, "button_call", "orange", "N"), (0.158, -0.128, "button_announce", "orange", "FIS"), (0.197, -0.130, "button_doors_open", "blue", "T")):
        button(k, f, *at(u, v), name, colour, lambda q, s=s: q.text(s, 0, -0.0033 if len(s) > 1 else -0.0040, 0.0075 if len(s) > 1 else 0.0105, INK), square=True)
    for u in (-0.107, 0.062):
        o = at(u, -0.204)
        c = lambda a, b, h: f(o[0] + a, o[1] + b, h - 0.003)
        block(m, c, (-0.041, -0.003, 0), (0.041, 0.013, 0.019), "sw_soft")
        block(m, c, (-0.041, -0.036, 0.0105), (0.041, 0.004, 0.0140), "sw_soft")
        m.cyl(c(-0.041, -0.037, 0.0105), c(0.041, -0.037, 0.0105), 0.0040, "sw_soft", 8)


def left_plate(k):
    """Train protection, current collector and main switch of the locomotive, along the left end of the desk. An estimate after [b] and [c]."""
    turn = math.radians(45)
    o = at(-0.619, -0.406)
    f = Frame(at3(o, DESK), (-C(turn), -S(turn), 0), (S(turn), -C(turn), 0))
    g = f.view = k.sheet.region(760, 400, -0.112, -0.080, 0.224, 0.160)
    k.slab(k.base, f, rounded(rect(-0.110, -0.077, 0.110, 0.077), 0.006, 2), 0.0, 0.003, "black", layer=0)
    f = Frame(f(0, 0, 0.003), f.right, f.up, g)
    for q in inset(rect(-0.110, -0.077, 0.110, 0.077), 0.011):
        g.screw(*q)
    button(k, f, -0.066, -0.016, "button_pzb_order", "black", signal, 0.0115, square=True)
    toggle(k, f, -0.016, -0.016, "switch_pzb_free", "bar")
    toggle(k, f, 0.036, -0.016, "switch_pzb_watchful", "ball")
    for u, s in ((-0.066, "1"), (-0.016, "2"), (0.036, "3")):
        g.text("LZB/PZB", u, -0.0450, 0.0062)
        g.text(s, u, -0.0535, 0.0066)
    toggle(k, f, -0.066, 0.046, "switch_pantograph", "tee")
    pantograph(g.at(-0.040, 0.050))
    toggle(k, f, -0.008, 0.046, "switch_main", "bar")
    q = g.at(0.015, 0.048)
    q.ring(0, -0.0045, 0.0011, 0.0008)
    q.ring(0, 0.0045, 0.0011, 0.0008)
    q.stroke([(0.0005, -0.0035), (0.0042, 0.0032)], 0.0009)
    toggle(k, f, 0.050, 0.046, "switch_horn", "ribbed")
    horn(g.at(0.073, 0.052), True)
    horn(g.at(0.073, 0.038), False)
    # A blank cover beside it, where other vehicles have the lever for the automatic drive [a]
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    p = rounded([at(*q) for q in ((-0.462, -0.345), (-0.392, -0.345), (-0.392, -0.237), (-0.462, -0.237))], 0.002, 1)
    f.view = k.sheet.region(1150, 400, DRIVER - 0.465, AHEAD - 0.348, 0.076, 0.114)
    f.view.fill(p, COLOURS["slate"])
    k.slab(k.base, f, p, 0.0, 0.002, "slate", layer=0)


def drive(k, f):
    """The direction, and the lever for traction [a]."""
    m = k.base
    u, v = at(-0.250, -0.133)
    room.flat(m, lambda a, b, h=0.0: f(u + a, v + b, h), circle(0, 0, 0.036, 28), 0.0022, "sw_steel")
    m.lathe([(0.0360, 0.0), (0.0360, 0.0022)][::-1], "sw_steel", f(u, v), f.out, 28)
    r = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    g = r.view = k.sheet.region(1300, 400, u - 0.040, v - 0.040, 0.080, 0.080)
    g.disc(u, v, 0.0385, COLOURS["steel"])
    p = k.part("switch_direction", f.stand(u, v))
    p.lathe([(0.0265, 0.0022), (0.0262, 0.016), (0.0245, 0.0205), (0.0230, 0.021)], "sw_black", f(u, v), f.out, 24, 40)
    g.disc(u, v, 0.0236, COLOURS["black"])
    # R 0 M V are on the knob itself, around its front half.
    for a, s in ((58, "R"), (100, "0"), (138, "V")):
        w = math.radians(a)
        g.at(u - 0.0165 * C(w), v + 0.0165 * S(w), 90 - a).text(s, 0, -0.0035, 0.0085)
    k.plate(p, r, circle(u, v, 0.0232, 24), 0.0212, layer=None)
    # A mark on the ring shows which letter counts.
    w = math.radians(100)
    q = Frame(f(u - 0.0313 * C(w), v + 0.0313 * S(w)), f.right, f.up)
    room.flat(m, lambda a, b, h=0.0: q(a, b, h), circle(0, 0, 0.0030, 8), 0.0028, "sw_white")
    for a, b in ((-0.052, 0.013), (0.052, -0.002), (0.018, -0.052)):
        room.screw(m, lambda c, d, h=0.0: f(u + a + c, v + b + d, h), 0, 0, 0.0055, "sw_soft")
    # The slot has a narrow black rim.
    u, v = at(-0.300, -0.2925)
    r = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    r.view = k.sheet.region(1440, 400, u - 0.034, v - 0.066, 0.068, 0.132)
    k.slab(m, r, rounded(rect(u - 0.0205, v - 0.0590, u + 0.0310, v + 0.0590), 0.003, 2), 0.0, 0.002, "black", layer=0)
    g = r.view
    g.fill([(u + 0.0205, v - 0.030), (u + 0.0275, v + 0.044), (u + 0.0205, v + 0.044)])
    g.text("0", u + 0.0243, v - 0.0450, 0.0075)
    lever_big(k, Frame(r(0, 0, 0.0), r.right, r.up, r.view), u, v, "lever_power", "cone", r=0.060, deep=0.022, stick=0.040, rod=0.0105)


def brakes(k, f):
    """Train brake and electric brake side by side, the key, the direct brake and a white switch at the right [a]."""
    m = k.base
    dark = (0.012, 0.012, 0.012)
    r = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    u0, v0 = at(0.170, -0.365)
    g = r.view = k.sheet.region(1570, 400, u0, v0, 0.210, 0.175)
    for u, name, grip, marks in ((0.232, "lever_brake", "ball", ((0.058, "FÜ"), (0.033, "F"), (0.016, "1"), (-0.048, "VB"), (-0.063, "SB"))), (0.338, "lever_dynamic", "fork", ((0.040, "0"), (0.016, "1"), (-0.052, "VB")))):
        u, v = at(u, -0.278)
        k.slab(m, r, rounded(rect(u - 0.0435, v - 0.0790, u + 0.0195, v + 0.0790), 0.003, 2), 0.0, 0.002, "black", layer=0)
        for y, s in marks:
            g.stroke([(u - 0.0245, v + y), (u - 0.0185, v + y)], 0.0010)
            g.text(s, u - 0.0265, v + y - 0.0025, 0.0068, align=1)
        low, high = marks[-1][0], marks[-2][0]
        g.fill([(u - 0.0245, v + 0.010), (u - 0.0185, v + 0.010), (u - 0.0185, v - 0.040), (u - 0.0315, v - 0.040)])
        lever_big(k, r, u, v, name, grip, r=0.086, deep=0.042, w=0.0145, stick=0.078 if grip == "ball" else 0.092, rod=0.0065 if grip == "ball" else 0.0075)
    # The key, and a button in a white ring
    s = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    a, b = at(0.405, -0.450)
    g = s.view = k.sheet.region(1930, 400, a, b, 0.190, 0.170)
    u, v = at(0.440, -0.316)
    m.lathe([(0.0250, 0), (0.0245, 0.0025), (0.0160, 0.0040), (0.0160, 0.0030), (0.0150, 0.0026)], "sw_steel", f(u, v), f.out, 24, 40)
    p = k.part("lock_key", f.stand(u, v))
    p.lathe([(0.0150, 0.0026), (0.0145, 0.0060), (0.0100, 0.0065), (0.0100, 0.0070), (0.0, 0.0070)], "sw_steel", f(u, v), f.out, 18, 30)
    c = lambda a, b, h: f(u + a, v + b, h)
    block(p, c, (-0.0011, -0.0062, 0.0065), (0.0011, 0.0062, 0.0074), "sw_dark")
    # The key is drawn in the lock. While it is out it waits below the desk, where nobody sees it.
    p = k.part("switch_key", f.stand(u, v))
    block(p, c, (-0.0009, -0.0045, 0.0070), (0.0009, 0.0045, 0.020), "sw_steel")
    for a, b in (((-0.0022, -0.0115, 0.019), (0.0022, 0.0115, 0.034)), ((-0.0022, -0.0085, 0.034), (0.0022, 0.0085, 0.0385))):
        block(p, c, a, b, "sw_soft")
    u, v = at(0.402, -0.352)
    m.lathe([(0.0205, 0), (0.0200, 0.0030), (0.0135, 0.0042), (0.0130, 0.002)], "sw_ring", f(u, v), f.out, 22, 40)
    t = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    t.view = k.sheet.region(2260, 400, u - 0.015, v - 0.015, 0.030, 0.030)
    t.view.disc(u, v, 0.014, COLOURS["soft"])
    t.view.text("P", u, v - 0.0048, 0.0135)
    p = k.part("button_parking", f.stand(u, v))
    k.slab(p, t, circle(u, v, 0.0120, 16), 0.0015, 0.0062, "soft", layer=None)
    k.part("lamp_parking", f.stand(u, v)).lathe([(0.0133, 0.0040), (0.0130, 0.0052), (0.0122, 0.0052), (0.0120, 0.003)], "sw_white", f(u, v), f.out, 18, 60)
    # Direct brake
    u, v = at(0.487, -0.398)
    k.slab(m, s, rounded(rect(u - 0.0140, v - 0.0385, u + 0.0140, v + 0.0385), 0.003, 2), 0.0, 0.0018, "black", layer=0)
    lever_big(k, s, u, v, "lever_direct", "small", r=0.040, deep=0.0195, w=0.0105, stick=0.075, rod=0.0050)
    # Lamps for reading the timetable
    u, v = at(0.560, -0.392)
    k.slab(m, s, rounded(rect(u - 0.024, v - 0.0125, u + 0.024, v + 0.0125), 0.002, 1), 0.0, 0.0018, "black", layer=0)
    toggle_white(k, s, u - 0.004, v, "switch_reading")


def toggle_white(k, f, u, v, name):
    p = k.part(name, f.stand(u, v, 0.0))
    p.lathe([(0.0062, 0.0018), (0.0060, 0.012), (0.0068, 0.020), (0.0072, 0.031), (0.0055, 0.0355), (0, 0.0365)], "sw_white", f(u, v), f.out, 12, 40)


# ---- The hood over the panels

def hood(k):
    """A blue dome from the panels towards the windscreen, with a smooth edge that hangs over the panels most where they meet [a]."""
    m = k.base
    mid = [(np.array(a) + b) / 2 for a, b in zip(HEADS, HEADS[1:])]
    away = [np.array([-e[1], e[0]]) for e in (unit(np.array(b) - a) for a, b in zip(FEET, FEET[1:]))]
    ends = [HEADS[0] + (HEADS[0] - HEADS[1]) * 0.03, HEADS[-1] + (HEADS[-1] - HEADS[-2]) * 0.03]
    points = [ends[0]] + [q - w * d for q, w, d in zip(mid, away, (0.010, 0.012, 0.026, 0.010, 0.010))] + [ends[1]]
    curve = spline(points)
    n = 44
    p = np.array([curve(t) for t in np.linspace(0, 1, n)])
    d = np.gradient(p, axis=0)
    w = np.stack([-d[:, 1], d[:, 0]], 1)
    w /= np.linalg.norm(w, axis=1, keepdims=True)
    z = TOP
    # How far from the edge, and how high: a round crest, and then a slope down to the windscreen [d]
    profile = [(0.060, -0.004), (0.014, -0.004), (0.004, 0.003), (0.0, 0.016), (0.005, 0.030), (0.018, 0.040), (0.040, 0.044), (0.080, 0.040), (0.150, 0.018), (0.260, -0.034), (0.380, -0.094), (0.500, -0.154), (0.600, -0.204), (0.604, SHELF - z - 0.004)]
    end = profile[-1][0]
    # As far as the lining: less at its ends than in the middle
    ring = room.around(SHELF + 0.10)
    far = []
    for q, v in zip(p, w):
        a = 0.10
        while a < 0.80 and inside(tuple(q + v * a), ring):
            a += 0.005
        far.append((a + 0.012) / end)
    P = np.array([[at3(q + v * a * (s if a > 0.02 else 1), z + h) for a, h in profile] for q, v, s in zip(p, w, far)])
    i = n // 2
    m.grid(P, "cab_hood", flip=np.cross(P[i + 1][7] - P[i][7], P[i][8] - P[i][7])[2] < 0)
    # Both ends are closed, together with the panels below them.
    for i, foot, side in ((0, FEET[0], -1), (n - 1, FEET[-1], 1)):
        o, e = p[i], w[i]
        flat_ = lambda a, h: at3(o + e * a, h)
        s = far[i]
        reach = float((np.array(foot) - o) @ e)
        line = [(reach, DESK), (0.012, z - 0.004)] + [(a * (s if a > 0.02 else 1), z + h) for a, h in profile[2:]] + [(end * s, DESK)]
        out = V(-d[i][0], -d[i][1], 0) * side
        pts, tris = triangulate(line)
        for t in tris:
            q = np.array([flat_(*pts[j]) for j in t])
            m.add(q if newell(q) @ out > 0 else q[::-1], "cab_hood")
        # What is between the panel's end and this plane
        a, b = at3(foot, DESK), at3(HEADS[0 if i == 0 else -1], z)
        q = np.array([a, flat_(reach, DESK), flat_(0.012, z - 0.004), b])
        m.add(q if newell(q)[1] > 0 else q[::-1], "sw_slate")
    # Outlets for warm air along the windscreen [d], and the aerial of the radio
    for x in np.linspace(-0.42, 0.42, 6):
        # Between two columns of the slope, so that they are evenly spaced
        c = (P[:, 11] + P[:, 12]) / 2
        i = next(i for i in range(n - 1) if (c[i][0] - x) * (c[i + 1][0] - x) <= 0)
        up = unit(np.cross(P[i][12] - P[i][11], P[i + 1][11] - P[i][11]))
        c = c[i] + (c[i + 1] - c[i]) * (x - c[i][0]) / (c[i + 1][0] - c[i][0])
        m.lathe([(0.034, -0.002), (0.033, 0.006), (0.027, 0.008), (0.025, 0.003), (0, 0.003)], "sw_soft", c, up if up[2] > 0 else -up, 16, 40)
    i = round(0.80 * (n - 1))
    c = P[i][7]
    m.lathe([(0.0080, -0.002), (0.0075, 0.022), (0.0030, 0.026), (0.0016, 0.030), (0.0012, 0.33)], "sw_soft", c, (0, 0, 1), 8, 40)


def shelf(k):
    """Between the hood and the windscreen, and on both sides of the desk, there is a light shelf below the windows."""
    m = k.base
    ring = room.around(SHELF)
    back = [tuple(q) for q in mitre(FEET, LEAN * max(SHELF - DESK, 0) / HIGH)]
    y0, y1 = FEET[-1][1] - 0.004, FEET[0][1] - 0.004
    # From above: along the front from the right wall to the left one, then back behind the panels
    line = [q for q in ring if q[1] > (y0 if q[0] > 0 else y1) + 0.002]
    right, left = (line[0][0], y0), (line[-1][0], y1)
    if line[0][0] < line[-1][0]:
        right, left = left, right
    outline = [right] + line + [left] if (line[0][0] > 0) == (right[0] > 0) else [left] + line + [right]
    if outline[0][0] > 0:
        outline = outline + back
    else:
        outline = outline + back[::-1]
    pts, tris = triangulate(outline)
    for t in tris:
        q = np.array([at3(pts[i], SHELF) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "cab_hood")
    # Its front on both sides, down to the floor, with a round edge
    for a, b in ((back[0], left), (back[-1], right)):
        q = np.array([at3(a, FLOOR), at3(b, FLOOR), at3(b, SHELF), at3(a, SHELF)])
        m.add(q if newell(q)[1] > 0 else q[::-1], "cab_slate")
        n = 0.012
        m.tube([at3((a[0], a[1]), SHELF - n * 0.2), at3((b[0], b[1]), SHELF - n * 0.2)], n, "sw_silver", 8, caps=False)


# ---- Below the desk

def below(k):
    m, P = k.base, at3
    low = DESK - 0.135
    line = [at(u, front(u) - 0.02 + 0.045) for u in np.linspace(0.86, -0.83, 24)] + [at(-0.86, -0.42), at(-0.60, 0.13), at(0.62, 0.13), at(0.89, -0.46)]
    pts, tris = triangulate(line)
    for t in tris:
        q = np.array([P(pts[i], low - 0.003) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "cab_kick")
    e = lambda u: front(u) + 0.075
    # Two cupboards carry the desk.
    feet = [[at(-0.865, e(-0.865)), at(-0.385, e(-0.385)), at(-0.345, -0.10), at(-0.345, 0.12), at(-0.865, 0.12)],
            [at(0.455, 0.12), at(0.455, -0.10), at(0.500, e(0.50)), at(0.890, e(0.89)), at(0.890, 0.12)]]
    for foot in feet:
        c = ccw(foot)
        for a, b in zip(c, c[1:] + c[:1]):
            n = np.array([b[1] - a[1], a[0] - b[0]])
            q = np.array([P(a, FLOOR), P(b, FLOOR), P(b, low), P(a, low)])
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "cab_slate")
            q = np.array([P(a, FLOOR), P(b, FLOOR), P(b, FLOOR + 0.07), P(a, FLOOR + 0.07)]) + V(-n[0], -n[1], 0) / np.linalg.norm(n) * 0.004
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "cab_kick")
    a, b = at(-0.345, 0.115), at(0.455, 0.115)
    m.add([P(a, FLOOR), P(b, FLOOR), P(b, low), P(a, low)], "cab_slate")
    # Doors of the cupboards
    for (a, b) in ((feet[0][0], feet[0][1]), (feet[1][2], feet[1][3])):
        a, b = P(a, FLOOR), P(b, FLOOR)
        f = Frame(a, b - a, (0, 0, 1))
        wide = float(np.linalg.norm(b - a))
        room.leaf(m, lambda p, q, h=0.0: f(p, q, h), rect(0.035, 0.105, wide - 0.035, low - FLOOR - 0.030, 0.012, 2), 0.012, "cab_slate", 0.004)
        m.lathe([(0.013, 0.012), (0.013, 0.018), (0, 0.019)], "sw_soft", f(wide - 0.070, 0.44), f.out, 12)
        if f(0, 0)[0] < 0:
            # The emergency valve of the brake is on the right one.
            c, d = (0.11, 0.40), lambda p, q, h=0.0: f(0.11 + p, 0.40 + q, h)
            m.lathe([(0.042, 0.012), (0.040, 0.016), (0.022, 0.019), (0.020, 0.050), (0.013, 0.052), (0.013, 0.070)], "sw_dark", f(*c), f.out, 18, 40)
            v = k.part("valve_emergency", f.stand(*c))
            v.lathe([(0.013, 0.060), (0.036, 0.068), (0.040, 0.076), (0.038, 0.084), (0, 0.086)], "sw_red", f(*c), f.out, 24, 40)
            for s in (-1, 1):
                q = [d(0, 0, 0.0868), d(s * 0.030, 0.013, 0.0868), d(s * 0.030, -0.013, 0.0868)]
                v.add(q if newell(np.array(q)) @ f.out > 0 else q[::-1], "sw_white")
    # Where the feet stand: a sloping plate with the vigilance device and a second bar
    u0, u1, v0, v1 = -0.335, 0.445, -0.300, 0.112
    z0, z1 = FLOOR + 0.045, FLOOR + 0.185
    m.add([P(at(u0, v0), z0), P(at(u1, v0), z0), P(at(u1, v1), z1), P(at(u0, v1), z1)], "cab_floor")
    m.add([P(at(u0, v0), FLOOR), P(at(u1, v0), FLOOR), P(at(u1, v0), z0), P(at(u0, v0), z0)], "cab_floor")
    m.tube([P(at(u0, v0), z0 - 0.001), P(at(u1, v0), z0 - 0.001)], 0.004, "sw_steel", 6)
    f = Frame(P(at(0, v0), z0), (-1, 0, 0), P(at(0, v1), z1) - P(at(0, v0), z0))
    f.o = f.o + f.right * -DRIVER * 0
    for name, u, v, wide, long, axis in (("pedal_sifa", -0.020, 0.215, 0.125, 0.030, 0), ("pedal_right", 0.240, 0.190, 0.022, 0.080, 1)):
        block(m, lambda a, b, h: f(u + a, v + b, h), (-wide - 0.012, -long - 0.016, 0.0), (wide + 0.012, long + 0.016, 0.003), "sw_soft")
        p = k.part(name, f.stand(u, v - long, 0.006))
        c = lambda a, b, h: f(u + a, v + b, h)
        block(p, c, (-wide, -long, 0.034), (wide, long, 0.040), "sw_steel")
        for s in (-1, 1):
            block(p, c, (-wide, s * long - 0.002, 0.008) if axis == 0 else (s * wide - 0.002, -long, 0.008), (wide, s * long + 0.002, 0.036) if axis == 0 else (s * wide + 0.002, long, 0.036), "sw_steel")


def build(shift):
    """Everything of the cab: what stands still, the parts as (name, shape, place), and the picture of the panels. `shift`: along the coach."""
    k = Kit()
    wall(k)
    desk(k)
    hood(k)
    shelf(k)
    below(k)
    room.build(k)
    base_, parts = k.finish()
    m = move(0, shift, 0)
    flat = [Mesh().extend(f, m) for f in k.flat]
    return Mesh().extend(base_, m), [(n, p, m @ place) for n, p, place in parts], k.sheet, flat
