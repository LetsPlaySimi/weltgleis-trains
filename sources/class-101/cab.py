"""The desk of the driver, after [6] in measures.py and "DB AG 101 Führerstand.jpg" on Wikimedia Commons. What the switches are for, and
their order below the desk, is from the driver's manual of another simulator; no picture or model of it was used."""
import math
import numpy as np
import room
from kit import *
from measures import *
from sheet import DIM

FIELD = (0.045, 0.045, 0.047)
CREAM = (0.86, 0.85, 0.74)  # the writing on the dials
WALL, TUBE = "cab_wall", "sw_tube"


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
        block(m, at, (-0.0088, -0.0045, r - 0.003), (0.0088, 0.0045, r + 0.075), "sw_black")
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


def instruments(k, f, middle, height):
    """The black plate with force, distance and speed, and the two rows of lamps below them."""
    w, h = 0.420, 0.238
    g = place(k, f, middle, height, w, h, scale=1.9)
    k.slab(k.base, g, rounded(rect(-w / 2, -h / 2, w / 2, h / 2), 0.003, 1), 0.0, 0.006, "plate", layer=0)
    f = Frame(g(0, 0, 0.006), g.right, g.up, g.view)
    q = f.view
    for a in (-1, 1):
        for b in (-1, 1):
            mark(q, a * 0.198, b * 0.108, 0.0046)
    r = 0.0690
    # Force: braking to the left up to 150 kN of the locomotive, driving to the right up to 80 kN of each motor
    u, v = -0.108, 0.028
    c = dial(k, f, u, v, r)
    turn_b, turn_t = 118 / 150, 116 / 80
    c.ring(0, 0, 0.0460, 0.0008, CREAM, start=90 - 116, end=90 + 118)
    for x in range(0, 151, 10):
        a = -x * turn_b
        c.stroke([polar(0.0425 if x % 50 else 0.0405, a), polar(0.0495 if x % 50 else 0.0515, a)], 0.0009 if x % 50 else 0.0018, CREAM)
    for x in range(0, 81, 5):
        a = x * turn_t
        c.stroke([polar(0.0425 if x % 10 else 0.0405, a), polar(0.0495 if x % 10 else 0.0515, a)], 0.0009 if x % 10 else 0.0018, CREAM)
    for x, a in [(x, -x * turn_b) for x in (50, 100, 150)] + [(x, x * turn_t) for x in (20, 40, 60, 80)]:
        p = polar(0.0325, a)
        c.text(str(x), p[0], p[1] - 0.0034, 0.0092, CREAM)
    for s, text in ((-1, "Bremsen"), (1, "Fahren")):
        for i, letter in enumerate(text):
            a = s * 62 + (i - (len(text) - 1) / 2) * 11
            p = polar(0.0195, a)
            c.at(*p, -a).text(letter, 0, -0.0015, 0.0048, CREAM)
    hourglass(c, 0, -0.002, 1.0)
    c.text("kN", -0.022, -0.038, 0.0060, CREAM)
    c.text("kN/FM", 0.024, -0.038, 0.0060, CREAM)
    needle(k, f, u, v, "needle_force", 0.0510, "ring", 0.0045, 0.0021)
    # Speed, with the mark for the speed of the automatic drive
    u, v = 0.108, 0.028
    c = dial(k, f, u, v, r)
    for x in range(0, 251, 5):
        a = -121 + 242 * x / 250
        big = 0.0400 if x % 50 == 0 else 0.0445 if x % 10 == 0 else 0.0460
        c.stroke([polar(big, a), polar(0.0515, a)], 0.0018 if x % 50 == 0 else 0.0009, CREAM)
    for x in (0, 50, 100, 150, 200, 250):
        p = polar(0.0310, -121 + 242 * x / 250)
        c.text(str(x), p[0], p[1] - 0.0034, 0.0092, CREAM)
    hourglass(c, 0, 0.019, 0.7)
    c.text("V-soll", 0, -0.0150, 0.0052, CREAM)
    c.stroke([(-0.009, -0.0170), (0.009, -0.0170)], 0.0006, CREAM)
    c.text("V-ist", 0, -0.0225, 0.0052, CREAM)
    c.text("V-Ziel", -0.0235, -0.0390, 0.0056, CREAM)
    c.text("km/h", 0.0240, -0.0390, 0.0056, CREAM)
    c.box(0, -0.0365, 0.0265, 0.0145, (0.10, 0.012, 0.012))
    for i in (-1, 0, 1):
        digit(c, 0.0082 * i, -0.0365, 0.0045, 0.0098, (0.17, 0.025, 0.022))
    needle(k, f, u, v, "needle_speed", 0.0510, "ring", 0.0040, 0.0021)
    needle(k, f, u, v, "needle_set", 0.0605, "orange", 0.0058, kind="mark")
    # The distance to the target of the continuous train control: a column of light, dark until there is one
    c = f.view.at(0, 0.030)
    c.box(0, 0, 0.0400, 0.1220, (0.028, 0.028, 0.030))
    c.box(0, 0.0, 0.0320, 0.1130, (0.012, 0.012, 0.014))
    for i in range(2):
        digit(c, -0.0085 + 0.0090 * i, 0.0480, 0.0050, 0.0100, (0.20, 0.03, 0.025))
    c.text("00", 0.0110, 0.0445, 0.0070, (0.45, 0.20, 0.04))
    c.box(-0.0125, -0.0070, 0.0050, 0.0920, (0.035, 0.036, 0.040))
    ladder = [(4000, 0.0350), (3000, 0.0270), (2000, 0.0160), (1000, 0.0050), (750, -0.0060), (500, -0.0170), (250, -0.0280), (100, -0.0370), (0, -0.0480)]
    for value, y in ladder:
        c.text("0 m" if not value else str(value), 0.0150, y - 0.0030, 0.0082, CREAM, align=1)
        c.stroke([(-0.0085, y), (-0.0050, y)], 0.0009, CREAM)
    for (_, a), (_, b) in zip(ladder, ladder[1:]):
        for i in range(1, 5):
            c.stroke([(-0.0085, a + (b - a) * i / 5), (-0.0065, a + (b - a) * i / 5)], 0.0006, CREAM)
    frame = rect(-0.0200, -0.0310, 0.0200, 0.0910)
    band(k.base, lambda a, b, d=0.0: f(a, b, d), frame, [(0, 0), (0, 0.006), (0.0030, 0.006), (0.0040, 0.0012)], "sw_plate")
    # A clip for paper above it
    block(k.base, lambda a, b, d: f(a, b, d), (-0.016, 0.0985, 0.0), (0.016, 0.1080, 0.012), "sw_steel")
    lamps(k, f)


