"""The driver's cab of both driving cars, after photos of the cab of the LINT 54, which is the shorter sister of the class 620 with the same desk:

[a] https://dt5online.wordpress.com/2015/07/16/akn-hat-ihren-lint-vorgestellt-60b/ and https://dt5online.wordpress.com/akn/lint-54h/ (read 2026-12-31)

Six photos of the same camera show the desk. A bundle adjustment of 60 places in them gave all cameras (error 0.6 pixels) and the places of the
switches (error 1 to 3 mm). The known size of the screen (10.4 inches) gave the scale. Two photos of the class 620 from outside, [3] in measures.py, show the
upper edge of the cover of the desk through the windscreen. They gave the height of the desk in the vehicle (error approximately 5 cm).
No photo of the cab of the class 620 itself was found. That its desk is the one of the LINT 54 is an estimate.

u is to the right of the driver (-x), v is forwards (-y), w is above the desk. In a panel, s is to the right and q is up the panel.
What moves is a part of its own. Its origin is the pivot.
"""
import math
import numpy as np
from mathutils import Matrix
import room
from measures import *
from scene import TILED
from shapes import *
from sheet import COLOURS, WHITE, Sheet

S, C = math.sin, math.cos
INK, SIGN = (0.10, 0.10, 0.10), (0.150, 0.155, 0.160)
FINE = 1.4  # the panels have more pixels for one meter than the small pieces


def P(u, v, w=0.0):
    """A place as it was measured, in the vehicle."""
    return V(-u, AHEAD - v, DESK + w)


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


