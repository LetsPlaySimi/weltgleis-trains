"""The driver's cab, made after photos on Wikimedia Commons. There is only one small picture of a cab of the class 245, in the maker's
presentation [2] of ../../vehicles/class-245/physics.json. It shows the desk of the class 186, which was measured in
"Lokbaureihe 186 Führerraumbedienpult 2012 01 18.jpg": the known size of its displays (10.4 inches) gave the camera, the camera gave the
places of everything else, good to about 2 cm. The left end is from "TRAXX-locomotief van binnen.jpg", the shapes of the switches from
"2013-09-15 12-08-11 E 146 PZB Taster.jpg", the panel beside the side window from "L08 855 Bf Leipzig Hbf, Führerstand 188 045.jpg".
No names of makers, and nearly no words: the signs are pictures, as in the real one.

u is to the right of the driver (-x), v forwards (-y). What moves is a part of its own with its pivot as origin.
"""
import math
import numpy as np
from mathutils import Matrix
import body
import room
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, SCALE, WHITE, Sheet

HIGH, LEAN = TOP - DESK, 0.148  # of the panels with the displays: they lean by 31 degrees
S, C = math.sin, math.cos


def at(u, v):
    """A place on the desk from the middle of the main display's lower edge, as it was measured, in the vehicle."""
    return DRIVER + u, DISPLAY + v