def hourglass(c, u, v, s):
    s *= 0.0075
    c.stroke([(u - s * 0.7, v + s), (u + s * 0.7, v + s), (u - s * 0.25, v), (u + s * 0.7, v - s), (u - s * 0.7, v - s), (u + s * 0.25, v)][:1] + [(u + s * 0.7, v + s), (u + s * 0.2, v), (u + s * 0.7, v - s), (u - s * 0.7, v - s), (u - s * 0.2, v)], 0.0009, CREAM, closed=True)


def digit(c, u, v, w, h, colour):
    c.stroke([(u - w / 2, v - h / 2), (u + w / 2, v - h / 2), (u + w / 2, v + h / 2), (u - w / 2, v + h / 2)], 0.0011, colour, closed=True)
    c.stroke([(u - w / 2, v), (u + w / 2, v)], 0.0011, colour)


GREY_, WHITE_, YELLOW_, BLUE_, RED_ = (0.40, 0.38, 0.35), (0.80, 0.78, 0.70), (0.80, 0.63, 0.09), (0.25, 0.40, 0.55), (0.70, 0.13, 0.17)
# The lamps from left to right: name, field, writing. Most of them belong to the train control, which the simulation does not have.
LAMPS = [[("braking", GREY_, "Hohe Ab-|bremsung"), ("train_power", WHITE_, "ZS|aus"), ("doors", YELLOW_, "T"), ("sifa", WHITE_, "Sifa"), (None, GREY_, ""), (None, GREY_, ""), ("55", BLUE_, "55"), ("70", BLUE_, "70"), ("85", BLUE_, "85"),
          ("h", RED_, "H"), ("e40", WHITE_, "E|40"), ("ende", YELLOW_, "Ende"), ("b", BLUE_, "B"), ("ue", BLUE_, "Ü")],
         [("ebrake", GREY_, "Elektr.|Bremse"), ("main", GREY_, "HS|aus"), ("test", WHITE_, "Prüftaster|Lampen"), ("alarm", RED_, "Not-|bremse"), (None, GREY_, ""), (None, GREY_, ""), ("befehl", WHITE_, "Befehl|40"), ("500hz", RED_, "500|Hz"), ("1000hz", YELLOW_, "1000|Hz"),
          ("g", RED_, "G"), ("el", (0.30, 0.31, 0.33), "EL"), ("v40", WHITE_, "V|40"), ("s", RED_, "S"), ("fault", WHITE_, "Prüftaste|Stör")]]


def lamps(k, f):
    q = f.view
    pitch, high = 0.0229, 0.0212
    x0, y0 = -0.5 * pitch * 13, -0.0545
    q.box(0, y0 - high / 2 - 0.004, pitch * 14 + 0.006, high * 2 + 0.016, (0.028, 0.028, 0.030))
    for row, line in enumerate(LAMPS):
        for i, (name, colour, text) in enumerate(line):
            u, v = x0 + pitch * i, y0 - high * row
            q.box(u, v, 0.0196, 0.0172, colour)
            ink = WHITE if colour in (RED_, BLUE_, GREY_, (0.30, 0.31, 0.33)) else (0.10, 0.10, 0.10)
            if text == "EL":
                q.at(u, v, 45).box(0, 0, 0.0110, 0.0110, WHITE, 0.0008)
            words = text.split("|")
            size = 0.0070 if max(map(len, words)) <= 2 else 0.0056 if max(map(len, words)) <= 4 else 0.0032
            for j, word in enumerate(words):
                q.text(word, u, v - size * 0.36 + ((len(words) - 1) / 2 - j) * (size + 0.0012), size, ink)
            if name == "test":
                push(k, f, u, v, "button_lamp_test", 0.0190, 0.0166)
            elif name:
                # Its frame shines
                m = k.part(f"lamp_{name}", f.stand(u, v))
                a, b, t, h = 0.0098, 0.0086, 0.0013, 0.0014
                for p in (rect(-a, b - t, a, b), rect(-a, -b, a, -b + t), rect(-a, -b + t, -a + t, b - t), rect(a - t, -b + t, a, b - t)):
                    m.add([f(u + s, v + w, h) for s, w in p], "sw_plate")
    # The ribs between them
    for i in range(15):
        block(k.base, lambda a, b, d: f(a, b, d), (x0 + pitch * (i - 0.5) - 0.0009, y0 - high * 1.5 - 0.010, 0.0), (x0 + pitch * (i - 0.5) + 0.0009, y0 + high / 2, 0.0045), "sw_plate")
    for y in (y0 + high / 2, y0 - high / 2, y0 - high * 1.5, y0 - high * 1.5 - 0.010):
        block(k.base, lambda a, b, d: f(a, b, d), (x0 - pitch / 2 - 0.001, y - 0.0009, 0.0), (x0 + pitch * 13.5 + 0.001, y + 0.0009, 0.0045), "sw_plate")
    # Small switches for the brightness on both sides
    for name, u, v in (("switch_dim_digits", -0.1725, y0), ("switch_dim_dials", 0.1725, y0), ("switch_dim_lamps", 0.1725, y0 - high)):
        q.box(u, v, 0.0110, 0.0160, (0.012, 0.012, 0.013))
        block(k.part(name, f.stand(u, v)), lambda a, b, d, u=u, v=v: f(u + a, v + b, d), (-0.0042, -0.0062, 0.0008), (0.0042, 0.0062, 0.0050), "sw_gloss")
    for u, v, words in ((-0.1935, y0, ("LED-", "Anzeigen")), (0.1935, y0, ("Instr.-", "beleucht.")), (0.1935, y0 - high, ("Leucht-", "melder"))):
        for j, word in enumerate(words):
            q.text(word, u, v - 0.0002 - 0.0046 * j, 0.0034, DIM)


