"""The tools that the cab is built with: places on surfaces, panels with drawn signs, buttons, screws, handles, cushions. Mostly those of the class 193.

u is to the right of the driver (-x), v forwards (-y). What moves is a part of its own with its pivot as origin.
"""
import math
import numpy as np
from mathutils import Matrix
from scene import TILED
from shapes import *
from sheet import COLOURS, SCALE, SIZE, WHITE, Sheet

INK = (0.15, 0.15, 0.15)
YELLOW, BLACK = "sw_yellow", "sw_dark"


def P(q, z):
    """A place in the plan of the cab."""
    return V(-q[0], -q[1], z)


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
        self._x, self._y, self._row = 4, 4, 0

    def region(self, w, h, u=0.0, v=0.0, scale=1.6, bright=1.0):
        """Room in the picture for a panel of w x h metres whose lower left corner is (u, v). `bright`: how much lighter it is than the desk."""
        a, b = math.ceil(w * SCALE * scale) + 6, math.ceil(h * SCALE * scale) + 6
        if self._x + a > SIZE[0]:
            self._x, self._y, self._row = 4, self._y + self._row, 0
        view = self.sheet.region(self._x, self._y, u, v, w, h, scale)
        self.sheet.bright.append((self._x - 3, self._y - 3, a, b, bright))
        self._x, self._row = self._x + a, max(self._row, b)
        return view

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
    m.lathe([(r, 0), (r * 0.9, r * 0.22), (r * 0.42, r * 0.38), (r * 0.36, r * 0.1), (0, r * 0.1)], mat, o, out, 8, 60)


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
    m.tube(path, r, mat, 10, caps=False)
    for p in (a, b):
        m.lathe([(0.026, 0), (0.025, 0.004), (0.014, 0.006)], mat, p, out, 14, 50)


def bolt(m, at, u, v, r):
    """With a washer and six sides."""
    o, out = at(u, v, 0), at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(r * 1.35, 0), (r * 1.3, r * 0.2), (r * 0.9, r * 0.22)], "sw_steel", o, out, 12)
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


def pillow(m, at, outline, rings, mat="cab_cloth"):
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
    uv = np.array([[((q - c) * t + c) / TILED["cab_cloth"][1] for q in p] for t in T])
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