# The line where the panels stand on the desk, from the left wall to the right one
FEET = [(-1.355, 8.025), at(-1.10, -0.255), at(-0.809, -0.467), at(-0.523, -0.159), at(-0.225, -0.032), at(0.199, -0.032), at(0.665, -0.253), (1.355, 7.970)]
RADIO, TECHNICAL, MAIN, TIMETABLE = 2, 3, 4, 5  # which piece of this line has which display
# The edge of the driver's desk from the right wall to its left end
EDGE = [(1.355, 7.850), at(0.656, -0.443), at(0.539, -0.460), at(0.428, -0.457), at(0.357, -0.426), at(0.204, -0.373), at(0.031, -0.319), at(-0.143, -0.307), at(-0.338, -0.346), at(-0.508, -0.418), at(-0.595, -0.472)]
TIP = at(-0.727, -0.379)
INK = (0.10, 0.10, 0.10)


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
    m.add([f(u - w / 2, v - h / 2, up), f(u + w / 2, v - h / 2, up), f(u + w / 2, v + h / 2, up), f(u - w / 2, v + h / 2, up)], "screen", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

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



def engine(q, s=1.0):
    """An engine block with its shaft."""
    q.stroke([(-0.0050 * s, -0.0035 * s), (0.0050 * s, -0.0035 * s), (0.0050 * s, 0.0020 * s), (0.0030 * s, 0.0020 * s), (0.0030 * s, 0.0042 * s), (-0.0030 * s, 0.0042 * s), (-0.0030 * s, 0.0020 * s), (-0.0050 * s, 0.0020 * s)], 0.0008, closed=True)
    q.stroke([(0.0050 * s, -0.0008 * s), (0.0078 * s, -0.0008 * s)], 0.0010)
    q.stroke([(-0.0050 * s, -0.0008 * s), (-0.0070 * s, -0.0008 * s)], 0.0010)


def fan(q, s=1.0, colour=WHITE):
    for a in range(0, 360, 120):
        q.at(0, 0, a + 20).fill([(0, 0), (0.0035 * s, 0.0016 * s), (0.0056 * s, 0.0010 * s), (0.0054 * s, -0.0008 * s)], colour)


# ---- Switches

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


# ---- Displays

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
    x0, x1, y0, y1 = (-0.157, 0.158, -0.028, 0.186) if other else (-0.150, 0.150, -0.026, 0.217)
    up = 0.013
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
    screen(k, f, u, v + h / 2, w - 0.0012, h - 0.0012, f"screen_{id}", 0.0085)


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


# ---- The panels with the displays

def mitre(line, d):
    """The same line, d further away from the driver."""
    line = np.array(line)
    away = [np.array([-e[1], e[0]]) for e in (unit(b - a) for a, b in zip(line, line[1:]))]
    out = [line[0] + away[0] * d]
    for i in range(1, len(line) - 1):
        s = away[i - 1] + away[i]
        out.append(line[i] + s * d / (1 + away[i - 1] @ away[i]))
    return np.array(out + [line[-1] + away[-1] * d])


HEADS = mitre(FEET, LEAN)
# At its left end the wall with the displays is cut nearly upright, so that the receiver has a place there.
_e = unit(np.array(FEET[RADIO + 1]) - FEET[RADIO])
HEADS[RADIO] = np.array(FEET[RADIO]) + np.array([-_e[1], _e[0]]) * LEAN + _e * 0.030
at3 = lambda q, z: V(-q[0], -q[1], z)


def wall(k):
    """All pieces from wall to wall: dark ones with the displays, and beside them the light sides of the desk."""
    frames, x = {}, 4
    for i in range(len(FEET) - 1):
        a, b, c, d = at3(FEET[i], DESK), at3(FEET[i + 1], DESK), at3(HEADS[i + 1], TOP), at3(HEADS[i], TOP)
        if i not in (RADIO, TECHNICAL, MAIN, TIMETABLE):
            k.base.add([a, b, c, d], "hood")
            continue
        f = Frame(a, b - a, d - a)
        quad = [(float((p - a) @ f.right), float((p - a) @ f.up)) for p in (a, b, c, d)]
        lo, wide = min(q[0] for q in quad), max(q[0] for q in quad) - min(q[0] for q in quad)
        f.view = k.sheet.region(x, 4, lo, 0, wide, quad[2][1])
        x += math.ceil(wide * SCALE) + 8
        f.view.fill(quad, COLOURS["slate"])
        k.plate(k.base, f, quad, 0.0)
        frames[i] = f
        # A strip of metal at the joint
        if i > RADIO:
            k.base.tube([a + f.out * 0.0004, d + f.out * 0.0004], 0.0016, "sw_steel", 4, caps=False)
    f = frames[RADIO]
    radio(k, f, 0.254, 0.061)
    handset(k, f)
    f = frames[TECHNICAL]
    display(k, f, 0.1695, 0.062, "tdd", ("1", "2", "3", "4"))
    f = frames[MAIN]
    m = 0.225
    display(k, f, m, 0.062, "ccd", ("1", "3"))
    button(k, f, m - 0.186, 0.227, "button_call", "yellow", lambda q: q.text("N", 0, -0.0040, 0.0115, INK), square=True)
    button(k, f, m - 0.186, 0.173, "button_override", "blue", lambda q: q.text("Ü", 0, -0.0045, 0.0120), square=True)
    button(k, f, m + 0.184, 0.227, "button_fault", "white", lambda q: (q.ring(0, 0, 0.0050, 0.0008, INK), q.stroke([(-0.0045, -0.0050), (0.0045, 0.0050)], 0.0009, INK)), square=True)
    button(k, f, m + 0.184, 0.173, "button_fire", "red", lambda q: q.ring(0, 0, 0.0055, 0.0010, (0.45, 0.01, 0.01)), square=True)
    for u, v in ((m - 0.186, 0.036), (m + 0.180, 0.036), (m + 0.182, 0.262), (m - 0.180, 0.262)):
        f.view.screw(u, v)
    f = frames[TIMETABLE]
    m = 0.196
    display(k, f, m, 0.062, "table", (), True)
    gauge(k, f, m + 0.213, 0.182, 0.0330, "cylinder", 10, (("needle_cylinder", "red"),))
    gauge(k, f, m + 0.213, 0.080, 0.0480, "pipe", 10, (("needle_pipe", "red"),))
    button(k, f, m + 0.200, 0.252, "button_gauges", "white", lambda q: (q.ring(0, 0, 0.0045, 0.0008, INK), q.stroke([(0, 0), (0.0025, 0.0028)], 0.0008, INK)))
    q = f.view.at(m + 0.213, 0.1385)
    brake(q.at(-0.008, 0.0), False, 0.8)
    q.stroke([(0.004, -0.005), (0.010, 0.005)], 0.0007)
    for u, v in ((m + 0.180, 0.024), (m + 0.262, 0.024), (m + 0.262, 0.262)):
        f.view.screw(u, v)
    # Where the wall stands on the desk there is a strip of metal.
    line = mitre(FEET, -0.006)
    far = mitre(FEET, -0.0005)
    for i in (TECHNICAL, MAIN, TIMETABLE):
        k.base.add([at3(line[i], DESK + 0.0042), at3(line[i + 1], DESK + 0.0042), at3(far[i + 1], DESK + 0.0042), at3(far[i], DESK + 0.0042)], "sw_silver")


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


def handset(k, f):
    """The receiver of the radio in its holder at the left end, with a coiled cable over the gap beside the desk."""
    m, u = k.base, 0.0
    a = math.radians(8)
    f = Frame(f(0.045, 0.0), f.right * C(a) + f.up * -S(a), f.up * C(a) + f.right * S(a))
    b = lambda a, c: block(m, lambda x, y, h: f(x, y, h), a, c, "sw_soft")
    b((u - 0.030, 0.030, 0.0), (u + 0.030, 0.258, 0.014))
    b((u - 0.026, 0.196, 0.014), (u + 0.026, 0.254, 0.034))
    b((u - 0.026, 0.050, 0.014), (u + 0.026, 0.100, 0.030))
    g = lambda y, h: f(u, y, h)
    # Two shells joined by a slightly bent handle, wider than thick
    path = [(0.036, 0.034), (0.046, 0.050), (0.075, 0.061), (0.110, 0.066), (0.150, 0.068), (0.190, 0.066), (0.225, 0.061), (0.252, 0.050), (0.262, 0.034)]
    half = [0.018, 0.028, 0.029, 0.022, 0.020, 0.022, 0.029, 0.028, 0.018]
    rows = []
    for (y, h), w in zip(path, half):
        t = [(w * C(a), 0.013 * S(a)) for a in np.arange(12) * math.pi / 6]
        rows.append([f(u + p, y, h + q) for p, q in t])
    P = np.array(rows)
    m.grid(P, "sw_black", closed_v=True, flip=np.cross(P[4][0] - P[3][0], P[3][1] - P[3][0]) @ (P[3][0] - P[3].mean(0)) < 0)
    for r, s in ((rows[0], -1), (rows[-1], 1)):
        m.add(r if newell(np.array(r)) @ f.up * s > 0 else r[::-1], "sw_black")
    lies = lambda a, c, h: at3(at(a, c), DESK + h)
    coil = spline([g(0.040, 0.030), g(0.010, 0.032), lies(-0.700, -0.455, 0.018), lies(-0.640, -0.540, 0.016), lies(-0.585, -0.590, 0.010), lies(-0.572, -0.560, 0.008), lies(-0.630, -0.490, 0.012), lies(-0.690, -0.425, 0.020), lies(-0.722, -0.392, 0.036)])
    turns = 72
    p = []
    for i in range(turns * 4 + 1):
        t = i / (turns * 4)
        c, d = coil(t), unit(coil(min(t + 0.01, 1)) - coil(max(t - 0.01, 0)))
        a = unit(np.cross(d, V(0, 0, 1)))
        w = 2 * math.pi * i / 4
        p.append(c + (a * C(w) + np.cross(d, a) * S(w)) * 0.0078)
    m.tube(p, 0.0026, "sw_soft", 3, caps=False)


# ---- The desk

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


ROUND = [(0.0, 0.0), (0.012, -0.003), (0.022, -0.012), (0.026, -0.026), (0.010, -0.128), (0.002, -0.137), (-0.080, -0.139)]


def desk(k):
    m = k.base
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    curve = spline(EDGE)
    edge = [tuple(curve(t)) for t in np.linspace(0, 1, 46)]
    a, b = np.array(edge[-1]), np.array(TIP)
    # Round the left corner to the end below the radio
    c = a + unit(a - np.array(edge[-2])) * 0.020
    edge += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * (c + unit(b - c) * 0.022)) for t in (0.25, 0.5, 0.75, 1.0)] + [tuple(c + (b - c) * t) for t in (0.6, 1.0)]
    whole = edge + [FEET[RADIO + 1], FEET[RADIO + 2], FEET[MAIN + 1], FEET[TIMETABLE + 1], FEET[TIMETABLE + 2]]
    pts, tris = triangulate(whole)
    for t in tris:
        q = np.array([f(*pts[i]) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "desk")
    lip(m, f, edge[::-1], "desk", ROUND)
    left = f.view = k.sheet.region(4, 510, DRIVER - 0.735, DISPLAY - 0.480, 0.545, 0.445)
    plate = [at(*q) for q in ((-0.712, -0.386), (-0.516, -0.176), (-0.222, -0.049), (-0.203, -0.046), (-0.208, -0.318), (-0.250, -0.322), (-0.290, -0.333), (-0.365, -0.359), (-0.440, -0.392), (-0.520, -0.429), (-0.596, -0.467))]
    k.plate(m, f, plate, 0.003)
    for q in ((-0.700, -0.386), (-0.592, -0.454), (-0.218, -0.306), (-0.216, -0.060), (-0.440, -0.380), (-0.525, -0.198)):
        left.screw(*at(*q))
    left_plate(k, f)
    f2 = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    right = f2.view = k.sheet.region(920, 510, DRIVER + 0.185, DISPLAY - 0.440, 0.470, 0.400)
    plate = [at(*q) for q in ((0.226, -0.057), (0.6290, -0.2485), (0.634, -0.429), (0.530, -0.428), (0.422, -0.417), (0.330, -0.388), (0.262, -0.357), (0.197, -0.337))]
    k.plate(m, f2, plate, 0.003)
    for q in ((0.210, -0.332), (0.424, -0.405), (0.624, -0.418), (0.618, -0.256), (0.238, -0.076)):
        right.screw(*at(*q))
    right_plate(k, f2)
    # Two clips for paper in front of the main display, and screws of the light part between the plates
    for u in (-0.100, 0.085):
        o = at(u, -0.052)
        for p, q in (((-0.043, -0.004, 0), (0.043, 0.012, 0.022)), ((-0.043, -0.032, 0.0125), (0.043, 0.004, 0.0165))):
            block(m, lambda a, b, h: f(o[0] + a, o[1] + b, h), p, q, "sw_soft")
        m.cyl(f(o[0] - 0.043, o[1] - 0.033, 0.0125), f(o[0] + 0.043, o[1] - 0.033, 0.0125), 0.0045, "sw_soft", 8)
    for q in ((-0.190, -0.306), (-0.190, -0.060), (0.183, -0.335), (0.200, -0.110)):
        room.screw(m, lambda a, b, h=0.0: f(a, b, h), *at(*q), 0.0055, "sw_soft")
    return f


def left_plate(k, f):
    g = f.view
    # Train protection
    turn = 47
    for u, v, name, shape in ((-0.640, -0.372, None, None), (-0.607, -0.338, "switch_pzb_free", "bar"), (-0.574, -0.303, "switch_pzb_watchful", "ball")):
        u, v = at(u, v)
        if shape:
            toggle(k, f, u, v, name, shape, turn)
        else:
            button(k, f, u, v, "button_pzb_order", "black", signal, 0.0115, square=True, angle=turn)
        q = g.at(u, v, turn)
        q.text("LZB/PZB", 0, -0.0290, 0.0062)
        q.text({None: "1", "bar": "2", "ball": "3"}[shape], 0, -0.0370, 0.0062)
    # Sand, horn, headlamps
    for u, v, name, shape, draw in ((-0.541, -0.268, "switch_sand", "tee", None), (-0.509, -0.234, "switch_horn", "ribbed", None), (-0.476, -0.200, "switch_lamps", "bar", None)):
        u, v = at(u, v)
        turn = 40 if name != "switch_lamps" else 30
        toggle(k, f, u, v, name, shape, turn)
        q = g.at(u, v, turn)
        if name == "switch_sand":
            s = q.at(0, -0.0290)
            wheel(s, 1.1)
            s.stroke([(0.005, 0.001), (0.008, 0.006), (0.012, 0.006), (0.009, 0.001)], 0.0008)
        elif name == "switch_horn":
            horn(q.at(-0.003, -0.0285), True)
            horn(q.at(0.022, 0.012), False)
        else:
            lamp_sign(q.at(0.001, -0.0285), 3)
            lamp_sign(q.at(0.023, 0.010), 3, True)
    # Lamps at the front, and light in the cab
    for u, v, name in ((-0.440, -0.172, "switch_signal_lamps"), (-0.400, -0.155, "switch_light")):
        u, v = at(u, v)
        toggle(k, f, u, v, name, "bar", 23)
        q = g.at(u, v, 23).at(0, -0.0290)
        if name == "switch_light":
            q.stroke([(-0.008, -0.005), (-0.008, 0.001), (-0.004, 0.006), (0.008, 0.006), (0.008, -0.005)], 0.0008, closed=True)
            q.ring(0.001, 0.001, 0.0018, 0.0007)
        else:
            q.ring(-0.004, 0, 0.0030, 0.0008)
            q.disc(0.005, 0, 0.0030)
    # Speed for the automatic drive
    u, v = at(-0.388, -0.268)
    lever(k, f, u, v, "lever_afb", "star")
    for y, s in ((0.043, "V max"), (-0.052, "0")):
        g.text(s, u + 0.027, v + y, 0.0080, align=0)
    g.fill([(u + 0.030, v - 0.036), (u + 0.041, v + 0.036), (u + 0.030, v + 0.036)])
    # Traction and electric brake
    u, v = at(-0.268, -0.232)
    lever(k, f, u, v, "lever_power", "ring")
    for y0, y1, colour, name, up in ((0.006, 0.054, (0.05, 0.22, 0.60), "T", True), (-0.054, -0.006, (0.86, 0.72, 0.06), "EB", False)):
        x = u + 0.037
        g.fill(rounded(rect(x - 0.014, v + y0, x + 0.014, v + y1), 0.003, 3), colour)
        wide, thin = (y1 - 0.013, y0 + 0.004) if up else (y0 + 0.013, y1 - 0.004)
        g.fill([(x - 0.009, v + thin), (x + 0.004, v + wide), (x - 0.009, v + wide)])
        g.text(name, x - 0.001, v + (y1 - 0.0100 if up else y0 + 0.0035), 0.0080)
    g.text("0", u + 0.037, v - 0.0030, 0.0080)
    # Direction
    for u, v, name, a in ((-0.343, -0.092, "forward", 90), (-0.345, -0.126, "neutral", None), (-0.345, -0.160, "reverse", -90)):
        draw = (lambda q, a=a: q.arrow(0, 0, a, 0.013, 0.0010, INK, 0.0042)) if a else lambda q: q.text("N", 0, -0.0036, 0.0100, INK)
        button(k, f, *at(u, v), f"button_{name}", "ring", draw, 0.0112, lamp=f"lamp_{name}")


def right_plate(k, f):
    g = f.view
    # Train brake: filling, running, service brake, emergency brake
    u, v = at(0.262, -0.240)
    lever(k, f, u, v, "lever_brake", "ring", 0.062)
    x = u - 0.036
    g.fill(rounded(rect(x - 0.0145, v - 0.068, x + 0.0145, v + 0.060), 0.003, 3), (0.86, 0.72, 0.06))
    dark = (0.13, 0.11, 0.02)
    for y, s in ((0.047, ">5 bar"), (0.032, "5 bar"), (-0.064, "SOS")):
        g.text(s, x, v + y, 0.0068, dark)
    g.fill([(x - 0.001, v + 0.024), (x + 0.0085, v - 0.050), (x - 0.0085, v - 0.050)], dark)
    # Power for the coaches, releasing the brake of the locomotive, equalising the brake pipe
    e = -25
    u, v = at(0.332, -0.142)
    knob(k, f, u, v, "switch_train_power", angle=e)
    q = g.at(u, v, e)
    q.text("0", -0.0235, 0.0060, 0.0075)
    q.text("I", 0.0235, 0.0060, 0.0075)
    s = q.at(0, -0.0270)
    s.stroke([(-0.010, -0.004), (-0.010, 0.004), (0.010, 0.004), (0.010, -0.004)], 0.0008, closed=True)
    s.stroke([(-0.0055, -0.0015), (-0.0035, 0.0015), (-0.0015, -0.0015), (0.0005, 0.0015), (0.0025, -0.0015), (0.0045, 0.0015)], 0.0007)
    u, v = at(0.374, -0.166)
    button(k, f, u, v, "button_release", "ring", lambda q: brake(q, True, 0.75), angle=e)
    u, v = at(0.411, -0.184)
    button(k, f, u, v, "button_overcharge", "ring", lambda q: q.text("+5", 0, -0.0030, 0.0078, INK), angle=e)
    # Brake of the locomotive alone
    u, v = at(0.452, -0.315)
    lever(k, f, u, v, "lever_direct", "wide")
    brake(g.at(u - 0.036, v + 0.040), True, 0.95)
    brake(g.at(u - 0.036, v - 0.040), False, 0.95)
    g.fill([(u - 0.036, v + 0.026), (u - 0.0305, v - 0.026), (u - 0.0415, v - 0.026)])
    # Parking brake, compressor, engines
    u, v = at(0.500, -0.228)
    button(k, f, u, v, "button_parking", "white", lambda q: (q.ring(0, 0, 0.0068, 0.0009, INK), q.text("P", 0, -0.0036, 0.0095, INK)), 0.0125, lamp="lamp_parking", angle=e)
    u, v = at(0.545, -0.250)
    toggle(k, f, u, v, "switch_compressor", "bar", e)
    q = g.at(u, v, e).at(0, -0.0285)
    q.ring(0, 0, 0.0050, 0.0008)
    q.arrow(0, 0, 90, 0.0085, 0.0008, head=0.0030)
    u, v = at(0.592, -0.273)
    toggle(k, f, u, v, "switch_engines", "tee", e)
    engine(g.at(u, v, e).at(0, -0.0290), 1.1)
    # The key, and the doors of the coaches
    u, v = at(0.533, -0.345)
    m = k.part("lock_key", f.stand(u, v))
    m.lathe([(0.0150, 0), (0.0140, 0.004), (0.0100, 0.0045), (0.0100, 0.006), (0.0, 0.006)], "sw_steel", f(u, v), f.out, 16, 30)
    block(m, lambda a, b, h: f(u + a, v + b, h), (-0.0011, -0.0062, 0.0055), (0.0011, 0.0062, 0.0064), "sw_dark")
    # The key is drawn in the lock. While it is out it waits below the desk, where nobody sees it.
    m = k.part("switch_key", f.stand(u, v))
    c = lambda a, b, h: f(u + a, v + b, h)
    block(m, c, (-0.0009, -0.0045, 0.006), (0.0009, 0.0045, 0.020), "sw_steel")
    for a, b in (((-0.0022, -0.0115, 0.019), (0.0022, 0.0115, 0.034)), ((-0.0022, -0.0085, 0.034), (0.0022, 0.0085, 0.0385))):
        block(m, c, a, b, "sw_soft")
    g.text("0", u - 0.0220, v + 0.0080, 0.0070)
    g.text("I", u, v + 0.0195, 0.0070)
    u, v = at(0.599, -0.362)
    toggle(k, f, u, v, "switch_doors", "bar", 0, "white")
    doors(g.at(u, v + 0.0275))
    doors(g.at(u, v - 0.0275))


SECOND = [at(-0.735, -0.462), at(-0.592, -0.622), at(-0.775, -0.835), at(-0.985, -0.655), (-1.355, DISPLAY - 0.655)]


def second_desk(k, f):
    """Beside it, for a second person, with the emergency brake and the air conditioner between both."""
    m = k.base
    p = [np.array(q) for q in SECOND]
    path = [tuple(p[0])]
    for i, r in ((1, 0.050), (2, 0.050), (3, 0.030)):
        a, b = p[i] + unit(p[i - 1] - p[i]) * r, p[i] + unit(p[i + 1] - p[i]) * r
        path += [tuple((1 - t) ** 2 * a + 2 * t * (1 - t) * p[i] + t * t * b) for t in np.linspace(0, 1, 7)]
    path.append(tuple(p[4]))
    # The curve is given at places that are not evenly apart, so the edge is made of short pieces.
    path = [tuple(np.array(a) + (np.array(b) - a) * t) for a, b in zip(path, path[1:]) for t in ((0, 0.5) if math.dist(a, b) > 0.05 else (0,))] + [path[-1]]
    top = path + [FEET[0], FEET[1], FEET[2], tuple(np.array(FEET[2]) + (np.array(FEET[3]) - FEET[2]) * 0.12)]
    pts, tris = triangulate(top)
    for t in tris:
        q = np.array([f(*pts[i]) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "desk")
    lip(m, f, path[::-1], "desk", ROUND)
    # In the gap between the two desks
    a, b = np.array(TIP), np.array(SECOND[0])
    gap = [tuple(q) for q in (a + (0.02, 0.02), b + (-0.02, 0.02), b + (0.052, -0.068), a + (0.075, -0.073))]
    m.add([f(*q, -0.075) for q in ccw(gap)], "kick")
    q = [f(*a, 0.0), f(*b, 0.0), f(*b, -0.076), f(*a, -0.076)]
    m.add(q if newell(np.array(q)) @ V(-0.7, 0.7, 0) * -1 > 0 else q[::-1], "sw_slate")
    m.add(q if newell(np.array(q)) @ V(-0.7, 0.7, 0) * -1 <= 0 else q[::-1], "sw_slate")
    # Emergency brake: a large mushroom in a yellow ring
    u, v = at(-0.895, -0.522)
    m.lathe([(0.062, 0), (0.0615, 0.002), (0.038, 0.002), (0.037, 0.010), (0.031, 0.012), (0, 0.012)], "sw_yellow", f(u, v), f.out, 28, 30)
    m.lathe([(0.0385, 0.0022), (0.0375, 0.0105), (0.031, 0.0125), (0, 0.0125)], "sw_soft", f(u, v), f.out, 20, 30)
    s = k.part("button_emergency", f.stand(u, v))
    s.lathe([(0.0265, 0.012), (0.0265, 0.034), (0.0235, 0.038), (0.0235, 0.044), (0.0300, 0.051), (0.0335, 0.060), (0.0325, 0.067), (0.0270, 0.071), (0.0140, 0.073)], "sw_red", f(u, v), f.out, 24, 40)
    s.lathe([(0.0140, 0.073), (0, 0.0735)], "sw_ring", f(u, v), f.out, 16, 50)
    for q in ((-0.975, -0.505), (-0.862, -0.606), (-1.10, -0.560)):
        room.screw(m, lambda a, b, h=0.0: f(a, b, h), *at(*q), 0.0080, "sw_soft")
    # The air conditioner. (0, 0) is the upper left corner of the plate, seen from the driver's seat.
    a, b = np.array(at(-0.739, -0.496)), unit(np.array([0.653, -0.757]))
    c = np.array([b[1], -b[0]])  # down
    o = f(*(a + c * 0.230))
    t = Frame(o, f.right * b[0] + f.up * b[1], -(f.right * c[0] + f.up * c[1]), k.sheet.region(1720, 510, 0, 0, 0.145, 0.230))
    g = t.view
    k.slab(m, t, rounded(rect(0, 0, 0.145, 0.230), 0.006, 2), 0.0, 0.003, "black", layer=0)
    for x in (0.013, 0.132):
        for y in (0.013, 0.217):
            g.screw(x, y)
    button(k, t, 0.048, 0.200, "button_heat_off", "red", None, 0.0105)
    button(k, t, 0.092, 0.200, "button_lamp_test", "ring", lambda q: q.ring(0, 0, 0.0040, 0.0009, INK), 0.0105)
    for y in (0.174, 0.072):
        g.stroke([(0.016, y), (0.129, y)], 0.0008)
    blue, red = (0.10, 0.25, 0.70), (0.75, 0.06, 0.05)
    cool = lambda q: [q.at(0, 0, a).stroke([(-0.0045, 0), (0.0045, 0)], 0.0008, INK) for a in (0, 60, 120)]
    keys = [("cool", 0.036, 0.150, cool), ("air", 0.074, 0.150, lambda q: fan(q, 1, INK)), ("warm", 0.112, 0.150, lambda q: [q.stroke([(x, -0.004), (x + 0.0015, -0.0013), (x - 0.0015, 0.0013), (x, 0.004)], 0.0008, INK) for x in (-0.003, 0.0005, 0.004)]),
            ("fan_more", 0.056, 0.118, lambda q: fan(q, 1.15, INK)), ("fan_less", 0.056, 0.092, lambda q: fan(q, 0.7, INK)), ("warmer", 0.118, 0.118, lambda q: q.arrow(0, 0, 90, 0.010, 0.0012, red, 0.0040)), ("cooler", 0.118, 0.092, lambda q: q.arrow(0, 0, -90, 0.010, 0.0012, blue, 0.0040)),
            ("window", 0.048, 0.042, lambda q: (q.stroke([(-0.005, -0.003), (-0.0035, 0.004), (0.0035, 0.004), (0.005, -0.003)], 0.0008, INK, closed=True), q.stroke([(-0.001, -0.0015), (0.001, 0.0025)], 0.0007, INK))), ("wiper", 0.094, 0.042, lambda q: (q.ring(0, -0.003, 0.0070, 0.0008, INK, 30, 150), q.stroke([(0, -0.004), (0.004, 0.003)], 0.0009, INK)))]
    for name, x, y, draw in keys:
        s = 0.0110 if y > 0.13 or y < 0.06 else 0.0098
        g.box(x, y, 2 * s, 2 * s, COLOURS["white"])
        draw(g.at(x, y))
        k.slab(k.part(f"button_air_{name}", t.stand(x, y)), t, rounded(rect(x - s, y - s, x + s, y + s), 0.0025, 2), 0.003, 0.0065, "white", layer=None)
    for x, colour in ((0.028, WHITE), (0.086, red)):
        g.fill([(x, 0.086), (x + 0.0050, 0.124), (x - 0.0050, 0.124)], colour)
        for i in range(6):
            g.box(x + 0.012, 0.090 + 0.0062 * i, 0.0060, 0.0040, (0.75, 0.40, 0.05) if i < 3 else (0.10, 0.09, 0.07))


def hood(k):
    """The light cover from the displays to the windscreen."""
    m = k.base
    over = [0.0, 0.0, 0.010, 0.036, 0.036, 0.036, 0.036, 0.010]
    heads = HEADS
    near = []
    for q, foot, d in zip(heads, FEET, over):
        near.append(tuple(np.array(q) + unit(np.array(foot) - q) * d))
    window = [(1.338, 8.165), (1.085, 8.665), (0.60, 8.688), (0.0, 8.700), (-0.60, 8.688), (-1.085, 8.665), (-1.338, 8.165)]
    z0, z1 = TOP - 0.004, TOP + 0.021
    cover = near + window
    pts, tris = triangulate(cover)
    for t in tris:
        q = np.array([at3(pts[i], z1) for i in t])
        q = q if newell(q)[2] > 0 else q[::-1]
        m.add(q, "hood")
        m.add((q - V(0, 0, z1 - z0))[::-1], "kick")
    # Its round nose
    n = mitre(near, -1.0) - np.array(near)
    rows = [[at3(np.array(q) + w * d, h) for d, h in ((0.0, z0), (0.006, z0 + 0.003), (0.010, z0 + 0.011), (0.007, z1 - 0.004), (0.0, z1))] for q, w in zip(near, n)]
    P = np.array(rows)
    m.grid(P, "hood", flip=np.cross(P[4][1] - P[3][1], P[3][2] - P[3][1]) @ V(0, 1, 0) < 0)
    # Round outlets for warm air below the windscreen
    for u in (0.20, 0.44, 0.68, 0.92):
        for s in (-1, 1):
            m.lathe([(0.030, 0), (0.029, 0.007), (0.024, 0.009), (0.022, 0.004), (0, 0.004)], "sw_soft", at3((s * u, 8.560), z1), (0, 0, 1), 14, 40)


# ---- Below the desk

def below(k):
    m, P = k.base, at3
    low = DESK - 0.135
    pts, tris = triangulate([(-1.38, 7.70), (-0.30, 7.62), (0.05, 7.87), (0.45, 8.00), (0.95, 7.90), (1.38, 7.90), (1.38, 8.43), (-1.38, 8.43)])
    for t in tris:
        q = np.array([P(pts[i], low - 0.003) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "kick")
    feet = [[(-0.36, 7.80), (-0.18, 7.60), (0.02, 7.82), (0.12, 7.93), (0.12, 8.43), (-0.36, 8.43)], [(1.02, 8.43), (1.02, 8.02), (1.13, 7.905), (1.38, 7.905), (1.38, 8.43)], [(-1.38, 8.43), (-1.38, 7.74), (-0.98, 7.74), (-0.98, 8.43)]]
    for foot in feet:
        c = ccw(foot)
        for a, b in zip(c, c[1:] + c[:1]):
            n = np.array([b[1] - a[1], a[0] - b[0]])
            q = np.array([P(a, FLOOR), P(b, FLOOR), P(b, low), P(a, low)])
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "desk")
            q = np.array([P(a, FLOOR), P(b, FLOOR), P(b, FLOOR + 0.07), P(a, FLOOR + 0.07)]) + V(-n[0], -n[1], 0) / np.linalg.norm(n) * 0.004
            m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], "kick")
    for u0, u1 in ((-0.98, -0.36), (0.12, 1.02)):
        m.add([P((u0, 8.42), FLOOR), P((u1, 8.42), FLOOR), P((u1, 8.42), low), P((u0, 8.42), low)], "desk")
    # A cupboard for the second person
    a, b = (-1.36, 7.736), (-0.99, 7.736)
    front = lambda x, z, d=0.0: V(-x, -7.74 + d, z)
    room.leaf(m, front, rect(-1.345, FLOOR + 0.10, -0.995, low - 0.03, 0.01, 2), 0.012, "desk", 0.004)
    m.lathe([(0.013, 0), (0.013, 0.006), (0, 0.007)], "sw_soft", front(-1.03, 2.02, 0.012), (0, 1, 0), 12)
    # Where the feet stand: a sloping plate with two bars, the vigilance device and one beside it
    y0, y1, z0, z1 = 7.99, 8.415, FLOOR + 0.045, FLOOR + 0.185
    m.add([P((0.13, y0), z0), P((1.01, y0), z0), P((1.01, y1), z1), P((0.13, y1), z1)], "floor")
    m.add([P((0.13, y0), FLOOR), P((1.01, y0), FLOOR), P((1.01, y0), z0), P((0.13, y0), z0)], "floor")
    m.tube([P((0.13, y0), z0 - 0.001), P((1.01, y0), z0 - 0.001)], 0.004, "sw_steel", 6)
    f = Frame(P((0, y0), z0), (-1, 0, 0), P((0, y1), z1) - P((0, y0), z0))
    for name, u, v, wide, long, axis in (("pedal_sifa", 0.490, 0.215, 0.125, 0.030, 0), ("pedal_right", 0.760, 0.190, 0.022, 0.080, 1)):
        block(m, lambda a, b, h: f(u + a, v + b, h), (-wide - 0.012, -long - 0.016, 0.0), (wide + 0.012, long + 0.016, 0.003), "sw_soft")
        p = k.part(name, f.stand(u, v - long, 0.006))
        c = lambda a, b, h: f(u + a, v + b, h)
        block(p, c, (-wide, -long, 0.034), (wide, long, 0.040), "sw_steel")
        for s in (-1, 1):
            block(p, c, (-wide, s * long - 0.002, 0.008) if axis == 0 else (s * wide - 0.002, -long, 0.008), (wide, s * long + 0.002, 0.036) if axis == 0 else (s * wide + 0.002, long, 0.036), "sw_steel")
    # The emergency valve on the right foot: a red knob on a pipe, and a sign for high voltage
    a, b = V(-1.02, -8.02, 0), V(-1.13, -7.905, 0)
    f = Frame((a[0], a[1], FLOOR), b - a, (0, 0, 1), k.sheet.region(3330, 4, 0, 0.0, 0.16, 0.26))
    side = Frame((-1.13, -7.905, FLOOR), (-1, 0, 0), (0, 0, 1))
    c = side(0.115, 0.42)
    m.lathe([(0.042, 0), (0.040, 0.004), (0.022, 0.007), (0.020, 0.040), (0.013, 0.042), (0.013, 0.060)], "sw_dark", c, side.out, 18, 40)
    p = k.part("valve_emergency", side.stand(0.115, 0.42))
    p.lathe([(0.013, 0.050), (0.036, 0.058), (0.040, 0.066), (0.038, 0.074), (0, 0.076)], "sw_red", c, side.out, 24, 40)
    for s in (-1, 1):
        q = [side(0.115, 0.42, 0.0768), side(0.115 + s * 0.030, 0.42 + 0.013, 0.0768), side(0.115 + s * 0.030, 0.42 - 0.013, 0.0768)]
        p.add(q if newell(np.array(q)) @ side.out > 0 else q[::-1], "sw_white")
    r = f.view
    tri = lambda size: [(0.08 + size * C(t), 0.10 + size * S(t)) for t in np.radians((90, 210, 330))]
    r.fill(tri(0.044), COLOURS["dark"])
    r.fill(tri(0.036), (0.95, 0.70, 0.03))
    r.fill([(0.083, 0.124), (0.071, 0.098), (0.079, 0.098)], COLOURS["dark"])
    r.fill([(0.079, 0.102), (0.089, 0.102), (0.076, 0.080)], COLOURS["dark"])
    f = Frame(f(0, 0.24), f.right, f.up, r)
    k.plate(m, f, rounded(tri(0.043), 0.004, 2), 0.0012)
    # Sockets on the left foot
    f = Frame(P((0.02, 7.82), FLOOR), P((0.12, 7.93), 0) - P((0.02, 7.82), 0), (0, 0, 1))
    for v in (0.33, 0.42):
        room.leaf(m, lambda a, b, h=0.0: f(a, b, h), rect(0.045, v - 0.035, 0.115, v + 0.035, 0.006, 2), 0.010, "sw_soft", 0.003)
        m.lathe([(0.022, 0.010), (0.020, 0.0125), (0.018, 0.0105), (0.017, 0.004), (0, 0.004)], "sw_black", f(0.080, v), f.out, 14, 30)


