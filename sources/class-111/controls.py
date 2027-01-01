"""Levers, switches, displays and round instruments of the desk. Most of them are those of the class 101, whose desk is a later form of the same
one: the standard desk of 1974."""
import math
import numpy as np
from kit import *
from measures import *

FIELD = (0.045, 0.045, 0.047)
CREAM = (0.86, 0.85, 0.74)  # the writing on the dials
GREEN = (0.335, 0.435, 0.345)  # the lacquer of the desk, as in "Führerstand Baureihe 111.jpg"; sRGB


# ---- Things on the desk

def place(k, f, u, v, w, h, angle=0.0, scale=1.6, up=0.0):
    """A field of w x h around (u, v), turned to the left by degrees, with room in the picture."""
    a = math.radians(angle)
    right = f.right * math.cos(a) + f.up * math.sin(a)
    return Frame(f(u, v, up), right, np.cross(f.out, right), k.region(w, h, -w / 2, -h / 2, scale))


def black(k, f, u, v, w, h, angle=0.0, thick=0.003, r=0.003, corner=0.0065, scale=1.6):
    """A black plate with screws in its corners. Gives the place on its top."""
    g = place(k, f, u, v, w, h, angle, scale)
    k.slab(k.base, g, rounded(rect(-w / 2, -h / 2, w / 2, h / 2), r, 2), 0.0, thick, "plate", layer=0)
    top = Frame(g(0, 0, thick), g.right, g.up, g.view)
    if corner:
        for a in (-1, 1):
            for b in (-1, 1):
                mark(top.view, a * (w / 2 - corner), b * (h / 2 - corner))
    return top


def mark(g, u, v, r=0.0026):
    """A small screw with a cross."""
    g.raise_disc(u, v, r * 1.1, -0.0004)
    g.disc(u, v, r, (0.30, 0.30, 0.31))
    for a in (25, 115):
        g.at(u, v, a).stroke([(-r * 0.6, 0), (r * 0.6, 0)], r * 0.34, (0.03, 0.03, 0.03))


def small_lever(k, f, u, v, name, shape="bar", colour="gloss"):
    """A lever in a slot with a light floor."""
    w = 0.0135 if shape != "wide" else 0.030
    f.view.box(u, v, w + 0.003, 0.031, (0.012, 0.012, 0.012))
    f.view.box(u, v - 0.0125, w, 0.0055, (0.40, 0.34, 0.27))
    pivot = f.stand(u, v, 0.0)
    m = k.part(name, pivot) if name else k.base
    at = lambda a, b, c: f(u + a, v + b, c)
    if shape == "bar":
        prism(m, at, [(-0.0062, 0.0005), (0.0062, 0.0005), (0.0050, 0.026), (0.0045, 0.0285), (-0.0045, 0.0285), (-0.0050, 0.026)], 0.0058, "sw_" + colour)
    elif shape == "ball":
        m.cyl(at(0, 0, 0.0005), at(0, 0, 0.026), 0.0050, "sw_soft", 8, caps=False)
        ball(m, at(0, 0, 0.0345), 0.0135, f.out, "sw_" + colour, 12)
    elif shape == "wide":
        block(m, at, (-0.012, -0.004, 0.0005), (0.012, 0.004, 0.016), "sw_soft")
        m.cyl(at(-0.0145, 0, 0.020), at(0.0145, 0, 0.020), 0.0072, "sw_gloss", 12)
    elif shape == "pointed":
        m.lathe([(0.0150, 0.0), (0.0145, 0.007), (0.0, 0.008)], "sw_soft", f(u, v), f.out, 16, 40)
        prism(m, at, [(-0.0035, 0.007), (0.0035, 0.007), (0.0030, 0.026), (-0.0030, 0.026)], 0.0055, "sw_" + colour)
        block(m, at, (-0.0008, -0.0030, 0.0263), (0.0008, 0.0030, 0.0266), "sw_white")


def prism(m, at, shape, half, mat):
    """An upright shape (across, height) made thick along v."""
    shape = ccw(shape)
    faces = [[at(a, -half, c) for a, c in shape], [at(a, half, c) for a, c in shape[::-1]]]
    n = len(shape)
    faces += [[at(shape[i][0], -half, shape[i][1]), at(shape[i][0], half, shape[i][1]), at(shape[(i + 1) % n][0], half, shape[(i + 1) % n][1]), at(shape[(i + 1) % n][0], -half, shape[(i + 1) % n][1])] for i in range(n)]
    centre = np.mean([p for q in faces for p in q], 0)
    for q in faces:
        q = np.array(q)
        m.add(q if newell(q) @ (q.mean(0) - centre) > 0 else q[::-1], mat)