def air(k, f, u, v, r, top, sweep, needles, unit_="bar"):
    """A pressure gauge."""
    g = place(k, f, u, v, 2 * r + 0.002, 2 * r + 0.002)
    k.plate(k.base, g, circle(0, 0, r, 24), 0.0015, layer=1)
    f = Frame(g(0, 0, 0.0015), g.right, g.up, g.view)
    c = dial(k, f, 0, 0, r, 0.012)
    at = lambda x: -sweep / 2 + sweep * x / top
    for i in range(top * 5 + 1):
        big = i % 5 == 0
        c.stroke([polar(r * (0.66 if big else 0.71), at(i / 5)), polar(r * 0.80, at(i / 5))], 0.0011 if big else 0.0006, CREAM)
    for x in range(0, top + 1, 1 if r > 0.045 else 2):
        p = polar(r * 0.53, at(x))
        c.text(str(x), p[0], p[1] - r * 0.055, r * 0.155, CREAM)
    c.text(unit_, 0, -r * 0.62, r * 0.17, CREAM)
    for i, (name, colour) in enumerate(needles):
        needle(k, f, 0, 0, name, r * 0.74, colour, 0.0035 + 0.0013 * i, 0.0019, r * 0.26)
    k.base.lathe([(r * 0.10, 0.0015), (r * 0.10, 0.0068), (0, 0.0072)], "sw_gloss", f(0, 0), f.out, 10, 40)


# ---- The panels behind the desk

def feet():
    """The lower edge of the panels, on the right up to the wall."""
    d, p = unit(np.array(R0) - R1), np.array(R0)
    while p[0] < room.wall_u(p[1], DESK) + 0.004:
        p = p + d * 0.002
    return np.array([L0, L1, R1, p])


def tops():
    """Their upper edge: they lean away from the driver."""
    line = feet()
    away = [np.array([-d[1], d[0]]) for d in (unit(b - a) for a, b in zip(line, line[1:]))]
    out = [line[0] + away[0] * LEAN]
    for i in (1, 2):
        out.append(line[i] + (away[i - 1] + away[i]) * LEAN / (1 + away[i - 1] @ away[i]))
    # On the right the slanted wall of the cab cuts it off.
    d = unit(line[3] - line[2])
    p = out[2].copy()
    while p[0] < room.wall_u(p[1], DESK + RISE) + 0.004:
        p = p + d * 0.002
    return out + [p]


def panels(k):
    line, top = feet(), tops()
    out = []
    for i in range(3):
        a, b, c, d = P(line[i], DESK), P(line[i + 1], DESK), P(top[i + 1], DESK + RISE), P(top[i], DESK + RISE)
        k.base.add([a, b, c, d], WALL)
        out.append(Frame(a, b - a, d - a))
    left, middle, right = out
    radio(k, left, 0.250, 0.150)
    terminal(k, left, 0.578, 0.156, 0.288, 0.226, "mtd", (0.78, 0.79, 0.80), ("2", "4", "7", "0"))
    instruments(k, middle, np.linalg.norm(line[2] - line[1]) / 2, 0.136)
    terminal(k, right, 0.160, 0.158, 0.312, 0.222, "table", (0.90, 0.62, 0.42), (), 0.004, (0.090, 0.082, 0.076), True)
    air(k, right, 0.362, 0.226, 0.0410, 10, 270, (("needle_cylinder_2", "yellow"), ("needle_cylinder_1", "red")))
    air(k, right, 0.374, 0.116, 0.0555, 12, 270, (("needle_reservoir", "red"), ("needle_pipe", "yellow")))
    g = black(k, right, 0.4185, 0.172, 0.030, 0.026, corner=0, r=0.001)
    for j, (word, dot) in enumerate((("C1", "red"), ("C2", "yellow"), ("HB", "red"), ("HL", "yellow"))):
        g.view.text(word, -0.010, 0.0068 - 0.0060 * j, 0.0046, align=0)
        g.view.disc(0.008, 0.0086 - 0.0060 * j, 0.0019, COLOURS[dot])
    g = black(k, right, 0.456, 0.062, 0.030, 0.026, corner=0)
    g.view.box(0, 0, 0.024, 0.020, (0.86, 0.82, 0.68))
    g.view.text("HL", 0, 0.0018, 0.0052, INK)
    g.view.text("angleichen", 0, -0.0048, 0.0036, INK)
    push(k, g, 0, 0, "button_overcharge", 0.024, 0.020, 0.0045)
    # A black strip closes the gap to the wall
    e = [(0.4150, 0.300), (0.4450, 0.300), (0.5500, 0.0), (0.5150, 0.0)]
    flat(k.base, lambda a, b, h=0.0: right(a, b, h), [(min(a, _limit(right, b)), b) for a, b in e], 0.0025, "sw_soft")
    return top


def _limit(f, b):
    """Where a panel meets the wall."""
    a = 0.30
    while -f(a, b)[0] < room.wall_u(-f(a, b)[1], f(a, b)[2]) - 0.004 and a < 0.7:
        a += 0.002
    return a


# ---- The plate of the desk

def end_line(top):
    """The plan of the left end of the panels, from the desk to the windscreen."""
    a, b = np.array(top[0]), np.array((-0.10, -room.front_inside(0.10, SILL)[1] - 0.002))
    return [np.array(L0), a, (a + b) / 2, b]