def keep_inside(m, gap=0.012):
    """Moves what would stick out through the skin of the vehicle back behind it."""
    count = 0
    for i, (p, *rest) in enumerate(m.faces):
        q = p.copy()
        for a in q:
            if a[1] >= CAB_END:
                continue
            a[0] = math.copysign(min(abs(a[0]), body.width(a[1]) - gap), a[0])
            if NOSE_BOTTOM < a[2] < 3.7:
                s = body.s_of(a[2])
                if abs(a[0]) < body.mask(s) - body.ROUND:
                    a[1] = max(a[1], body.face(abs(a[0]), s)[1] + gap)
                else:
                    slope = np.array(body.across(s))
                    if a[1] < slope[-1][1]:
                        a[0] = math.copysign(min(abs(a[0]), np.interp(a[1], slope[:, 1], slope[:, 0]) - gap), a[0])
        if not np.array_equal(p, q):
            count += 1
            if np.abs(p - q).max() > 0.10:
                raise ValueError(f"Part of the cab in {rest[1]} is far outside, at {p.mean(0).round(2)}")
            m.faces[i] = (q, *rest)
    print("INSIDE", count, "faces of the cab moved")


def build():
    """Everything of one cab: what stands still, the parts as (name, shape, place), and the picture of the panels."""
    k = Kit()
    wall(k)
    f = desk(k)
    second_desk(k, f)
    hood(k)
    below(k)
    room.build(k)
    base_, parts = k.finish()
    keep_inside(base_)
    return base_, parts, k.sheet, k.flat