def push(k, f, u, v, name, w, h, up=0.0022, mark_=None):
    """A flat key: what is drawn at its place goes with it."""
    k.slab(k.part(name, f.stand(u, v)), f, rect(u - w / 2, v - h / 2, u + w / 2, v + h / 2, 0.001, 1), 0.0, up, "plate")


def knob(k, f, u, v, name, r=0.011, pointer=True):
    m = k.part(name, f.stand(u, v)) if name else k.base
    m.lathe([(r + 0.002, 0.0), (r + 0.0015, 0.003), (r, 0.0035), (r * 0.94, 0.015), (r * 0.85, 0.0165), (0, 0.0165)], "sw_gloss", f(u, v), f.out, 14, 40)
    if pointer:
        block(m, lambda a, b, c: f(u + a, v + b, c), (-0.0008, 0.0, 0.0166), (0.0008, r * 0.8, 0.0170), "sw_white")


def cam(k, f, u, v, name, w=0.036):
    """A square rotary switch with a bar to grip."""
    g = f.view
    g.box(u, v, w, w, (0.045, 0.045, 0.047))
    k.slab(k.base, f, rounded(rect(u - w / 2, v - w / 2, u + w / 2, v + w / 2), 0.003, 1), 0.0, 0.004, "soft")
    m = k.part(name, f.stand(u, v)) if name else k.base
    m.lathe([(0.0130, 0.004), (0.0125, 0.010), (0.0, 0.0105)], "sw_gloss", f(u, v), f.out, 14, 40)
    block(m, lambda a, b, c: f(u + a, v + b, c), (-0.0034, -0.0125, 0.0105), (0.0034, 0.0125, 0.022), "sw_gloss")
    block(m, lambda a, b, c: f(u + a, v + b, c), (-0.0007, 0.002, 0.0221), (0.0007, 0.0115, 0.0224), "sw_white")


def quadrant(k, f, u, v, name, kind, wide=0.0135, r=0.060, deep=0.045, shift=0.0):
    """A lever on a drum that comes out of the plate. It turns around the middle of the drum."""
    half = math.sqrt(r * r - deep * deep)
    f.view.box(u, v, 2 * wide + 0.006, 2 * half + 0.010, (0.010, 0.010, 0.010))
    o = f(u, v, -deep)
    x, y, z = -f.right, -f.up, f.out
    m = k.part(name, f.stand(u, v, -deep))
    at = lambda a, b, c: o + f.right * a + f.up * b + z * c
    reach = math.radians(62)
    arc = [(r * math.sin(t), r * math.cos(t)) for t in np.linspace(-reach, reach, 18)]
    for p, q in zip(arc, arc[1:]):
        c = [at(-wide, *p), at(wide, *p), at(wide, *q), at(-wide, *q)]
        n = [unit(f.up * w[0] + z * w[1]) for w in (p, p, q, q)]
        m.add(c, "sw_drum", n)
        for s in (-1, 1):
            c = [at(s * wide, *p), at(s * wide, *q), at(s * wide, q[0] * 0.62, q[1] * 0.62), at(s * wide, p[0] * 0.62, p[1] * 0.62)]
            m.add(c if newell(np.array(c)) @ f.right * s > 0 else c[::-1], "sw_soft")
    top = o + f.right * shift
    if kind == "pear":
        # Narrow at the foot and thick at its end, polished
        m.lathe([(0.0098, r - 0.004), (0.0094, r + 0.022), (0.0125, r + 0.042), (0.0180, r + 0.062), (0.0212, r + 0.078), (0.0212, r + 0.086), (0.0180, r + 0.095), (0.0100, r + 0.100), (0.0, r + 0.1012)], "sw_gloss", top, z, 18, 60)
    elif kind == "ball":
        m.cyl(at(0, 0, r - 0.003), at(0, 0, r + 0.086), 0.0058, "sw_black", 10, caps=False)
        ball(m, at(0, 0, r + 0.102), 0.0205, z, "sw_gloss", 18)
    else:
        block(m, at, (-0.0088, -0.0045, r - 0.003), (0.0088, 0.0045, r + 0.075), "sw_wood" if kind == "grip" else "sw_black")
        m.lathe([(0.0125, r + 0.070), (0.0155, r + 0.074), (0.0190, r + 0.112), (0.0175, r + 0.117), (0.0, r + 0.118)], "sw_gloss", at(0, 0, 0), z, 16, 40)


# ---- Displays