def desk(k, top):
    m = k.base
    curve = spline(FRONT_EDGE)
    edge = [tuple(curve(t)) for t in np.linspace(0, 1, 40)]
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    w = lambda v: room.wall_u(v, DESK) - 0.003
    edge[0], edge[-1] = (-w(edge[0][1]), edge[0][1]), (w(edge[-1][1]), edge[-1][1])
    ledge, e = 8.250, end_line(top)
    outline = edge + [(w(7.70) + 0.003, 7.70), (w(7.85) + 0.003, 7.85), tuple(feet()[3]), R1, L1, L0, tuple(e[1]), (float(np.interp(ledge, [q[1] for q in e], [q[0] for q in e])) + 0.004, ledge), (-w(ledge), ledge), (-w(8.0), 8.0)]
    cup = (-0.420, 7.800)
    flat(m, lambda a, b, h=0.0: f(a, b, h), outline, 0.0, WALL, [circle(*cup, 0.041, 20)])
    # The hollow for a cup
    m.lathe([(0.043, 0.0004), (0.041, -0.001), (0.038, -0.004), (0.0375, -0.020), (0.034, -0.024), (0, -0.024)], WALL, f(*cup), f.out, 20, 50)
    # The thick round edge, and its lower side
    p = np.array(edge)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    profile = [(0.0, 0.0), (0.010, -0.002), (0.018, -0.008), (0.022, -0.018), (0.022, -0.034), (0.017, -0.050), (0.006, -0.060), (-0.060, -0.062)]
    rows = np.array([[f(*(q + w_ * a), h) for a, h in profile] for q, w_ in zip(p, n)])
    m.grid(rows, WALL, flip=np.cross(rows[21][3] - rows[20][3], rows[20][4] - rows[20][3]) @ (f(*(p[20] + n[20])) - f(*p[20])) < 0)
    # A black strip along the wall
    vs = np.linspace(7.60, 7.99, 5)
    for a, b in zip(vs, vs[1:]):
        flat(m, lambda u, v, h=0.0: f(u, v, h), [(w(a) - 0.022, a), (w(a), a), (w(b), b), (w(b) - 0.022, b)], 0.0012, "sw_soft")
    # The joint between both halves of the desk
    a, b = np.array(L0), np.array((-0.235, 7.585))
    s = unit(np.array([b[1] - a[1], a[0] - b[0]])) * 0.0012
    flat(m, lambda u, v, h=0.0: f(u, v, h), [tuple(a - s), tuple(a + s), tuple(b + s), tuple(b - s)], 0.0008, "sw_dark")
    return f


ALONG = math.degrees(math.atan2(L1[1] - L0[1], L1[0] - L0[0]))


def left_controls(k, f):
    """The plates in front of the radio, in the direction of the panel."""
    a = ALONG - 3
    g = black(k, f, -0.107, 7.777, 0.074, 0.090, a)
    small_lever(k, g, -0.018, 0.004, "switch_compressor")
    small_lever(k, g, 0.020, 0.010, "switch_fans")
    g.view.text("Luftpresser", -0.018, -0.034, 0.0045)
    g.view.text("Lüfter", 0.020, -0.028, 0.0045)
    for u in (-0.018, 0.020):
        g.view.text("Aus", u + 0.0095, 0.018, 0.0034, align=0)
        g.view.text("Ein", u + 0.0095, 0.004, 0.0034, align=0)
    g = black(k, f, 0.006, 7.764, 0.116, 0.094, a)
    # The order is a broad black block.
    g.view.box(-0.036, 0.0, 0.034, 0.048, (0.012, 0.012, 0.012))
    m = k.part("button_pzb_order", g.stand(-0.036, 0.0))
    prism(m, lambda x, y, z: g(-0.036 + y, x, z), [(-0.020, 0.0008), (0.020, 0.0008), (0.020, 0.012), (0.004, 0.0165), (-0.020, 0.010)], 0.0145, "sw_gloss")
    small_lever(k, g, 0.004, 0.006, "switch_pzb_free")
    small_lever(k, g, 0.040, 0.010, "switch_pzb_watchful", "ball")
    for u, word in ((-0.036, "Befehl"), (0.004, "Frei"), (0.040, "Wachsam")):
        g.view.text(word, u, -0.037, 0.0048)
    g = black(k, f, 0.038, 7.906, 0.084, 0.084, a)
    small_lever(k, g, -0.020, 0.008, "switch_pantograph", "wide")
    small_lever(k, g, 0.022, 0.012, "switch_main")
    for v, word in ((-0.018, "Senken"), (-0.0245, "Heben + Senken"), (-0.031, "Stromabnehmer")):
        g.view.text(word, -0.016, v, 0.0042)
    g.view.text("Aus", 0.022, -0.012, 0.0042)
    g.view.text("Hauptschalter", 0.022, -0.0205 + 0.0015, 0.0036)
    g = black(k, f, 0.101, 7.952, 0.056, 0.048, a, r=0.006, corner=0.0055)
    small_lever(k, g, 0, 0.003, "switch_train_power", "pointed")
    g.view.text("Zugsammelschiene", 0, -0.020, 0.0040)
    g.view.text("aus", -0.022, 0.002, 0.0036)
    g.view.text("ein", 0.022, 0.002, 0.0036)
    # Direction: a small steel lever with a black cone to the left
    g = black(k, f, 0.176, 7.950, 0.044, 0.078, 0, corner=0)
    g.view.box(-0.008, 0.0, 0.012, 0.060, (0.010, 0.010, 0.010))
    for v, word in ((0.024, "M"), (0.009, "V"), (-0.006, "0"), (-0.021, "R")):
        g.view.text(word, 0.012, v - 0.002, 0.0062)
        g.view.stroke([(0.001, v), (0.006, v)], 0.0007)
    deep = 0.030
    m = k.part("lever_direction", g.stand(-0.008, 0.0, -deep))
    at = lambda x, y, z: g(-0.008 + x, y, z - deep)
    r = 0.036
    arc = [(r * math.sin(t), r * math.cos(t)) for t in np.linspace(-1.1, 1.1, 12)]
    for p, q in zip(arc, arc[1:]):
        m.add([at(-0.005, *p), at(0.005, *p), at(0.005, *q), at(-0.005, *q)], "sw_steel", [g.up * w[0] / r + g.out * w[1] / r for w in (p, p, q, q)])
    block(m, at, (-0.0022, -0.0045, r - 0.002), (0.0022, 0.0045, r + 0.050), "sw_steel")
    m.lathe([(0.0055, 0.0), (0.0060, 0.003), (0.0092, 0.034), (0.0080, 0.037), (0.0, 0.0375)], "sw_gloss", at(-0.0022, 0, r + 0.044), -g.right, 12, 40)