def screen(k, f, u, v, w, h, name, up):
    m = k.part(name, f.pivot(u, v, up))
    m.add([f(u - w / 2, v - h / 2, up), f(u + w / 2, v - h / 2, up), f(u + w / 2, v + h / 2, up), f(u - w / 2, v + h / 2, up)], "cab_screen", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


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
    red = (0.70, 0.08, 0.08)
    g.stroke([(-0.1195 + 0.0085 * C(math.radians(22.5 + 45 * i)), 0.1010 + 0.0085 * S(math.radians(22.5 + 45 * i))) for i in range(8)], 0.0016, red, closed=True)
    g.box(-0.1195, 0.1018, 0.0070, 0.0060, red)
    for x in (-0.140, 0.140):
        for y in (0.024, 0.086):
            g.screw(x, y)
    screen(k, f, u + sx, v + sy, sw - 0.001, sh - 0.001, "screen_radio", 0.0065)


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


# ---- Small pieces of this desk

def sign(f, s0, q0, s1, q1, *texts, size=0.0050, colour=SIGN):
    """A dark label with texts: (s, text) or (s, upper line, lower line)."""
    f.view.fill(rounded(rect(s0, q0, s1, q1), 0.0010, 2), colour)
    q = (q0 + q1) / 2
    for s, *lines in texts:
        for i, line in enumerate(lines):
            f.view.text(line, s, q - size * 0.34 + ((len(lines) - 1) / 2 - i) * size * 1.02, size)


def screw(k, f, s, q, r=0.0042, h=0.0):
    room.screw(k.base, lambda a, b, c=0.0: f(a, b, c + h), s, q, r, "sw_steel")


def toggle(k, f, s, q, name, shape="bar", angle=0.0, loose=False):
    """A small lever in a slot with a screw above and below it: with a flat grip, or with a ball. `loose`: the picture is not around it. [a]"""
    a = math.radians(angle)
    t = Frame(f(s, q), f.right * C(a) + f.up * S(a), f.up)
    if loose:
        room.flat(k.base, lambda x, y, h=0.0: t(x, y, h), rect(-0.0085, -0.0165, 0.0085, 0.0165), 0.0005, "sw_dark")
    else:
        f.view.at(s, q, angle).box(0, 0, 0.0170, 0.0330, (0.02, 0.02, 0.022))
    for e in (-1, 1):
        screw(k, t, 0, e * 0.0215)
    m = k.part(name, t.stand(0, 0, -0.008))
    at = lambda x, y, z: t(-x, -y, z - 0.008)
    # The rocker fills the slot
    r, w = 0.0160, 0.0075
    arc = [(r * S(b), r * C(b)) for b in np.radians(np.linspace(-66, 66, 7))]
    for p, o in zip(arc, arc[1:]):
        c = np.array([at(-w, *p), at(w, *p), at(w, *o), at(-w, *o)])
        n = [(at(0, *x) - at(0, 0, 0)) / r for x in (p, p, o, o)]
        ok = newell(c) @ n[0] > 0
        m.add(c if ok else c[::-1], "sw_bezel", n if ok else n[::-1])
    for e in (-1, 1):
        c = np.array([at(e * w, *p) for p in arc])
        m.add(c if newell(c) @ (at(e, 0, 0) - at(0, 0, 0)) > 0 else c[::-1], "sw_bezel")
    top = 0.0400 if shape == "bar" else 0.0370
    rings = [[at(x * a_, y * b_, h) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a_, b_, h in ((0.0068, 0.0060, 0.012), (0.0052, 0.0036, 0.027), (0.0066, 0.0046, top))]
    for low, high in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            c = np.array([low[i], low[j], high[j], high[i]])
            m.add(c if newell(c) @ (c.mean(0) - at(0, 0, 0.025)) > 0 else c[::-1], "sw_soft")
    if shape == "bar":
        block(m, at, (-0.0068, -0.0095, top - 0.001), (0.0068, 0.0050, top + 0.0080), "sw_soft")
        block(m, at, (-0.0058, -0.0085, top + 0.0080), (0.0058, 0.0040, top + 0.0086), "sw_grey")
    else:
        ball(m, at(0, 0, top + 0.009), 0.0120, t.out, "sw_black", 14)


def collar(k, f, s, q, r):
    k.base.lathe([(r + 0.0055, 0), (r + 0.0050, 0.0040), (r + 0.0036, 0.0052), (r + 0.0006, 0.0052), (r + 0.0002, 0.0020)], "sw_soft", f(s, q), f.out, 20, 40)


def button(k, f, s, q, name, colour, draw=None, r=0.0112, lamp=None):
    """A round button in a flat black collar. `lamp`: a ring around it that lights."""
    collar(k, f, s, q, r)
    f.view.disc(s, q, r + 0.0006, COLOURS[colour])
    if draw:
        draw(f.view.at(s, q))
    k.slab(k.part(name, f.stand(s, q)), f, circle(s, q, r, 18), 0.001, 0.0068, colour, layer=None)
    if lamp:
        k.part(lamp, f.stand(s, q)).lathe([(r + 0.0034, 0.0050), (r + 0.0031, 0.0062), (r + 0.0016, 0.0062), (r + 0.0012, 0.0050)], "sw_white", f(s, q), f.out, 20, 60)


def light(k, f, s, q, name, colour, ring=None, r=0.0112):
    """An indicator lamp: its face is a part, so that the game can light it."""
    collar(k, f, s, q, r)
    if ring:
        k.base.lathe([(r + 0.0006, 0.0052), (r - 0.0002, 0.0060), (r - 0.0024, 0.0060), (r - 0.0026, 0.0050)], "sw_" + ring, f(s, q), f.out, 20, 40)
        r -= 0.0026
    f.view.disc(s, q, r + 0.0006, COLOURS[colour])
    k.part(f"lamp_{name}", f.stand(s, q)).lathe([(r, 0.0030), (r, 0.0054), (r * 0.6, 0.0062), (0, 0.0064)], "sw_" + colour, f(s, q), f.out, 18, 50)


def blank(k, f, s, q, r=0.0180):
    """A cap where other vehicles have a button. [a]"""
    k.base.lathe([(r, 0), (r - 0.0004, 0.0022), (r - 0.0020, 0.0030), (0, 0.0030)], "sw_soft", f(s, q), f.out, 20, 40)


def rotary(k, f, s, q, name, marks=(), size=0.0455, angle=0.0, start=0.0):
    """A switch to turn on a silver plate: a round foot and a bar with a white mark. [a]"""
    a = math.radians(angle)
    t = Frame(f(s, q), f.right * C(a) + f.up * S(a), f.up, None)
    g = f.view.at(s, q, angle)
    h = size / 2
    corner = lambda d: [(x * C(a) - y * S(a) + s, x * S(a) + y * C(a) + q) for x, y in rounded(rect(-h + d, -h + d, h - d, h - d), 0.002, 2)]
    f.view.fill(corner(0), COLOURS["steel"])
    k.slab(k.base, f, corner(0), 0.0, 0.0030, "steel", layer=0)
    for x, y, text in marks:
        g.text(text, x, y - 0.0018, 0.0048, INK)
    m = k.part(name, t.stand(0, 0))
    top = lambda x, y, z: t(x * C(b) - y * S(b), x * S(b) + y * C(b), z)
    b = math.radians(start)
    m.lathe([(0.0160, 0.0032), (0.0158, 0.0100), (0.0140, 0.0120), (0, 0.0120)], "sw_soft", f(s, q), f.out, 18, 40)
    block(m, top, (-0.0052, -0.0195, 0.0118), (0.0052, 0.0160, 0.0250), "sw_black")
    block(m, top, (-0.0014, 0.0020, 0.0251), (0.0014, 0.0148, 0.0256), "sw_white")


def knob(k, f, s, q, name, r=0.0085):
    """A small ribbed knob. [a]"""
    k.base.lathe([(r + 0.0045, 0), (r + 0.0035, 0.0030), (r, 0.0035)], "sw_soft", f(s, q), f.out, 16, 40)
    m = k.part(name, f.stand(s, q))
    m.lathe([(r, 0.0035), (r, 0.0060), (r + 0.0010, 0.0065), (r + 0.0010, 0.0160), (r, 0.0175), (0, 0.0175)], "sw_black", f(s, q), f.out, 12, 20)
    block(m, lambda a, b, h: f(s + a, q + b, h), (-0.0007, 0.002, 0.0174), (0.0007, r - 0.001, 0.0179), "sw_white")


def clip(k, f, s0, s1, q, far=0.030):
    """A silver bar on two brackets. It holds the papers. [a]"""
    m = k.base
    at = lambda a, b, h: f(a, b, h)
    for p, o in zip([(0.0105, 0.0), (0.0120, 0.006), (0.0085, 0.0120), (-0.0085, 0.0120), (-0.0120, 0.006), (-0.0105, 0.0)], [(0.0120, 0.006), (0.0085, 0.0120), (-0.0085, 0.0120), (-0.0120, 0.006), (-0.0105, 0.0), (0.0105, 0.0)]):
        c = np.array([at(s0, q + p[0], far + p[1]), at(s1, q + p[0], far + p[1]), at(s1, q + o[0], far + o[1]), at(s0, q + o[0], far + o[1])])
        m.add(c if newell(c) @ (c.mean(0) - at((s0 + s1) / 2, q, far + 0.005)) > 0 else c[::-1], "sw_silver")
    for e, s in ((-1, s0), (1, s1)):
        block(m, lambda a, b, h: at(s + e * a, q + b, h), (0.0005, -0.014, 0.0), (0.0035, 0.012, far + 0.016), "sw_grey")
        m.lathe([(0.0035, 0), (0.0035, 0.007), (0.0075, 0.008), (0.0075, 0.015), (0, 0.016)], "sw_black", at(s + e * 0.003, q, far + 0.006), f.right * e, 10, 40)
    block(m, at, (s0, q + 0.0125, far - 0.004), (s1, q + 0.0150, far + 0.004), "sw_grey")


def coil(m, points, r, wire, turns, mat="sw_soft"):
    """A coiled cord along a curve."""
    curve, n = spline(points), turns * 8
    line = np.array([curve(t) for t in np.linspace(0, 1, n + 1)])
    d = np.gradient(line, axis=0)
    path, e = [], unit(np.cross(d[0], V(0.3, 0.9, 0.1)))
    for i, (p, a) in enumerate(zip(line, d)):
        a = unit(a)
        e = unit(e - a * (e @ a))
        k = min(1.0, i / 6, (n - i) / 6)
        path.append(p + (e * C(i * math.pi / 4) + np.cross(a, e) * S(i * math.pi / 4)) * r * k)
    m.tube(path, wire, mat, 4, caps=False)


def gauge(k, f, s, q, r, top, sweep, step, numbers, needles, unit_, small=(), signs=None):
    """A round instrument. Its needles stand at 0 when they are not turned. `sweep`: the directions of 0 and of `top`."""
    g = f.view.at(s, q)
    g.disc(0, 0, r, (0.030, 0.030, 0.032))
    turn = lambda x: math.radians(sweep[0] + (sweep[1] - sweep[0]) * x / top)
    for i in range(round(top / step) + 1):
        a, long = turn(i * step), abs((i * step / numbers) % 1) < 1e-6
        g.stroke([(r * 0.93 * C(a), r * 0.93 * S(a)), (r * (0.78 if long else 0.85) * C(a), r * (0.78 if long else 0.85) * S(a))], 0.0011 if long else 0.0006)
    for i in range(round(top / numbers) + 1):
        a = turn(i * numbers)
        g.text(str(round(i * numbers)), r * 0.60 * C(a), r * 0.60 * S(a) - r * 0.075, r * 0.205)
    g.text(unit_, 0, -r * 0.60, r * 0.24)
    if signs:
        signs(g)
    k.base.lathe([(r + 0.0045, 0), (r + 0.0045, 0.010), (r + 0.0025, 0.0125), (r + 0.0005, 0.0125), (r, 0.0050)], "sw_soft", f(s, q), f.out, 32, 40)
    k.plate(k.base, f, circle(s, q, r + 0.0002, 32), 0.0030)
    for i, (name, colour) in enumerate(needles):
        h = 0.0050 + 0.0016 * i
        m = k.part(name, f.pivot(s, q, h))
        a = math.radians(sweep[0])
        d, n = np.array([C(a), S(a)]), np.array([-S(a), C(a)])
        p = [d * r * 0.86, d * r * 0.2 + n * 0.0016, d * -r * 0.28 + n * 0.0030, d * -r * 0.28 - n * 0.0030, d * r * 0.2 - n * 0.0016]
        room.flat(m, lambda x, y, z=0.0: f(s + x, q + y, h + z), [tuple(c) for c in p], 0.0006, "sw_" + colour)
        m.lathe([(r * 0.11, 0), (r * 0.10, 0.0014), (0, 0.0015)], "sw_" + colour, f(s, q, h), f.out, 10, 40)


# ---- The panels

ACROSS = math.radians(53.5), math.radians(39.0)  # the panels at both sides: how much they are turned and how much they lean
FOOT = 0.366  # u of the line where they meet the desk, at v = 0
MIDDLE = 0.071, math.radians(34.3)  # v of the same line of the panel in the middle, and how much it leans
TALL, UPPER, UP = 0.254, 0.172, math.radians(3.3)  # height of the panels at the sides, of those above them, and how much these lean
WIDE = 0.545  # s of both ends of the desk


def leaning(yaw, tilt):
    """To the right and up, in u, v, w."""
    return V(C(yaw), S(yaw), 0), V(-S(yaw) * S(tilt), C(yaw) * S(tilt), C(tilt))


def panel(k, side, x, y, s0, q0, s1, q1, upper=False):
    """`side`: -1 left, 0 middle, 1 right. The rest: where its picture is, and which part of it has one."""
    yaw, tilt = (-side * ACROSS[0], ACROSS[1]) if side else (0.0, MIDDLE[1])
    o = V(side * FOOT, 0 if side else MIDDLE[0], 0)
    right, up = leaning(yaw, tilt)
    if upper:
        o = o + up * TALL
        right, up = leaning(yaw, UP)
    turn = V(-1, -1, 1)
    f = Frame(P(*o), right * turn, up * turn)
    f.view = k.sheet.region(x, y, s0, q0, s1 - s0, q1 - q0, FINE)
    f.view.box((s0 + s1) / 2, (q0 + q1) / 2, s1 - s0, q1 - q0, COLOURS["desk"])
    return f


# The edge of the panels at the sides towards the one in the middle, for the right one: q, s
CORNER = (-0.02, 0.027), (0.020, 0.002), (0.213, -0.119), (TALL, -0.145)


def wall(k):
    """All panels with their instruments and switches. The numbers are places in the photos [a]."""
    m = k.base
    left = panel(k, -1, 4, 4, -0.540, -0.02, 0.145, TALL)
    k.plate(m, left, [(-0.540, -0.02)] + [(-s, q) for q, s in CORNER] + [(-0.540, TALL)], 0.0)
    display(k, left, -0.360, 0.042, "table", ("1", "2", "3"), True)
    controls_left(k, left)
    f = panel(k, -1, 3170, 4, -0.540, 0.0, -0.200, UPPER, True)
    k.plate(m, f, rect(-0.540, 0.0, -0.226, UPPER), 0.0)
    beside(m, f, -1)
    radio(k, f, -0.379, 0.003)
    middle(k, panel(k, 0, 4, 642, -0.402, -0.075, 0.402, 0.242))
    right = panel(k, 1, 1592, 4, -0.145, -0.02, 0.204, TALL)
    k.plate(m, right, [(s, q) for q, s in CORNER] + [(0.204, TALL), (0.204, -0.02)], 0.0)
    controls_right(k, right)
    upper_right(k, panel(k, 1, 3170, 404, 0.200, 0.0, 0.540, UPPER, True))
    table(k, right)
    # Between the panels at the sides and the one in the middle
    for side, f in ((-1, left), (1, right)):
        for (q0, s0), (q1, s1) in zip(CORNER, CORNER[1:]):
            back = lambda q: P(side * 0.400, MIDDLE[0] + math.tan(MIDDLE[1]) * q * C(ACROSS[1]), q * C(ACROSS[1]))
            c = np.array([f(side * s0, q0), f(side * s1, q1), back(q1), back(q0)])
            m.add(c if newell(c)[0] * side > 0 else c[::-1], "sw_desk")


def beside(m, f, side):
    """Between the tower and the edge of the cover, the panel goes up to the cover."""
    line = []
    for s in np.linspace(0.226, 0.060, 30):
        u, z = -f(side * s, 0)[0], f(0, 0)[2] - DESK
        top = CREST + (TOWER - CREST) * float(np.interp(abs(u), *STEP)) - 0.014
        line.append((side * s, min(UPPER, max(0.001, (top - z) / C(math.radians(3.3))))))
    room.flat(m, lambda p, q, h=0.0: f(p, q, h), [(line[0][0], -0.004)] + line + [(line[-1][0], -0.004)], 0.0, "cab_desk")


def controls_left(k, f):
    sign(f, -0.186, 0.171, -0.1585, 0.193)
    sign(f, -0.1565, 0.171, -0.130, 0.193, (-0.143, "Pult", "aktiv"), size=0.0062)
    g = f.view.at(-0.172, 0.182)
    for a in (-1, 1):
        g.box(a * 0.0045, 0, 0.0035, 0.010, WHITE, 0.0007)
        g.stroke([(a * 0.0045, 0.0052), (a * 0.0092, 0.0070)], 0.0007)
    # The key
    s, q = -0.156, 0.155
    for a in (-0.0185, 0.0185):
        screw(k, f, s + a, q)
    m = k.base
    m.lathe([(0.0125, 0), (0.0122, 0.0025), (0.0098, 0.0030), (0.0095, 0.0016)], "sw_steel", f(s, q), f.out, 20, 40)
    c = lambda a, b, h: f(s + a, q + b, h)
    block(m, c, (-0.0042, -0.0200, 0.0), (0.0042, -0.0095, 0.0024), "sw_steel")
    p = k.part("lock_key", f.stand(s, q))
    p.lathe([(0.0092, 0.0016), (0.0088, 0.0042), (0.0, 0.0044)], "sw_steel", f(s, q), f.out, 16, 30)
    block(p, c, (-0.0010, -0.0060, 0.0042), (0.0010, 0.0060, 0.0049), "sw_dark")
    # The model shows the key in the lock. While it is out, it is behind the panel.
    p = k.part("switch_key", f.stand(s, q))
    block(p, c, (-0.0008, -0.0042, 0.0047), (0.0008, 0.0042, 0.020), "sw_steel")
    for a, b in (((-0.0020, -0.0110, 0.019), (0.0020, 0.0110, 0.034)), ((-0.0020, -0.0080, 0.034), (0.0020, 0.0080, 0.0385))):
        block(p, c, a, b, "sw_soft")
    # The direction, and the other switches
    f.view.fill(rounded(rect(-0.1205, 0.143, -0.1070, 0.181), 0.001, 2), SIGN)
    g = f.view.at(-0.11375, 0.162)
    g.fill([(-0.0035, 0.0085), (0.0035, 0.0085), (0, 0.0145)])
    g.fill([(-0.0035, -0.0085), (0.0035, -0.0085), (0, -0.0145)])
    g.box(0, 0, 0.0070, 0.0032)
    toggle(k, f, -0.0935, 0.1635, "switch_direction")
    sign(f, -0.1110, 0.1230, -0.0755, 0.1360, (-0.09325, "Fahrrichtung"), size=0.0054)
    toggle(k, f, -0.0545, 0.1620, "switch_engine")
    sign(f, -0.0720, 0.1240, -0.0370, 0.1370, (-0.0545, "Motor", "Start / Stopp"), size=0.0052)
    button(k, f, -0.0920, 0.0970, "button_configuration", "white")
    sign(f, -0.1115, 0.0575, -0.0735, 0.0710, (-0.0925, "Zug-", "konfiguration"), size=0.0052)
    toggle(k, f, -0.0530, 0.0970, "switch_brake_test")
    sign(f, -0.0715, 0.0585, -0.0300, 0.0715, (-0.05075, "Bremsprobe EIN", "Lampentest"), size=0.0050)
    clip(k, f, -0.165, 0.030, 0.2280)
    for s in (-0.134, -0.034):
        screw(k, f, s, 0.2070)


# The lamps in the middle panel: their part, color, and the color of a ring. None is a blank cap. [a]
LAMPS = [[None, ("sifa", "white"), ("beam", "blue"), None],
         [("sand", "orange"), ("doors_left", "white", "green"), ("doors_right", "white", "green"), ("step", "orange")],
         [("fault", "white"), ("slip", "blue"), ("direction_fault", "red"), ("traction_lock", "red")],
         [("brake_fault", "red"), ("cylinder", "orange"), ("magnet", "orange"), ("brake_test", "white")]]
COLUMNS, ROWS = (0.2375, 0.2787, 0.3199, 0.3610), (0.1810, 0.1220, 0.0605, 0.0010)


def middle(k, f):
    k.plate(k.base, f, rect(-0.402, -0.075, 0.402, 0.242), 0.0)
    g = f.view
    # The main display is a touch screen in a black plate.
    o = rounded(rect(-0.400, -0.030, -0.078, 0.190), 0.004, 2)
    g.fill(o, (0.070, 0.071, 0.075))
    x, y, w, h = -0.233, 0.012, 0.2112, 0.1584
    k.slab(k.base, f, o, 0.0, 0.012, "bezel", rect(x - w / 2, y, x + w / 2, y + h))
    g.box(x, y + h / 2, w + 0.004, h + 0.004, (0.02, 0.02, 0.022))
    screen(k, f, x, y + h / 2, w - 0.0012, h - 0.0012, "screen_main", 0.0045)
    for s in (-0.391, -0.087):
        for q in (-0.021, 0.181):
            screw(k, f, s, q, 0.0046, 0.012)
    # Speed and pressure
    gauge(k, f, 0.0200, 0.1310, 0.0630, 160, (207.5, -27.5), 5, 20, (("needle_speed", "white"),), "km/h")
    sweep = 222, -36
    gauge(k, f, -0.0250, 0.0225, 0.0365, 12, sweep, 0.2, 2, (("needle_cylinder_rear", "white"), ("needle_cylinder", "red")), "bar")
    gauge(k, f, 0.0700, 0.0230, 0.0365, 12, sweep, 0.2, 2, (("needle_reservoir", "red"), ("needle_pipe", "yellow")), "bar")
    sign(f, -0.0745, 0.0745, -0.0415, 0.0925, (-0.058, "rot: C-Druck", "Drehgestell 1"), size=0.0046)
    sign(f, -0.0745, 0.0560, -0.0415, 0.0740, (-0.058, "weiß: C-Druck", "Drehgestell 2"), size=0.0046)
    sign(f, 0.0875, 0.0775, 0.1190, 0.0925, (0.10325, "rot: HBL"), size=0.0050)
    sign(f, 0.0875, 0.0620, 0.1190, 0.0770, (0.10325, "gelb: HLL"), size=0.0050)
    protection(k, f, 0.1665, 0.1395)
    for q, line in zip(ROWS, LAMPS):
        for s, lamp in zip(COLUMNS, line):
            light(k, f, s, q, *lamp) if lamp else blank(k, f, s, q)
    a, b = 0.2160, 0.3820
    sign(f, a, 0.1520, b, 0.1640, *zip(COLUMNS[1:3], ("Sifa", "Fernlicht")), size=0.0052)
    sign(f, a, 0.1395, b, 0.1515, (COLUMNS[0], "Sanden"), ((COLUMNS[1] + COLUMNS[2]) / 2, "SW  Türüberwachung  HW"), (COLUMNS[3], "Trittstufe"), size=0.0050)
    sign(f, a, 0.0305, b, 0.0435, (COLUMNS[0], "Sammel-", "störung"), (COLUMNS[1], "Gleiten /", "Schleudern"), (COLUMNS[2], "Störung", "Fahrtrichtung"), (COLUMNS[3], "Traktions-", "sperre"), size=0.0046)
    sign(f, a, 0.0170, b, 0.0300, (COLUMNS[0], "Schwere Stör.", "Bremse"), (COLUMNS[1], "C-Druck", "> 80 %"), (COLUMNS[2], "Mg-Bremse"), (COLUMNS[3], "Bremsprobe"), size=0.0046)
    clip(k, f, -0.170, 0.150, 0.2230)
    for s in (-0.390, 0.016, 0.130, 0.385):
        screw(k, f, s, 0.2050)


def protection(k, f, s, q):
    """The lamps of the train protection, in a block. [a]"""
    o = rounded(rect(s - 0.0370, q - 0.0370, s + 0.0370, q + 0.0370), 0.002, 2)
    f.view.fill(o, (0.06, 0.06, 0.062))
    k.slab(k.base, f, o, 0.0, 0.0060, "bezel")
    fields = [("55", "blue"), ("70", "blue"), ("85", "blue"), ("", "blue"), ("40", "blue"), ("60", "blue"), ("Befehl|40", "pale"), ("500|Hz", "pink"), ("1000|Hz", "yellow")]
    for i, (label, colour) in enumerate(fields):
        a, b = s + (i % 3 - 1) * 0.0222, q + (1 - i // 3) * 0.0215
        r = rect(a - 0.0105, b - 0.0100, a + 0.0105, b + 0.0100)
        dark = tuple(c * 0.62 for c in COLOURS[colour])
        f.view.fill(r, dark)
        ink = WHITE if colour in ("blue", "pink") else INK
        lines = label.split("|")
        for j, line in enumerate(lines):
            z = 0.0110 if len(lines) == 1 else 0.0066
            f.view.text(line, a, b - z * 0.35 + ((len(lines) - 1) / 2 - j) * z * 1.05, z, ink)
        m = k.part("lamp_pzb_" + lines[0].lower() + ("hz" if lines[-1] == "Hz" else ""), f.stand(a, b)) if label else k.base
        k.slab(m, f, r, 0.0060, 0.0072, colour, layer=None)


def controls_right(k, f):
    row = -0.0180, 0.0275, 0.0735, 0.1195, 0.1660
    brake = lambda away: lambda g: (g.ring(0, 0, 0.0040, 0.0008, INK), [g.arrow(a * 0.0078, 0, 0 if (a > 0) == away else 180, 0.0048, 0.0009, INK, 0.0024) for a in (-1, 1)])
    button(k, f, row[0], 0.1830, "button_parking_on", "red", brake(False), lamp="lamp_parking")
    button(k, f, row[1], 0.1830, "button_parking_off", "green", brake(True))
    button(k, f, row[2], 0.1830, "button_tunnel", "white")
    button(k, f, row[3], 0.1830, "button_wash", "black")
    rotary(k, f, row[4], 0.1840, "switch_wiper", ((-0.0170, 0.0150, "INT"), (0.0165, 0.0150, "I"), (0.0190, 0.0, "II")))
    sign(f, -0.0490, 0.1475, 0.1950, 0.1610, (row[0], "Federspeicher", "anlegen"), (row[1], "Federspeicher", "lösen"), (row[2], "Tunnelfahrt"), (row[3], "Scheibe", "waschen"), (row[4], "Scheibe", "wischen"), size=0.0052)
    blank(k, f, row[1], 0.1200)
    button(k, f, row[2], 0.1200, "button_fire", "red")
    rotary(k, f, row[3], 0.1200, "switch_override", ((-0.0193, 0.0, "AUS"), (0.0, 0.0193, "EIN"), (0.0193, 0.0070, "TEST")), start=90.0)
    button(k, f, row[4], 0.1200, "button_override", "red", lambda g: g.text("NBÜ", 0, -0.0026, 0.0078, (0.35, 0.02, 0.02)))
    sign(f, 0.0450, 0.0830, 0.1950, 0.0955, (row[2], "Quittierung", "Feueralarm"), (row[3], "Notbrems-", "überbrückung"), (row[4], "Notbremse", "überbrückt"), size=0.0050)
    # A hole with four small ones: here other vehicles have a switch for the kind of train protection.
    for a, b, r in ((0, 0, 0.0070), (-0.019, 0.018, 0.0030), (0.019, 0.018, 0.0030), (-0.019, -0.018, 0.0030), (0.019, -0.018, 0.0030)):
        f.view.disc(0.0790 + a, 0.0550 + b, r, (0.012, 0.012, 0.013))
    toggle(k, f, 0.1220, 0.0545, "switch_car_light")
    rotary(k, f, 0.1660, 0.0550, "switch_signal_lamps", ((-0.0185, 0.0110, "2"), (0.0, 0.0185, "0"), (0.0185, 0.0110, "3"), (0.0190, -0.0020, "4")), start=0.0)
    sign(f, 0.0570, 0.0145, 0.1950, 0.0270, (0.0790, "Zugbeein-", "flussung"), (0.1220, "Wagenlicht"), (0.1660, "Signallicht"), size=0.0050)
    clip(k, f, -0.050, 0.182, 0.2400)
    for s in (0.020, 0.124):
        screw(k, f, s, 0.2240)


def upper_right(k, f):
    k.plate(k.base, f, rect(0.226, 0.0, 0.540, UPPER), 0.0)
    beside(k.base, f, 1)
    for s in (0.316, 0.370, 0.424, 0.478):
        blank(k, f, s, 0.1050)
    names = (("button_speech_request", "red", "Sprechwunsch"), ("button_announcement", "white", "Durchsage"), ("button_intercom", "white", "Sprechstelle"), ("button_stop_request", "yellow", "Haltewunsch"), ("button_call", "yellow", "Zugruf"))
    for s, (name, colour, text) in zip((0.260, 0.316, 0.370, 0.424, 0.478), names):
        button(k, f, s, 0.0450, name, colour, (lambda g: g.text("H", 0, -0.0040, 0.0115, INK)) if colour == "yellow" and "stop" in name else None)
        names_ = text
        sign(f, s - 0.0265, 0.0100, s + 0.0265, 0.0215, (s, names_), size=0.0056)
    clip(k, f, 0.275, 0.470, 0.1480)
    microphone(k, f, 0.228, 0.120)


def table(k, f):
    """The place to write at the right: a plate with five screws. [a]"""
    o = rounded(rect(0.2065, 0.006, 0.5180, 0.2500), 0.006, 3)
    room.leaf(k.base, lambda a, b, h=0.0: f(a, b, h), o, 0.0040, "cab_desk", 0.0015)
    under = rect(0.200, -0.02, 0.540, TALL)
    room.flat(k.base, lambda a, b, h=0.0: f(a, b, h), under, 0.0, "cab_desk")
    for s, q in ((0.2145, 0.0230), (0.2145, 0.2330), (0.508, 0.0230), (0.508, 0.2330), (0.486, 0.0230)):
        screw(k, f, s, q, 0.0046, 0.0040)


def microphone(k, f, s, q):
    """On a bent neck at the corner of the upper right panel. [a]"""
    m = k.base
    m.lathe([(0.017, 0), (0.016, 0.006), (0.011, 0.010), (0.010, 0.026)], "sw_soft", f(s, q), f.out, 14, 40)
    curve = spline([f(s, q, 0.012), f(s + 0.002, q + 0.004, 0.045), P(0.545, -0.190, 0.400), P(0.555, -0.215, 0.480), P(0.560, -0.270, 0.560), P(0.560, -0.315, 0.585)])
    n = 60
    p = [curve(t) for t in np.linspace(0, 1, n)]
    # The neck has fine rings.
    m.tube(p, [0.0078 if i % 2 else 0.0070 for i in range(n)], "sw_soft", 7, caps=False)
    a, d = p[-1], unit(p[-1] - p[-3])
    m.lathe([(0.0080, -0.004), (0.0140, 0.002), (0.0160, 0.050), (0.0140, 0.058), (0, 0.060)], "sw_black", a, d, 14, 40)


# ---- The desk

EDGE = [(0.0, -0.261), (0.1, -0.264), (0.2, -0.275), (0.3, -0.296), (0.4, -0.324), (0.5, -0.359), (0.6, -0.402), (0.672, -0.434)]  # its front edge [a]
_edge = spline([(-u, v) for u, v in EDGE[:0:-1]] + EDGE)
REAR = 0.022  # v of its rear edge in the middle
ROUND = [(0.0, 0.0), (0.010, -0.002), (0.019, -0.009), (0.024, -0.021), (0.021, -0.086), (0.014, -0.099), (0.0, -0.104), (-0.070, -0.105)]


def front(u):
    """v of the front edge."""
    t = np.linspace(0, 1, 60)
    p = np.array([_edge(x) for x in t])
    return float(np.interp(u, p[:, 0], p[:, 1]))


def foot(side, s, n=0.0):
    """A place beside the line where a panel at the side meets the desk: s along it, n away from the driver."""
    return side * (FOOT + abs(s) * C(ACROSS[0]) + n * S(ACROSS[0])), -abs(s) * S(ACROSS[0]) + n * C(ACROSS[0])


def desk(k):
    m = k.base
    f = Frame(P(0, 0), (-1, 0, 0), (0, -1, 0))
    line = [tuple(_edge(t)) for t in np.linspace(0, 1, 42)]
    whole = line + [foot(1, 0.530), foot(1, 0.060), (0.400, 0.015), (0.388, REAR), (-0.388, REAR), (-0.400, 0.015), foot(-1, 0.060), foot(-1, 0.530)]
    pts, tris = triangulate(whole)
    for t in tris:
        q = np.array([f(*pts[i]) for i in t])
        m.add(q if newell(q)[2] > 0 else q[::-1], "cab_desk")
    lip(m, f, line, "cab_desk", ROUND)
    for side in (-1, 1):
        # Locks that hold the plate
        s, q = side * 0.362, -0.030
        m.lathe([(0.0180, 0), (0.0172, 0.0026), (0.0120, 0.0034), (0.0105, 0.0010), (0.0045, 0.0010), (0.0040, 0.0030), (0, 0.0030)], "sw_steel", f(s, q), f.out, 20, 40)
    switches(k, f)
    levers(k, f)
    for s, q, a in ((-0.081, -0.030, 10.8), (0.047, -0.027, 5.8)):
        holder(m, f, s, q, a)
    return f


def holder(m, f, s, q, angle):
    """A flat silver bar for papers on a black foot. [a]"""
    a = math.radians(angle)
    c = lambda x, y, h: f(s + x * C(a) - y * S(a), q + x * S(a) + y * C(a), h)
    block(m, c, (-0.007, -0.012, 0.0), (0.007, 0.022, 0.016), "sw_black")
    room.leaf(m, lambda x, y, h=0.0: c(x, y, 0.016 + h), rounded(rect(-0.0100, -0.068, 0.0100, 0.068), 0.0025, 2), 0.0095, "sw_silver", 0.0015)
    for y in (-0.05, 0.0):
        room.screw(m, lambda x, z, h=0.0: c(x, z, 0.0255 + h), 0, y, 0.0035, "sw_dark")


def around(u, v, angle, w, h, r=0.0012):
    """A box with its middle at (u, v), turned to the left by the angle."""
    a = math.radians(angle)
    return [(u + x * C(a) - y * S(a), v + x * S(a) + y * C(a)) for x, y in rounded(rect(-w / 2, -h / 2, w / 2, h / 2), r, 2)]


def switches(k, f):
    """The switches at both sides of the desk. They stand along its front edge. [a]"""
    def group(x, y, u, v, w, h):
        """A part of the desk with its picture. Only the labels and the buttons show it."""
        return Frame(f.o, f.right, f.up, k.sheet.region(x, y, u, v, w, h, FINE))

    def label(g, u, v, angle, w, h, texts, z=0.0054):
        t = g.view.at(u, v, angle)
        t.box(0, 0, w + 0.002, h + 0.002, SIGN)
        for x, *lines in texts:
            for i, line in enumerate(lines):
                t.text(line, x, -z * 0.34 + ((len(lines) - 1) / 2 - i) * z * 1.02, z)
        k.plate(k.base, g, around(u, v, angle, w, h), 0.0006, layer=None)
    left = group(1870, 642, -0.492, -0.290, 0.324, 0.250)
    for u, v, name, shape in ((-0.4570, -0.2510, "switch_pzb_order", "bar"), (-0.4270, -0.2415, "switch_pzb_free", "bar"), (-0.3960, -0.2315, "switch_pzb_watchful", "ball"),
                              (-0.3815, -0.1365, "switch_microphone", "ball"), (-0.3505, -0.1285, "switch_magnet_brake", "bar"), (-0.3200, -0.1180, "switch_sand", "ball"), (-0.2655, -0.0990, "switch_cab_light", "bar")):
        toggle(k, left, u, v, name, shape, 15.5, True)
    label(left, -0.4170, -0.2745, 17.5, 0.100, 0.0115, ((-0.033, "Befehl"), (0.0, "PZB frei"), (0.034, "Wachsam")))
    label(left, -0.3430, -0.1600, 15.5, 0.100, 0.0115, ((-0.033, "Makrofon"), (0.0, "Mg-Bremse"), (0.033, "Sanden")))
    label(left, -0.2230, -0.1170, 15.5, 0.108, 0.0115, ((-0.038, "Führerraum"), (-0.006, "Instrumente"), (0.030, "Display")))
    knob(k, left, -0.2340, -0.0820, "switch_gauge_light")
    knob(k, left, -0.1980, -0.0720, "switch_screen_light")
    rotary(k, left, -0.3240, -0.2010, "switch_door_side", ((-0.0190, 0.0, "L"), (0.0, 0.0185, "0"), (0.0190, 0.0, "R")), angle=15.5)
    small = 0.0100
    button(k, left, -0.2500, -0.1660, "button_doors_close", "black", lambda g: (g.stroke([(-0.0045, -0.004), (-0.0045, 0.004)], 0.0009), g.stroke([(0.0045, -0.004), (0.0045, 0.004)], 0.0009), g.arrow(-0.0035, 0, 0, 0.005, 0.0008, head=0.0022), g.arrow(0.0035, 0, 180, 0.005, 0.0008, head=0.0022)), small)
    button(k, left, -0.2070, -0.1520, "button_doors_release", "green", lambda g: (g.arrow(-0.0035, 0, 180, 0.006, 0.0008, INK, 0.0024), g.arrow(0.0035, 0, 0, 0.006, 0.0008, INK, 0.0024)), small)
    button(k, left, -0.2370, -0.2140, "button_step", "yellow", lambda g: g.stroke([(-0.005, 0.003), (0, 0.003), (0, -0.001), (0.005, -0.001)], 0.0009, INK), small)
    button(k, left, -0.1950, -0.2000, "button_doors_all", "white", lambda g: g.text("T", 0, -0.0033, 0.0095, INK), small)
    for u, v, s in ((-0.2500, -0.1880, "Türen zu"), (-0.2070, -0.1740, "Freigabe"), (-0.2370, -0.2360, "Trittstufe"), (-0.1950, -0.2220, "Türen auf")):
        label(left, u, v, 15.5, 0.030, 0.0080, ((0.0, s),), 0.0050)
    right = group(2630, 642, 0.172, -0.100, 0.200, 0.085)
    for u, v, name in ((0.2040, -0.0270, "switch_headlamps"), (0.2750, -0.0430, "switch_heating"), (0.3080, -0.0500, "switch_ventilation"), (0.3390, -0.0570, "switch_desk_light")):
        toggle(k, right, u, v, name, "bar", -12.0, True)
    knob(k, right, 0.2395, -0.0560, "switch_temperature")
    label(right, 0.2650, -0.0800, -12.0, 0.170, 0.0110, ((-0.066, "Fernlicht"), (-0.030, "Temperatur"), (0.005, "Heizung"), (0.037, "Lüfter"), (0.068, "Pult")), 0.0052)


def lever_big(k, f, u, v, name, grip, angle, r, deep, w, stick, rod):
    """A half wheel of black plastic that turns in a slot, with a stick and a grip. Its place is the middle of the slot."""
    a = math.radians(angle)
    t = Frame(f(u, v), f.right * C(a) + f.up * S(a), f.up)
    m = k.part(name, t.stand(0, 0, -deep))
    o, x, y, z = t(0, 0, -deep), -t.right, -t.up, t.out
    at = lambda p, q, h: o + x * p + y * q + z * h
    # The wheel is wider than the visible part, so that the slot stays filled when it turns.
    arc = [(r * C(b), r * S(b)) for b in np.radians(np.linspace(-34, 214, 27))]
    for e in (-1, 1):
        p = [at(e * w, *q) for q in arc]
        for i in range(1, len(p) - 1):
            q = np.array([p[0], p[i], p[i + 1]])
            m.add(q if newell(q) @ x * e > 0 else q[::-1], "sw_black")
    for p, q in zip(arc, arc[1:]):
        c = np.array([at(-w, *p), at(w, *p), at(w, *q), at(-w, *q)])
        n = [y * b[0] / r + z * b[1] / r for b in (p, p, q, q)]
        ok = newell(c) @ n[0] > 0
        m.add(c if ok else c[::-1], "sw_black", n if ok else n[::-1])
    # A white line on its back shows the position.
    block(m, at, (-w, -0.0008, r - 0.002), (w, 0.0008, r + 0.0004), "sw_white")
    h = r + stick
    if grip == "bulb":
        # A thick neck and a round cap
        p = [(rod + 0.004, r - 0.004), (rod, r + 0.012), (rod - 0.0015, h - 0.010), (0.0165, h - 0.006), (0.0195, h + 0.002), (0.0198, h + 0.016), (0.0170, h + 0.025), (0.0100, h + 0.0295), (0, h + 0.0305)]
        m.lathe(p, "sw_black", o, z, 20, 50)
    else:
        m.cyl(at(0, 0, r - 0.004), at(0, 0, h + 0.004), rod, "sw_steel", 12, caps=False)
        ball(m, at(0, 0, h + 0.010), 0.0155, z, "sw_black", 16)


def levers(k, f):
    """The lever for traction and retarder, and the lever of the brake valve at its right. Each has a silver plate with its scale. [a]"""
    for i, (u, v, angle, name, marks, wide, long) in enumerate((
            (0.3470, -0.1950, -13.5, "lever_power", ((0.046, "100"), (0.0, "0"), (-0.046, "100")), 0.0270, 0.1090),
            (0.4570, -0.2500, -15.0, "lever_brake", ((0.047, "FÜ"), (0.030, "F"), (0.012, "1"), (-0.030, "VB"), (-0.047, "SB")), 0.0110, 0.1160))):
        g = Frame(f.o, f.right, f.up)
        x0, y0 = u - 0.065, v - 0.075
        g.view = k.sheet.region(1870 + 320 * i, 1240, x0, y0, 0.130, 0.150, FINE)
        g.view.box(u, v, 0.130, 0.150, COLOURS["desk"])
        a = g.view.at(u, v, angle)
        left = -wide / 2 - 0.0150
        a.box(0, 0, wide, long, (0.012, 0.012, 0.012))
        a.box(left, 0, 0.0235, 0.112, COLOURS["steel"])
        for y, s in marks:
            a.stroke([(left + 0.0070, y), (left + 0.0112, y)], 0.0009, INK)
            a.text(s, left + 0.0055, y - 0.0018, 0.0056, INK, align=1)
        # Traction is above the middle, the brakes are below it: wider towards the end.
        for top, colour in (((0.040, (0.02, 0.25, 0.60)), (-0.040, (0.75, 0.30, 0.02))) if i == 0 else ((-0.026, (0.75, 0.10, 0.05)),)):
            low = 0.004 if top > 0 else -0.004 if i == 0 else 0.010
            a.fill([(left + 0.0095, low), (left + 0.0105, low), (left + 0.0105, top), (left + 0.0065, top)], colour)
        place = lambda x: (u + x * C(math.radians(angle)), v + x * S(math.radians(angle)))
        k.plate(k.base, g, around(*place(left), angle, 0.0230, 0.1115), 0.0008, layer=0)
        k.plate(k.base, g, around(u, v, angle, wide - 0.001, long - 0.001), 0.0004, layer=None)
        if i == 0:
            lever_big(k, f, u, v, name, "bulb", angle, 0.056, 0.020, 0.0120, 0.050, 0.0105)
        else:
            lever_big(k, f, u, v, name, "ball", angle, 0.064, 0.030, 0.0042, 0.052, 0.0052)


# ---- The cover over the panels, with a tower at each end

CREST, TOWER = 0.232, 0.373  # w of its edge above the middle panel, and above both towers [a]
LIP = [(-0.7787, -0.3727), (-0.676, -0.2344), (-0.573, -0.096), (-0.470, 0.030), (-0.380, 0.072), (-0.280, 0.095), (-0.140, 0.105), (0, 0.107)]  # its edge: u, v [a]
SLOPE = 0.495  # down to the windscreen [3]
STEP = (0.536, 0.554, 0.565, 0.573, 0.579, 0.583, 0.586, 0.590, 0.595, 0.603, 0.615), (0, 0.03, 0.08, 0.17, 0.30, 0.45, 0.62, 0.80, 0.92, 0.985, 1)  # u, and how far up to the tower [a]


def cover(k):
    m = k.base
    curve = spline(LIP + [(-u, v) for u, v in LIP[-2::-1]])
    ts = np.linspace(0, 1, 600)
    fine = np.array([curve(t) for t in ts])
    us = [0.06 * i for i in range(9)] + [0.52, *STEP[0], 0.65, 0.70, -LIP[0][0]]
    us = [-u for u in us[:0:-1]] + us
    t = np.interp(us, fine[:, 0], ts)
    p = np.array([curve(x) for x in t])
    d = np.array([unit(np.append(curve(min(x + 0.004, 1)) - curve(max(x - 0.004, 0)), 0))[:2] for x in t])
    w = np.stack([-d[:, 1], d[:, 0]], 1)
    ring = [(-q[0], AHEAD - q[1]) for q in room.around(DESK + 0.02, 0.066)]
    # It stays high above the panel and its clip, then it goes down to the windscreen.
    general = lambda v: float(np.interp(v, (0.165, 0.190, 0.215, 0.250, 0.320, 0.400), (CREST - 0.001, 0.225, 0.213, 0.188, 0.130, 0.066))) - SLOPE * max(0.0, v - 0.400)
    rows = []
    for q, e in zip(p, w):
        far = 0.10
        while far < 1.1 and inside(tuple(q + e * far), ring):
            far += 0.005
        # At the ends, the cover stops behind the tower. [a]
        far = float(np.interp(abs(q[0]), (0.598, 0.640), (far, min(far, 0.192))))
        c = float(np.interp(abs(q[0]), *STEP))
        deep = float(np.interp(abs(q[0]), (0.38, 0.47), (0.100, 0.052)))
        top = CREST + (TOWER - CREST) * c
        mix = lambda a, b: a + (b - a) * c
        # Behind its edge, the tower becomes narrower.
        back = lambda a: float(np.interp(abs(q[0]) - 0.15 * max(0.0, a - 0.05), *STEP))
        line = [(deep, top - 0.021), (0.010, top - 0.023), (0.003, top - 0.019), (0.0, top - 0.012), (0.002, top - 0.005), (0.009, top - 0.001), (0.020, top)]
        floor = lambda a: general((q + e * a)[1])
        for a, b, h in ((0.045, 0.140, 0.0), (0.080, 0.158, 0.006), (0.115, 0.170, 0.022), (0.150, 0.184, 0.060)):
            x = mix(a, b)
            line.append((x, floor(x) + (max(TOWER - h, floor(x)) - floor(x)) * back(x)))
        last = line[-1][0]
        for j, g in enumerate((0.06, 0.3, 0.55, 0.8, 1.0)):
            x = last + (far - last) * g
            line.append((x, floor(x)))
        line.append((far + 0.002, -0.10))
        rows.append([P(*(q + e * a), h) for a, h in line])
    R = np.array(rows)
    i = len(us) // 2
    m.grid(R, "cab_desk", flip=np.cross(R[i + 1][6] - R[i][6], R[i][7] - R[i][6])[2] < 0)
    outlets(m, R)
    for side, i in ((-1, 0), (1, len(us) - 1)):
        end(m, side, p[i], [(float(np.linalg.norm((a - R[i][3])[:2])), a[2] - DESK) for a in R[i][6:]])


def outlets(m, R):
    """Three rows of slots for warm air below the windscreen. [3]"""
    for row in range(3):
        g = 0.52 + 0.06 * row
        for u in np.arange(-0.02, 0.38, 0.030):
            x = -(u + 0.015 * (row % 2))
            line = []
            for j in (11, 12):
                c = R[:, j]
                i = next(i for i in range(len(c) - 1) if (c[i][0] - x) * (c[i + 1][0] - x) <= 0)
                line.append(c[i] + (c[i + 1] - c[i]) * (x - c[i][0]) / (c[i + 1][0] - c[i][0]))
            a = line[0] + (line[1] - line[0]) * (g - 0.3)
            e = unit(line[1] - line[0])
            n = unit(np.cross(e, V(1, 0, 0)))
            n = n if n[2] > 0 else -n
            q = np.array([a + V(-0.009, 0, 0) + n * 0.0012, a + V(0.009, 0, 0) + n * 0.0012, a + V(0.009, 0, 0) + e * 0.008 + n * 0.0012, a + V(-0.009, 0, 0) + e * 0.008 + n * 0.0012])
            m.add(q if newell(q) @ n > 0 else q[::-1], "sw_dark")


def end(m, side, lip_, top):
    """The plate at the end of the desk, up to the cover. At the right end it has a mushroom button and a handle. [a]"""
    n0 = 0.110
    line = [(-0.030, -0.105), (-0.034, -0.060), (-0.030, -0.018), (-0.014, 0.002), (0.147, 0.200), (0.150, 0.240), (0.143, 0.290), (0.124, 0.325), (n0, 0.350), (n0 + 0.003, 0.367)]
    line += [(n0 + a, h - 0.001) for a, h in top[:-1]] + [(n0 + top[-1][0] - 0.002, -0.10)]
    thick = 0.022
    ex = P(*foot(side, 0, 1)) - P(*foot(side, 0, 0))
    o = P(*foot(side, WIDE))
    inner = P(*foot(side, WIDE - thick))
    out = unit(o - inner)
    for c, n in ((o, out), (inner, -out)):
        pts, tris = triangulate(line)
        for t in tris:
            q = np.array([c + ex * pts[i][0] + V(0, 0, pts[i][1]) for i in t])
            m.add(q if newell(q) @ n > 0 else q[::-1], "cab_desk")
    closed = line + line[:1]
    for (a, b), (c, d) in zip(closed, closed[1:]):
        q = np.array([o + ex * a + V(0, 0, b), o + ex * c + V(0, 0, d), inner + ex * c + V(0, 0, d), inner + ex * a + V(0, 0, b)])
        away = ex * (b - d) + V(0, 0, c - a)
        m.add(q if newell(q) @ away > 0 else q[::-1], "cab_desk")
    return o, ex, out


def ends(k):
    """On the right end of the desk. [a]"""
    m = k.base
    o = P(*foot(1, WIDE))
    f = Frame(o, P(*foot(1, 0, 1)) - P(*foot(1, 0, 0)), (0, 0, 1))
    if f.out @ (o - P(*foot(1, 0))) < 0:
        f = Frame(o, P(*foot(1, 0, 0)) - P(*foot(1, 0, 1)), (0, 0, 1))
    s = float((P(0.741, -0.425) - o) @ f.right)
    m.lathe([(0.0190, 0), (0.0185, 0.006), (0.0130, 0.008), (0.0130, 0.016)], "sw_black", f(s, -0.050), f.out, 20, 40)
    p = k.part("button_stop", f.stand(s, -0.050))
    p.lathe([(0.0110, 0.006), (0.0110, 0.018), (0.0185, 0.022), (0.0198, 0.028), (0.0192, 0.036), (0.0165, 0.0395), (0, 0.0405)], "sw_red", f(s, -0.050), f.out, 22, 40)
    away = math.copysign(1, s)
    room.rail(m, f(s + away * 0.045, 0.010), f(s + away * 0.145, -0.045), f.out, 0.0095, "sw_black", 0.042)


def telephone(k):
    """A handset in its cradle on the left tower, with a coiled cord. [a]"""
    m = k.base
    o = P(*foot(-1, 0.400, 0.175), TOWER)
    r = unit(P(*foot(-1, 0.0)) - P(*foot(-1, 0.1)))
    f = Frame(o, r, (0, 0, 1))
    c = lambda a, b, h: f(a, h, -b)
    block(m, lambda a, b, h: c(a, b, h), (-0.105, -0.035, 0.0), (0.105, 0.035, 0.018), "sw_soft")
    # The handset lies on it: a bar with two thick ends
    path = [c(a, 0, h) for a, h in ((-0.104, 0.030), (-0.098, 0.050), (-0.070, 0.064), (-0.030, 0.070), (0.030, 0.070), (0.070, 0.064), (0.098, 0.050), (0.104, 0.030))]
    m.tube(path, [0.020, 0.026, 0.022, 0.0165, 0.0165, 0.022, 0.026, 0.020], "sw_black", 10)
    a = c(-0.108, 0, 0.040)
    e = P(*foot(-1, WIDE + 0.030, 0.155), 0)
    coil(m, [a, e + V(0.006, 0, TOWER - 0.030), e + V(0.014, 0.012, TOWER - 0.120), e + V(0.014, -0.020, TOWER - 0.175), e + V(0.006, -0.060, TOWER - 0.110), e + V(-0.030, -0.080, TOWER - 0.050)], 0.0095, 0.0030, 30)


# ---- Below the desk

def below(k):
    m = k.base
    low = -0.105
    f = Frame(P(0, 0), (-1, 0, 0), (0, -1, 0))
    high = FLOOR - DESK
    # Cupboards on both sides of the feet, then a box up to the wall [a]
    for side, line in ((-1, [(0.250, 0.095), (0.250, -0.165), (0.385, -0.215), (0.580, -0.322)]), (1, [(0.310, 0.095), (0.310, -0.165), (0.420, -0.215), (0.580, -0.322)])):
        q = [(side * a, b) for a, b in line]
        for a, b in zip(q, q[1:]):
            c = np.array([P(*a, high), P(*b, high), P(*b, low), P(*a, low)])
            out = V(a[1] - b[1], 0, 0)
            n = newell(c)
            want = P(0, -0.6) - c.mean(0)
            m.add(c if n @ want > 0 else c[::-1], "cab_cover")
            c = np.array([P(*a, high), P(*b, high), P(*b, high + 0.07), P(*a, high + 0.07)])
            c = c if newell(c) @ want > 0 else c[::-1]
            m.add(c + unit(newell(c)) * 0.004, "cab_kick")
        # The door has beveled corners and two locks that a tool opens.
        a, b = P(*q[2], high), P(*q[3], high)
        a, b = (a, b) if side > 0 else (b, a)
        g = Frame(a, b - a, (0, 0, 1))
        wide, t = float(np.linalg.norm(b - a)), low - high
        o = [(0.016, 0.20), (wide - 0.016, 0.20), (wide - 0.016, t - 0.10), (wide - 0.055, t - 0.035), (0.055, t - 0.035), (0.016, t - 0.10)]
        room.leaf(m, lambda p, r, h=0.0: g(p, r, h), rounded(o, 0.012, 2), 0.010, "cab_cover", 0.005)
        for s in (0.040, wide - 0.040):
            lock(m, lambda p, r, h=0.0: g(p, r, h + 0.010), s, t - 0.125)
        if side < 0:
            # A socket in a black plate
            room.leaf(m, lambda p, r, h=0.0: g(p, r, h + 0.010), rounded(rect(wide / 2 - 0.045, t - 0.215, wide / 2 + 0.030, t - 0.135), 0.008, 2), 0.006, "sw_soft", 0.002)
            m.lathe([(0.021, 0.016), (0.020, 0.024), (0.015, 0.026), (0.013, 0.020), (0, 0.020)], "sw_black", g(wide / 2 - 0.0075, t - 0.175), g.out, 18, 40)
    # Behind the feet: plate with raised drops, and a silver cover with screws
    back = 0.090
    u0, u1 = -0.250, 0.310
    z0, z1, v0 = high + 0.13, -0.610, -0.215
    m.add([P(u0, back, z1), P(u1, back, z1), P(u1, back, low), P(u0, back, low)], "cab_plate")
    m.add([P(u0, v0, z0), P(u1, v0, z0), P(u1, back, z1), P(u0, back, z1)], "cab_plate")
    m.add([P(u0, v0, high), P(u1, v0, high), P(u1, v0, z0), P(u0, v0, z0)], "cab_kick")
    m.tube([P(u0, v0, z0), P(u1, v0, z0)], 0.005, "sw_steel", 6)
    g = Frame(P(0, back), (-1, 0, 0), (0, 0, 1))
    room.leaf(m, lambda a, b, h=0.0: g(a, b, h), rect(-0.140, -0.495, 0.210, -0.340, 0.006, 2), 0.010, "sw_silver", 0.003)
    for s in (-0.120, 0.035, 0.190):
        for q in (-0.475, -0.360):
            room.screw(m, lambda a, b, h=0.0: g(a, b, h + 0.010), s, q, 0.006, "sw_dark")
    # The pedal of the vigilance device lies on the slope.
    e = Frame(P(0.030, v0, z0), (-1, 0, 0), P(0.030, back, z1) - P(0.030, v0, z0))
    u, v, w, l = 0.0, 0.245, 0.110, 0.065
    p = k.part("pedal_sifa", e.stand(u, v - l, 0.008))
    c = lambda a, b, h: e(u + a, v + b, h)
    block(m, c, (-w - 0.008, -l - 0.010, 0.0), (w + 0.008, l + 0.008, 0.004), "sw_soft")
    block(p, c, (-w, -l, 0.026), (w, l, 0.032), "sw_grey")
    for s in (-1, 1):
        block(p, c, (s * w - 0.002, -l, 0.006), (s * w + 0.002, l, 0.028), "sw_grey")
    for i in range(5):
        block(p, c, (-w + 0.012, -0.045 + 0.0225 * i - 0.003, 0.032), (w - 0.012, -0.045 + 0.0225 * i + 0.003, 0.0345), "sw_soft")
    # The underside of the desk is dark.
    line = [(float(a), float(b) + 0.05) for a, b in (_edge(t) for t in np.linspace(0, 1, 20))] + [(0.64, back), (-0.64, back)]
    pts, tris = triangulate(line)
    for t in tris:
        q = np.array([P(*pts[i], low) for i in t])
        m.add(q if newell(q)[2] < 0 else q[::-1], "cab_kick")


def lock(m, at, s, q):
    """A black lock for a square key. [a]"""
    out = at(0, 0, 1) - at(0, 0, 0)
    m.lathe([(0.0130, 0), (0.0125, 0.003), (0.0085, 0.0038), (0.0080, 0.001), (0.0035, 0.001), (0.0032, 0.0035), (0, 0.0035)], "sw_black", at(s, q), out, 14, 40)


def build(shift):
    """Everything of the cab: the fixed pieces, the parts as (name, shape, place), and the picture of the panels. `shift`: along the car."""
    k = Kit()
    wall(k)
    desk(k)
    cover(k)
    ends(k)
    telephone(k)
    below(k)
    room.build(k)
    base, parts = k.finish()
    m = move(0, shift, 0)
    return Mesh().extend(base, m), [(n, p, m @ place) for n, p, place in parts], k.sheet, [Mesh().extend(f, m) for f in k.flat]