def keys(g, places, w, h=None, colour=WHITE, line=0.0009, back=(0.03, 0.03, 0.032)):
    """Places are (name, u, v, text or drawing), maybe with the width of the key."""
    for name, u, v, draw, *more in places:
        a = more[0] if more else w
        b = more[1] if len(more) > 1 else h or w
        p = rounded(rect(u - a / 2, v - b / 2, u + a / 2, v + b / 2), min(a, b) * 0.16, 2)
        g.fill(p, back)
        g.stroke(p, line, colour, closed=True)
        if callable(draw):
            draw(g.at(u, v))
        elif draw:
            g.text(draw, u - a / 2 + 0.0022, v + b / 2 - 0.0062, 0.0050, colour, align=0)


tri = lambda a, s=1.0: lambda q: q.at(0, 0, a).fill([(0.0032 * s, 0), (-0.0022 * s, 0.0032 * s), (-0.0022 * s, -0.0032 * s)])


def terminal(k, f, u, v, w, h, id, colour, active, dy=0.0, back=FIELD, sticker=False):
    """A screen of 10.4 inches with the keys of all these terminals: nine above, ten below, and some on the right."""
    g = place(k, f, u, v, w, h)
    hole = rect(-0.1055, dy - 0.079, 0.1055, dy + 0.079)
    outline = rounded(rect(-w / 2, -h / 2, w / 2, h / 2), 0.004, 2)
    g.view.fill(rect(-w / 2, -h / 2, w / 2, h / 2), back)
    k.slab(k.base, g, outline, 0.0, 0.010, "plate", hole, layer=0)
    q = g.view
    q.box(0, dy, 0.2160, 0.1630, (0.02, 0.02, 0.021))
    top, low = dy + 0.0955, dy - 0.0955
    bright = lambda c: (c.disc(0, 0, 0.0014), [c.at(0, 0, a).stroke([(0.0024, 0), (0.0040, 0)], 0.0006) for a in range(0, 360, 45)])
    contrast = lambda c: (c.ring(0, 0, 0.0030, 0.0007), c.fill([(0.003 * math.cos(a), 0.003 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 10)]))
    size = 0.0150
    above = [("light", -0.098, bright), ("s", -0.076, "S"), ("i", -0.054, "i"), ("st", -0.0235, "St", 0.036), ("v1", 0.007, "V>0"), ("v0", 0.029, "V=0"), ("bright", 0.051, bright), ("contrast", 0.073, contrast), ("ud", 0.095, "UD")]
    keys(q, [(n, a, top, d, *m) for n, a, d, *m in above], size, colour=colour)
    keys(q, [(str((i + 1) % 10), -0.0965 + 0.0214 * i, low, str((i + 1) % 10)) for i in range(10)], size, colour=colour)
    side = 0.1055 + (w / 2 - 0.1055) * 0.52
    if id == "mtd":
        keys(q, [("c", side, dy + 0.060, "C"), ("up", side, dy + 0.040, tri(90)), ("down", side, dy + 0.020, tri(-90)), ("e", side, dy - 0.014, "E", size, 0.042), ("dot", side, dy - 0.047, lambda c: c.disc(0, 0, 0.0018))], size, colour=colour)
        for i, a in enumerate((0.0, -0.007, -0.014)):
            q.disc(-w / 2 + 0.0185, dy + a - 0.004, 0.0016, ((0.75, 0.75, 0.72), (0.30, 0.05, 0.04), (0.75, 0.75, 0.72))[i])
    else:
        keys(q, [(n, side, dy + 0.066 - 0.0268 * i, d) for i, (n, d) in enumerate((("c", "C"), ("left", tri(180)), ("right", tri(0)), ("up", tri(90)), ("down", tri(-90)), ("e", "E")))], size, colour=colour)
    if sticker:
        q.box(-w / 2 + 0.018, 0.020, 0.018, 0.062, (0.80, 0.79, 0.72))
        for a in (-0.018, 0.018):
            q.ring(-w / 2 + 0.018, 0.020 + a, 0.0024, 0.0006, (0.3, 0.3, 0.3))
    for a in (-1, 1):
        for b in (-1, 1):
            mark(q, a * (w / 2 - 0.0065), b * (h / 2 - 0.0065), 0.0024)
    for name in active:
        a = -0.0965 + 0.0214 * ((int(name) - 1) % 10)
        k.slab(k.part(f"{id}_key_{name}", g.pivot(a, low, 0.010)), g, rect(a - size / 2, low - size / 2, a + size / 2, low + size / 2), 0.010, 0.0120, "plate")
    screen(k, g, 0, dy, 0.2110, 0.1580, f"screen_{id}", 0.0070)