def middle_controls(k, f):
    # The large plate: speed of the automatic drive on the left, traction on the right
    g = black(k, f, 0.320, 7.930, 0.212, 0.200, 0, corner=0.0)
    q = g.view
    for u in (-0.076, 0.076):
        mark(q, u, -0.088, 0.0042)
    quadrant(k, g, -0.066, 0.002, "lever_afb", "pear")
    quadrant(k, g, 0.066, 0.002, "lever_power", "pear")
    for u, word in ((-0.030, "V"), (0.099, "Z")):
        q.fill([(u - 0.0040, 0.080), (u + 0.0050, 0.080), (u - 0.0040, -0.010)], (0.86, 0.80, 0.72))
        q.text(word, u + 0.0085 if u < 0 else u - 0.0095, 0.0740, 0.0070)
        q.disc(u - 0.001, -0.032, 0.0022)
    # Three clips for papers and the row of small levers between them
    for u, v, lean in ((0.442, 8.165, 0), (0.634, 8.178, 5), (0.812, 8.172, 14)):
        c = Frame(f(u, v), f.right * math.cos(math.radians(lean)) + f.up * math.sin(math.radians(lean)), f.up * math.cos(math.radians(lean)) - f.right * math.sin(math.radians(lean)))
        at = lambda a, b, h: c(a, b, h)
        block(k.base, at, (-0.014, -0.022, 0), (0.0, 0.006, 0.010), "sw_soft")
        k.base.prism(rounded(rect(-0.0075, -0.062, 0.0075, 0.062), 0.003, 2), "sw_gloss", c(0, 0, 0.010), c.right, c.up, 0.007)
        screw(k.base, lambda a, b, h=0.0: at(a, b, h + 0.017), 0, 0.008, 0.0032)
    g = black(k, f, 0.538, 8.182, 0.150, 0.100, 1)
    for name, u, shape, words in (("switch_train_lights", -0.050, "bar", ("Zugbeleuchtung",)), ("switch_sand", 0.0, "ball", ("Sanden",)), ("switch_release", 0.048, "bar", ("Zugbremse", "lösen"))):
        small_lever(k, g, u, 0.014, name, shape)
        for j, word in enumerate(words):
            g.view.text(word, u, -0.0215 - 0.0060 * j, 0.0046)
    g = black(k, f, 0.724, 8.186, 0.152, 0.100, 3)
    for name, u, shape, words in (("switch_headlamps", -0.050, "wide", ("Signal-", "beleuchtung")), ("switch_instrument_light", 0.010, "bar", ("Pult- und", "Instrumenten-", "beleuchtung")), ("switch_cab_light", 0.052, "bar", ("Führerraum-", "leuchte"))):
        small_lever(k, g, u, 0.014, name, shape)
        for j, word in enumerate(words):
            g.view.text(word, u, -0.0215 - 0.0056 * j, 0.0042)
    for j, word in enumerate(("Fernlicht", "Spitzenlicht", "aus", "Schlusslicht")):
        g.view.text(word, -0.030, 0.028 - 0.0080 * j, 0.0034, align=0)
    # The release of the doors has a plate of its own.
    g = black(k, f, 0.384, 8.150, 0.050, 0.046, 0, r=0.004, corner=0.0055, thick=0.006)
    small_lever(k, g, 0, 0.002, "switch_doors", "pointed")
    g.view.text("L", -0.0195, 0.0, 0.0050)
    g.view.text("R", 0.0195, 0.0, 0.0050)
    g.view.text("Türfreigabe", 0, -0.0195, 0.0042)
    # The blue button
    g = black(k, f, 0.873, 8.188, 0.038, 0.034, -27, r=0.006, corner=0, thick=0.005)
    k.part("button_blue", g.stand(0, 0)).lathe([(0.0115, 0.0), (0.0115, 0.0045), (0.0095, 0.0070), (0, 0.0078)], "sw_navy", g(0, 0), g.out, 16, 45)


def right_controls(k, f):
    # Train brake with a ball, electric brake with a grip
    g = black(k, f, 0.956, 7.982, 0.180, 0.196, 3, corner=0)
    q = g.view
    for u in (-0.052, 0.050):
        mark(q, u, -0.086, 0.0042)
    quadrant(k, g, -0.040, 0.004, "lever_brake", "ball", 0.0100)
    quadrant(k, g, 0.052, 0.004, "lever_ebrake", "grip", 0.0100)
    x = -0.058
    for v, word in ((0.052, "Fü"), (0.036, "Fa")):
        q.text(word, x - 0.0115, v - 0.002, 0.0056, align=1)
        q.stroke([(x - 0.009, v), (x, v)], 0.0008)
    for i in range(8):
        v = 0.022 - 0.0084 * i
        q.stroke([(x - 0.007 - 0.0007 * i, v), (x, v)], 0.0008)
    q.text("VB", x - 0.0140, -0.0385, 0.0056, align=1)
    q.text("SB", x - 0.0115, -0.0590, 0.0056, align=1)
    q.stroke([(x - 0.009, -0.0570), (x, -0.0570)], 0.0008)
    x = 0.034
    q.text("0", x - 0.0115, 0.0340, 0.0056, align=1)
    q.stroke([(x - 0.009, 0.0360), (x, 0.0360)], 0.0008)
    for i in range(9):
        v = 0.026 - 0.0084 * i
        q.stroke([(x - 0.006 - 0.0008 * i, v), (x, v)], 0.0008)
    q.text("150", x - 0.0140, -0.0440, 0.0052, align=1)
    q.text("kN", x - 0.0140, -0.0510, 0.0046, align=1)
    # The key of the driver's brake valve, in a hollow of the desk
    u, v = 1.076, 8.082
    m = k.base
    m.lathe([(0.0250, 0.0008), (0.0235, 0.0016), (0.0200, 0.0012), (0.0, 0.0012)], WALL, f(u, v), f.out, 20, 60)
    lock = k.part("lock_key", f.stand(u, v))
    lock.lathe([(0.0125, 0.0014), (0.0120, 0.0060), (0.0095, 0.0068), (0.0, 0.0068)], "sw_steel", f(u, v), f.out, 16, 30)
    block(lock, lambda a, b, h: f(u + a, v + b, h), (-0.0011, -0.0060, 0.0062), (0.0011, 0.0060, 0.0073), "sw_dark")
    key = k.part("switch_key", f.stand(u, v))
    at = lambda a, b, h: f(u + a, v + b, h)
    block(key, at, (-0.0010, -0.0045, 0.0070), (0.0010, 0.0045, 0.0190), "sw_steel")
    key.lathe([(0.0062, 0.0), (0.0066, 0.0030), (0.0062, 0.0060), (0.0, 0.0062)], "sw_silver", f(u, v, 0.0180), f.out, 12, 45)
    key.prism(rounded(rect(-0.0110, 0.0, 0.0110, 0.0180), 0.0070, 4), "sw_silver", f(u, v, 0.0240) + f.up * 0.0014, f.right, f.out, 0.0028)
    # Direct brake: a stick in a bellows, and its sign
    u, v = 1.156, 7.918
    m.lathe([(0.0400, 0.0), (0.0385, 0.005), (0.034, 0.0065), (0.0, 0.0065)], "sw_soft", f(u, v), f.out, 20, 40)
    m = k.part("lever_direct", f.stand(u, v))
    folds = [(0.0330, 0.006), (0.0360, 0.012), (0.0290, 0.019), (0.0310, 0.025), (0.0240, 0.032), (0.0260, 0.038), (0.0190, 0.045), (0.0200, 0.051), (0.0110, 0.058), (0.0105, 0.066), (0.0060, 0.067), (0.0060, 0.078)]
    m.lathe(folds, "sw_soft", f(u, v), f.out, 16, 50)
    m.lathe([(0.0140, 0.076), (0.0160, 0.080), (0.0225, 0.116), (0.0215, 0.121), (0.0180, 0.1235), (0.0, 0.1245)], "sw_gloss", f(u, v), f.out, 18, 40)
    g = black(k, f, 1.092, 7.905, 0.026, 0.112, -8, corner=0.005, r=0.001)
    g.view.text("Lösen", 0, 0.040, 0.0052)
    g.view.text("Bremsen", 0, -0.045, 0.0048)
    g.view.stroke([(0, 0.022), (0, -0.022)], 0.0022)
    g.view.at(0, 0.028, 90).fill([(0.010, 0), (-0.007, 0.0036), (-0.007, -0.0036)])
    g.view.at(0, -0.028, -90).fill([(0.010, 0), (-0.007, 0.0036), (-0.007, -0.0036)])
    # Horn
    g = black(k, f, 1.255, 7.830, 0.090, 0.084, 0)
    small_lever(k, g, 0, 0.008, "switch_horn", "ball")
    g.view.text("hoch", 0.018, 0.018, 0.0050, align=0)
    g.view.text("tief", 0.018, -0.002, 0.0050, align=0)
    g.view.text("Pfeife", 0, -0.031, 0.0056)


