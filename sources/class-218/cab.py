"""The pieces that the cab is put together from: flat places, switches, buttons, signs. The desk itself is in desk.py, the room in room.py."""
import math
import numpy as np
from mathutils import Matrix
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, SCALE, WHITE, Sheet

S, C = math.sin, math.cos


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