def radio(k, f, u, v):
    """The train radio: a dark grey unit on a black plate."""
    g = place(k, f, u, v, 0.335, 0.158)
    q = g.view
    k.slab(k.base, g, rounded(rect(-0.1675, -0.079, 0.1675, 0.079), 0.003, 1), 0.0, 0.004, "plate", layer=0)
    for a in (-1, 1):
        for b in (-1, 1):
            mark(q, a * 0.158, b * 0.0695, 0.0036)
    unit_ = rect(-0.148, -0.060, 0.148, 0.060)
    q.fill(unit_, (0.105, 0.108, 0.112))
    hole = rect(-0.076, -0.028, 0.100, 0.044)
    k.slab(k.base, g, rounded(unit_, 0.006, 2), 0.004, 0.013, "bezel", hole, layer=1)
    q.box(0.012, 0.008, 0.181, 0.077, (0.03, 0.03, 0.032))
    size = 0.0128
    lift = lambda text: lambda c: c.text(text, 0, -0.0030, 0.0082)
    places = [(str((i + 1) % 10), -0.0605 + 0.0166 * i, -0.0465, lift(str((i + 1) % 10))) for i in range(10)]
    places += [(f"f{i}", -0.0905, 0.034 - 0.0165 * i, lift(str(11 + i))) for i in range(4)]
    signs = (lift("!"), lambda c: c.box(0, 0, 0.006, 0.004), lambda c: (c.box(-0.002, 0, 0.002, 0.003), c.fill([(-0.001, 0.0015), (0.002, 0.004), (0.002, -0.004), (-0.001, -0.0015)])), lambda c: (c.box(0, -0.0015, 0.007, 0.004), c.stroke([(-0.004, 0.003), (0.004, 0.003)], 0.0012)))
    places += [(f"s{i}", -0.1130, 0.017 - 0.0165 * i, s) for i, s in enumerate(signs)]
    places += [("r", 0.1185, 0.034, lift("R")), ("u", 0.1185, 0.0155, tri(90)), ("d", 0.1185, -0.0005, tri(-90)), ("n", 0.1185, -0.0165, lift("E"))]
    keys(q, places, size, line=0.0008)
    q.disc(-0.1160, 0.0400, 0.0085, (0.42, 0.03, 0.04))
    q.ring(-0.1160, 0.0400, 0.0048, 0.0014, (0.12, 0.01, 0.02), start=-60, end=200)
    p = rounded(rect(-0.1425, 0.0065, -0.1275, 0.0175), 0.002, 1)
    q.fill(p, (0.82, 0.81, 0.76))
    q.text("OK", -0.135, 0.0095, 0.0050, INK)
    screen(k, g, 0.012, 0.008, 0.1760, 0.0720, "screen_radio", 0.0100)


# ---- Instruments

def polar(r, degrees):
    a = math.radians(degrees)
    return r * math.sin(a), r * math.cos(a)


def dial(k, f, u, v, r, depth=0.011):
    """The housing of a round instrument: a ring that is polished inside. Gives the place of its face."""
    o = f(u, v)
    k.base.lathe([(r, 0), (r, depth * 0.7), (r * 0.985, depth * 0.95), (r * 0.955, depth), (r * 0.925, depth * 0.92), (r * 0.895, 0.0035)], "sw_gloss", o, f.out, 32, 50)
    f.view.disc(u, v, r, (0.022, 0.022, 0.024))
    return f.view.at(u, v)


def needle(k, f, u, v, name, r, colour, up, width=0.0022, tail=0.0, kind="needle"):
    """Points upwards at 0; it turns around Y of its place, which goes into the panel."""
    m = k.part(name, f.pivot(u, v, up))
    if kind == "needle":
        shape = [(-width * 0.5, -tail), (width * 0.5, -tail), (width, 0), (width * 0.95, r * 0.55), (width * 0.30, r * 0.70), (width * 0.25, r), (-width * 0.25, r), (-width * 0.30, r * 0.70), (-width * 0.95, r * 0.55), (-width, 0)]
    else:
        shape = [(0, r - 0.008), (0.0036, r), (-0.0036, r)]
    flat(m, lambda a, b, h=0.0: f(u + a, v + b, h), shape, up, "sw_" + colour)


def hourglass(c, u, v, s):
    s *= 0.0075
    c.stroke([(u - s * 0.7, v + s), (u + s * 0.7, v + s), (u - s * 0.25, v), (u + s * 0.7, v - s), (u - s * 0.7, v - s), (u + s * 0.25, v)][:1] + [(u + s * 0.7, v + s), (u + s * 0.2, v), (u + s * 0.7, v - s), (u - s * 0.7, v - s), (u - s * 0.2, v)], 0.0009, CREAM, closed=True)