# ---- Around the desk

def around(k, top):
    m = k.base
    # The thick round tube along the upper edge of the panels, with a black cap at its right end
    z = DESK + RISE + 0.004
    back = feet()
    toward = [np.array(t) - 0.018 * unit(np.array(t) - np.array(b)) for t, b in zip(top, back)]
    a, b = toward[1] - toward[0], toward[3] - toward[2]
    start = toward[0] - unit(a) * 0.030
    end = toward[2] + b * 0.955
    corner = lambda p, q, r: [q + unit(p - q) * 0.05, q + unit(p - q) * 0.018 + unit(r - q) * 0.004, q + unit(r - q) * 0.018 + unit(p - q) * 0.004, q + unit(r - q) * 0.05]
    path = [start, start + unit(a) * 0.004, start + unit(a) * 0.012, *corner(start, toward[1], toward[2]), *corner(toward[1], toward[2], end), end]
    m.tube([P(p, z) for p in path], [0.019, 0.0255, 0.0285] + [0.0285] * 9, "cab_tube", 14)
    m.tube([P(p, z) for p in (end - unit(b) * 0.012, end + unit(b) * 0.012, end + unit(b) * 0.020)], [0.0325, 0.0325, 0.027], "sw_soft", 14)
    # The cover slopes from there down to the ledge below the windscreens.
    half = lambda v, h: room.wall_u(v, h) - 0.004
    glass = lambda u: -room.front_inside(-u, SILL)[1] - 0.002
    n = 13
    us = np.linspace(0.0, 1.0, n)
    line = np.array([top[0], top[1], top[2], top[3]])
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]) / np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
    near = np.array([[np.interp(t, way, line[:, i]) for i in (0, 1)] for t in us])
    far = []
    for t in us:
        u = -0.10 + 1.15 * t
        far.append((u, glass(u)))
    rows = np.array([[P(a_, DESK + RISE), P(np.array(a_) * 0.5 + np.array(b_) * 0.5, DESK + RISE - 0.030), P(b_, SILL + 0.012)] for a_, b_ in zip(near, far)])
    m.grid(rows, WALL, flip=np.cross(rows[1][0] - rows[0][0], rows[0][1] - rows[0][0])[2] < 0)
    # The left end of the panels: an upright plate from the desk to the windscreen
    end_ = end_line(top)
    upper = [P(L0, DESK), P(end_[1], DESK + RISE), P(end_[2], DESK + RISE - 0.030), P(end_[3], SILL + 0.012)]
    for i in range(3):
        q = [P(end_[i], DESK - 0.004), P(end_[i + 1], DESK - 0.004), upper[i + 1], upper[i]]
        q = np.array(q[:1] + q[1:3] if i == 0 else q)
        m.add(q if newell(q)[0] > 0 else q[::-1], WALL)
    # The clip for the driver's papers there
    e = unit(near[0] - np.array(L0))
    f = Frame(P(np.array(L0) + e * 0.10, DESK + 0.105), P(np.array(L0) + e, 0) - P(np.array(L0), 0), (0, 0, 1))
    if f.out[0] < 0:
        f = Frame(f.o, -f.right, f.up)
    block(m, lambda a, b, h: f(a, b, h), (-0.022, -0.050, 0.002), (0.022, 0.050, 0.012), "sw_soft")
    block(m, lambda a, b, h: f(a, b, h), (-0.017, -0.010, 0.012), (0.017, 0.055, 0.030), "sw_gloss")
    # The ledge in front of the second person
    n = 9
    us = np.linspace(-1.36, -0.10, n)
    face = [(8.250, DESK), (8.350, SILL - 0.014), (8.360, SILL - 0.004), (8.372, SILL)]
    clamp = lambda u, v, h: (max(u, -half(v, h)), v)
    rows = np.array([[P(clamp(u, v, h), h) for v, h in face] + [P((max(u, -1.06), glass(max(u, -1.06))) if u > -1.06 else clamp(u, 8.60, SILL), SILL)] for u in us])
    m.grid(rows, WALL, flip=np.cross(rows[4][1] - rows[3][1], rows[3][2] - rows[3][1]) @ V(0, 1, 0) < 0)
    # Something in front of the middle post, as on the photo: a small box with its cable
    m.box((-0.10, -8.545, SILL), (0.03, -8.490, SILL + 0.050), "sw_white", 0.008, skip="-z")
    m.tube([P((-0.03, 8.52), SILL + 0.012), P((-0.08, 8.515), SILL + 0.006), P((-0.16, 8.545), SILL + 0.006), P((-0.24, 8.56), SILL + 0.006)], 0.0035, "sw_soft", 6, caps=False)
    below(k)


FOOT = [(-0.215, 7.715), (0.100, 7.700), (0.372, 7.925), (0.372, 8.460), (-0.215, 8.460)]
RIGHT_FOOT = [(0.905, 7.925), (1.075, 7.745), (1.345, 7.715), (1.345, 8.300), (0.905, 8.460)]


def below(k):
    """What carries the desk, the switches there, and the place for the feet."""
    m = k.base
    low = DESK - 0.060
    for foot in (FOOT, RIGHT_FOOT):
        c = ccw([(min(u, room.wall_u(v, low) - 0.004), v) for u, v in foot])  # the cheeks lean inwards
        for a, b in zip(c, c[1:] + c[:1]):
            n = np.array([b[1] - a[1], a[0] - b[0]])
            for z0, z1, mat, o in ((FLOOR, FLOOR + 0.070, "cab_dark", 0.004), (FLOOR + 0.070, low, WALL, 0.0)):
                s = unit(n) * o
                q = np.array([P(np.array(a) + s, z0), P(np.array(b) + s, z0), P(np.array(b) + s, z1), P(np.array(a) + s, z1)])
                m.add(q if newell(q) @ V(-n[0], -n[1], 0) > 0 else q[::-1], mat)
    # The dark spaces behind, and the lower side of the desk
    for u0, u1 in ((-1.34, -0.215), (0.372, 0.905)):
        zs = np.linspace(FLOOR, low, 5)
        left = [max(u0, 0.004 - room.wall_u(8.42, z)) for z in zs]
        for i in range(4):
            m.add([P((left[i], 8.42), zs[i]), P((u1, 8.42), zs[i]), P((u1, 8.42), zs[i + 1]), P((left[i + 1], 8.42), zs[i + 1])], WALL if u0 < 0 else "cab_dark")
    for a, b in ((-1.36, -0.215), (0.372, 0.905)):
        us = np.linspace(a, b, 6)
        front = [np.interp(u, *zip(*FRONT_EDGE)) + 0.058 for u in us]
        for i in range(5):
            inside = lambda u, v: P((max(u, 0.004 - room.wall_u(v, low)), v), low - 0.002)
            q = np.array([inside(us[i], front[i]), inside(us[i], 8.43), inside(us[i + 1], 8.43), inside(us[i + 1], front[i + 1])])
            m.add(q if newell(q)[2] < 0 else q[::-1], "cab_dark")
    feet_switches(k)
    knee_switches(k)
    # The plate for the feet rises towards the front.
    u0, u1 = 0.376, 0.901
    up, high = 0.045, 0.165
    m.add([P((u0, 7.96), FLOOR + up), P((u1, 7.96), FLOOR + up), P((u1, 8.418), FLOOR + high), P((u0, 8.418), FLOOR + high)], "cab_drops")
    m.add([P((u0, 7.96), FLOOR), P((u1, 7.96), FLOOR), P((u1, 7.96), FLOOR + up), P((u0, 7.96), FLOOR + up)], "cab_drops")
    m.tube([P((u0, 7.961), FLOOR + up - 0.002), P((u1, 7.961), FLOOR + up - 0.002)], 0.004, "sw_steel", 6)
    # The pedal of the vigilance device in its frame, and beside it that of the horn
    f = Frame(P((0, 7.96), FLOOR + up), (-1, 0, 0), P((0, 8.418), FLOOR + high) - P((0, 7.96), FLOOR + up))
    a0, a1, b0, b1 = 0.470, 0.690, 0.120, 0.330
    band(m, lambda a, b, h=0.0: f(a, b, h), rect(a0 - 0.022, b0 - 0.022, a1 + 0.022, b1 + 0.022, 0.006, 2), [(0, 0), (0, 0.014), (0.004, 0.016), (0.018, 0.016), (0.020, 0.002)], "sw_soft")
    p = k.part("pedal_sifa", f.stand((a0 + a1) / 2, b1, 0.010))
    at = lambda a, b, h: f(a, b, h)
    block(p, at, (a0, b0, 0.012), (a1, b1, 0.024), "sw_steel")
    for i in range(8):
        b = b0 + 0.014 + 0.0245 * i
        block(p, at, (a0 + 0.010, b, 0.0242), (a1 - 0.010, b + 0.010, 0.0282), "sw_soft")
    u, v = 0.800, 0.235
    m.lathe([(0.030, 0), (0.029, 0.004), (0.012, 0.005), (0.012, 0.012)], "sw_soft", f(u, v), f.out, 14, 40)
    k.part("pedal_horn", f.stand(u, v)).lathe([(0.011, 0.010), (0.026, 0.013), (0.029, 0.018), (0.026, 0.026), (0, 0.031)], "sw_steel", f(u, v), f.out, 18, 60)


SQUARE = [("switch_window_heating", "Fenster-|heizung"), ("switch_floor_heating", "Fußboden-|heizung"), ("switch_foot_heating", "Fußraum-|heizung"), ("switch_fan", "Gebläse"), ("switch_temperature", "Temperatur"), ("switch_climate", "Klima-|anlage")]


def feet_switches(k):
    """On the slanted side of the left foot, towards the driver."""
    a, b = np.array(FOOT[1]), np.array(FOOT[2])
    w = np.linalg.norm(b - a)
    f = Frame(P(a, FLOOR), P(b, 0) - P(a, 0), (0, 0, 1))
    m = k.base
    low = 0.40
    f = Frame(f(0, 0, 0), f.right, f.up, k.region(w, 0.40, 0, low, 1.0, 1.9))
    q = f.view
    q.fill(rect(0, low, w, low + 0.40), (0.597, 0.681, 0.691))
    # The plate that they are on is painted like the walls; only what belongs to the switches is black.
    top = Frame(f(0, 0, 0.0012), f.right, f.up, q)
    field = rect(0.118, low + 0.030, w - 0.012, low + 0.372)
    k.plate(m, top, field, 0.0)
    band(m, lambda x, y, h=0.0: f(x, y, h), rect(0.116, low + 0.028, w - 0.010, low + 0.374), [(0, 0), (0, 0.0018), (0.0022, 0.0018), (0.0030, 0.0008)], WALL)
    for i, (name, text) in enumerate(SQUARE):
        u, v = 0.155 + 0.068 * (i % 3), low + 0.215 - 0.072 * (i // 3)
        cam(k, top, u, v, name)
        for j, word in enumerate(text.split("|")):
            q.text(word, u, v - 0.0265 - 0.0062 * j, 0.0058, INK)
    cam(k, top, 0.291, low + 0.066, "switch_pressure")
    q.text("Druckschutz", 0.291, low + 0.0395, 0.0058, INK)
    # Above them the switch of the automatic drive, a buzzer, and a knob for the brightness
    cam(k, top, 0.155, low + 0.312, "switch_afb")
    q.text("AFB", 0.155, low + 0.283, 0.0066, INK)
    m.lathe([(0.016, 0), (0.015, 0.010), (0.012, 0.012), (0.0, 0.0125)], "sw_soft", top(0.223, low + 0.316), f.out, 16, 40)
    knob(k, top, 0.291, low + 0.316, "switch_dim_desk")
    q.text("Dunkel  -  Hell", 0.291, low + 0.294, 0.0052, INK)
    # The handset hangs on its left.
    at = lambda a_, b_, h: f(0.058 + a_, low + b_, h)
    block(m, at, (-0.032, 0.020, 0.0), (0.032, 0.235, 0.012), "sw_plate")
    block(m, at, (-0.026, 0.178, 0.012), (0.026, 0.232, 0.050), "sw_soft")
    block(m, at, (-0.026, 0.024, 0.012), (0.026, 0.074, 0.046), "sw_soft")
    m.tube([at(0, 0.045, 0.042), at(0, 0.085, 0.060), at(0, 0.128, 0.064), at(0, 0.170, 0.061), at(0, 0.205, 0.045)], [0.017, 0.016, 0.0155, 0.016, 0.017], "sw_gloss", 8)
    path = spline([at(0, 0.024, 0.035), at(0.004, -0.045, 0.045), at(0.028, -0.100, 0.040), at(0.050, -0.060, 0.026), at(0.044, 0.022, 0.008)])
    turns, p = 22, []
    for i in range(turns * 5 + 1):
        t = i / (turns * 5)
        c, d = path(t), unit(path(min(t + 0.01, 1)) - path(max(t - 0.01, 0)))
        s = unit(np.cross(d, V(0.3, 0.9, 0.2)))
        g = 2 * math.pi * i / 5
        p.append(c + (s * math.cos(g) + np.cross(d, s) * math.sin(g)) * 0.0066)
    m.tube(p, 0.0020, "sw_soft", 3, caps=False)
    # A box for papers stands in front of the foot.
    m.box((0.245, -7.700, FLOOR), (0.010, -7.560, FLOOR + 0.42), "sw_grey", 0.010, skip="-z+z")
    m.box((0.240, -7.695, FLOOR + 0.30), (0.015, -7.565, FLOOR + 0.302), "sw_dark")


def knee_switches(k):
    """On the right foot: brightness, wipers and the emergency brake."""
    a, b = np.array(RIGHT_FOOT[0]), np.array(RIGHT_FOOT[1])
    w = np.linalg.norm(b - a)
    low = 0.34
    f = Frame(P(a, FLOOR), P(b, 0) - P(a, 0), (0, 0, 1), k.region(w, 0.46, 0, low, 1.0, 1.9))
    q = f.view
    q.fill(rect(0, low, w, low + 0.46), (0.597, 0.681, 0.691))
    top = Frame(f(0, 0, 0.0012), f.right, f.up, q)
    k.plate(k.base, top, rect(0.020, low + 0.020, w - 0.020, low + 0.440), 0.0)
    knob(k, top, 0.075, low + 0.395, "switch_dim_cab")
    q.text("Dunkel  -  Hell", 0.075, low + 0.368, 0.0056, INK)
    cam(k, top, 0.170, low + 0.390, "switch_wipers", 0.044)
    for word, x, y in (("0", -0.030, 0.012), ("Intervall", -0.006, 0.0285), ("1", 0.030, 0.012), ("2", 0.030, -0.010)):
        q.text(word, 0.170 + x, low + 0.388 + y, 0.0062, INK)
    q.text("Scheibenwischer", 0.170, low + 0.352, 0.0062, INK)
    # The emergency brake: a red handle in a hollow
    u, v = w / 2, low + 0.210
    hollow = rounded(rect(u - 0.062, v - 0.085, u + 0.062, v + 0.085), 0.016, 4)
    at = lambda x, y, h=0.0: top(x, y, h)
    band(k.base, at, hollow, [(-0.007, 0.0), (-0.005, 0.006), (0.002, 0.007), (0.006, 0.0008)], "sw_soft")
    flat(k.base, at, hollow, 0.0010, "sw_dark")
    q.text("Notbremse", u, low + 0.096, 0.0100, (0.65, 0.05, 0.04))
    m = k.part("lever_emergency", top.stand(u, v + 0.045))
    m.lathe([(0.0150, 0.002), (0.0145, 0.016), (0.0, 0.018)], "sw_steel", top(u, v + 0.045), top.out, 14, 40)
    m.tube([top(u, v + 0.045, 0.014), top(u, v + 0.020, 0.020), top(u, v - 0.030, 0.024), top(u, v - 0.062, 0.024)], [0.0075, 0.0085, 0.0100, 0.0085], "sw_red", 10)


def build():
    """Everything of one cab: what stands still, the parts as (name, shape, place), and the picture of the panels."""
    k = Kit()
    top = panels(k)
    f = desk(k, top)
    left_controls(k, f)
    middle_controls(k, f)
    right_controls(k, f)
    around(k, top)
    room.build(k)
    print("SHEET", k._y + k._row, "of", SIZE[1])
    base, parts = k.finish()
    return base, parts, k.sheet, k.flat
