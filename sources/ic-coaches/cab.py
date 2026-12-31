"""The cab of the driving trailer after two photos of a real one [4], see measures.py: which instruments and levers there are and where they
stand. What each small switch is for cannot be read in the photos; it follows the class 101, which has a desk of the same family, or is an
estimate. No names of makers.
"""
import math
import numpy as np
from mathutils import Matrix
import nose
from cabkit import *
from measures import *
from nose import FACE, SCREEN, S_TOP, around, around_normal, at as on_front, fine, off, row, s_of
from shapes import *

# The feet of the instrument panels on the desk, from the left to the right of the driver [4]
FEET = [(-0.22, 11.33), (0.09, 11.78), (0.43, 11.87), (0.86, 11.80), (1.15, 11.57)]
LEAN = 0.08
# The edge of the desk towards the driver [4]
EDGE = [(1.345, 11.02), (1.12, 11.05), (1.02, 11.18), (0.90, 11.30), (0.37, 11.35), (0.28, 11.28), (0.17, 11.13), (-0.22, 11.15), (-0.31, 11.22), (-0.46, 11.43), (-1.345, 11.46)]
WALL = CAB_IN - 0.002
P = lambda u, v, z: V(-u, -v, z)


def front_v(u, z):
    """Where the lining of the front is."""
    return -off(-0.06)(-u, s_of(z, u))[1]


def up_quad(m, q, mat, out):
    """A face that looks towards `out`."""
    q = np.array(q)
    m.add(q if newell(q) @ V(*out) > 0 else q[::-1], mat)


def level(m, outline, z, mat, up=True):
    pts, tris = triangulate(outline)
    for t in tris:
        up_quad(m, [P(*pts[i], z) for i in t], mat, (0, 0, 1 if up else -1))


def upright(m, line, z0, z1, mat, closed=False):
    """A wall along a line whose right side, seen from above, is its front."""
    pairs = list(zip(line, line[1:] + line[:1]))
    for a, b in pairs if closed else pairs[:-1]:
        up_quad(m, [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)], mat, P(b[1] - a[1], a[0] - b[0], 0))


# ---- Instruments

def panels(k):
    line = np.array(FEET)
    away = [np.array([-d[1], d[0]]) for d in (unit(b - a) for a, b in zip(line, line[1:]))]
    top = [line[0] + away[0] * LEAN]
    for i in range(1, len(line) - 1):
        s = away[i - 1] + away[i]
        top.append(line[i] + s * LEAN / (1 + away[i - 1] @ away[i]))
    top.append(line[-1] + away[-1] * LEAN)
    frames, x = [], 4
    for i in range(len(line) - 1):
        a, b, c, d = P(*line[i], DESK), P(*line[i + 1], DESK), P(*top[i + 1], PANEL_TOP), P(*top[i], PANEL_TOP)
        f = Frame(a, b - a, d - a)
        quad = [(float((p - a) @ f.right), float((p - a) @ f.up)) for p in (a, b, c, d)]
        lo, w, h = min(q[0] for q in quad), max(q[0] for q in quad) - min(q[0] for q in quad), quad[2][1]
        f.view = k.sheet.region(x, 4, lo, 0, w, h)
        x += math.ceil(w * SCALE) + 8
        f.view.fill(quad, (0.115, 0.118, 0.125))
        k.plate(k.base, f, quad, 0.0)
        f.view.stroke(inset(quad, 0.0015), 0.0012, (0.03, 0.03, 0.03), closed=True)
        screws(f, quad, 0.010, 0.5)
        f.w = quad[1][0]
        frames.append(f)
    return frames, top


def left_panel(k, f):
    """Voltmeter, clock and the train radio [4]."""
    gauge(k, f, 0.225, 0.205, 0.030, "needle_battery", 160, 10, 40, "V", 60)
    g = f.view
    u, v, r = 0.345, 0.207, 0.030
    g.disc(u, v, r, (0.016, 0.016, 0.018))
    for i in range(60):
        a = math.radians(6 * i)
        inner = r * (0.66 if i % 15 == 0 else 0.74 if i % 5 == 0 else 0.86)
        g.stroke([(u + inner * math.sin(a), v + inner * math.cos(a)), (u + r * 0.92 * math.sin(a), v + r * 0.92 * math.cos(a))], 0.0014 if i % 5 == 0 else 0.0005)
    k.base.lathe([(r * 1.10, 0.003), (r * 1.10, 0.008), (r * 1.04, 0.0125), (r, 0.0125), (r * 0.975, 0.0036)], "sw_black", f(u, v), f.out, 32, 40)
    for h, name, w, l in ((0.0050, "hand_hour", 0.0018, 0.55), (0.0062, "hand_minute", 0.0013, 0.82)):
        m = k.part(name, f.pivot(u, v, h))
        m.add([f(u - w, v - 0.005, h), f(u + w, v - 0.005, h), f(u + w, v + r * l, h), f(u - w, v + r * l, h)], "sw_white")
    m = k.part("hand_second", f.pivot(u, v, 0.0074))
    m.add([f(u - 0.0004, v - 0.007, 0.0074), f(u + 0.0004, v - 0.007, 0.0074), f(u + 0.0004, v + r * 0.85, 0.0074), f(u - 0.0004, v + r * 0.85, 0.0074)], "sw_red")
    m.lathe([(0.0022, 0), (0.0018, 0.001), (0, 0.001)], "sw_red", f(u, v, 0.0074), f.out, 10)
    radio(k, f, 0.232, 0.083)
    toggle(k, f, 0.470, 0.135, None, "knob")
    for q in ((0.040, 0.150), (0.055, 0.135), (0.050, 0.180), (0.085, 0.190), (0.070, 0.165)):
        g.disc(*q, 0.0025, (0.02, 0.02, 0.02))


def display_panel(k, f):
    display(k, f, f.w / 2, 0.132, "main", keys=("1", "2", "3"))


# Text on the lamp, colour, name of the part. Those without a name stay dark: the simulation has no such system yet.
LAMPS = [("Main", (0.9, 0.9, 0.9), None), ("LZB|Ü", (0.2, 0.5, 1.0), None), ("1000|Hz", (1.0, 0.75, 0.1), None), ("85", (0.2, 0.5, 1.0), None), ("70", (0.2, 0.5, 1.0), None), ("55", (0.2, 0.5, 1.0), None),
         ("SIFA", (0.9, 0.9, 0.9), None), ("T0", (1.0, 0.75, 0.1), "lamp_no_traction"), ("SLIP", (1.0, 0.75, 0.1), "lamp_slip"), ("P", (1.0, 0.2, 0.15), "lamp_parking"), ("BRAKE", (1.0, 0.75, 0.1), "lamp_brake"), ("SAND", (0.9, 0.9, 0.9), "lamp_sand")]


def main_panel(k, f):
    """Tractive force of the train, the lamps of the train control, speed, and a row of indicators [4]."""
    g = f.view
    gauge(k, f, 0.095, 0.166, 0.060, "needle_force", 300, 10, 50, "kN", 130, -300)
    for a, s in ((-0.060, "B"), (0.060, "T")):
        g.text(s, 0.095 + a, 0.220, 0.0095)
    gauge(k, f, 0.330, 0.166, 0.060, "needle_speed", 250, 5, 25, "km/h", 130, second="needle_target", size=0.0088)
    outline = rect(0.198, 0.118, 0.228, 0.222, 0.002, 1)
    g.fill(outline, (0.02, 0.02, 0.022))
    for i, c in enumerate(((0.30, 0.03, 0.03), (0.10, 0.10, 0.10), (0.05, 0.09, 0.20), (0.05, 0.09, 0.20), (0.22, 0.16, 0.02), (0.10, 0.10, 0.10))):
        g.box(0.213, 0.211 - 0.0165 * i, 0.021, 0.0125, c)
    k.slab(k.base, f, outline, 0, 0.004, "soft")
    w = 0.0270
    outline = rect(0.040, 0.026, 0.040 + 13 * w, 0.078, 0.003, 1)
    g.fill(outline, (0.05, 0.05, 0.053))
    k.slab(k.base, f, outline, 0, 0.003, "bezel")
    for i, (t, c, name) in enumerate(LAMPS):
        indicator(k, f, 0.040 + w * (i + 1), 0.052, w, 0.042, name, t, c)


def pressure_panel(k, f):
    """Brake pipe and main reservoir in one instrument, the brake cylinders in two small ones [4]."""
    g = f.view
    gauge(k, f, 0.110, 0.166, 0.060, "needle_pipe", 12, 0.5, 2, "bar", 130, second="needle_reservoir")
    gauge(k, f, 0.262, 0.200, 0.034, "needle_cylinder", 10, 0.5, 2, "bar", 130)
    gauge(k, f, 0.272, 0.100, 0.034, "needle_direct", 10, 0.5, 2, "bar", 130)
    toggle(k, f, 0.050, 0.052, "switch_bridge", "ball")
    g.box(0.050, 0.030, 0.060, 0.007, (0.03, 0.03, 0.03))


# ---- Desk

def desk_top(k):
    m = k.base
    edge = rounded(EDGE, [0, 0.05, 0.05, 0.06, 0.05, 0.05, 0.05, 0.05, 0.05, 0.04, 0], 5)
    f = Frame((0, 0, DESK), (-1, 0, 0), (0, -1, 0))
    f.view = k.sheet.region(4, 460, -0.32, 11.13, 1.69, 0.84)
    back = [(u, front_v(u, DESK) + 0.03) for u in np.linspace(-1.20, 1.20, 13)]
    left = [(u, v) for u, v in back if u < -0.44]
    level(m, edge + [(-1.345, 11.75)] + left + [(-0.44, 12.0), (-0.44, 11.50)] + FEET + [(1.345, 11.57)], DESK, "desk")
    p = np.array(edge)
    d = np.gradient(p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if n[len(n) // 2][1] > 0:
        n = -n
    # A thick light edge, and a dark skirt that goes back below it
    for profile, mat in (([(0.0, 0.0), (0.009, -0.004), (0.013, -0.013), (0.013, -0.045), (0.009, -0.050)], "desk"), ([(0.009, -0.050), (-0.010, -0.052), (-0.022, -0.105), (-0.050, -0.130), (-0.20, -0.132)], "navy")):
        G = np.array([[f(*(q + w * a), h) for a, h in profile] for q, w in zip(p, n)])
        i, j = len(p) // 2, 2
        out = np.cross(G[i + 1][j] - G[i][j], G[i][j + 1] - G[i][j]) @ P(*n[i], 0)
        m.grid(G, mat, flip=out < 0)
    # The joints between its three parts
    for a, b in (((0.13, 11.14), (0.10, 11.76)), ((1.02, 11.19), (0.97, 11.71))):
        e = unit(np.array(b) - a)
        w = np.array([-e[1], e[0]]) * 0.0007
        up_quad(m, [f(*(np.array(a) - w), 0.0006), f(*(np.array(a) + w), 0.0006), f(*(np.array(b) + w), 0.0006), f(*(np.array(b) - w), 0.0006)], "sw_dark", (0, 0, 1))
    return f


def plate(k, f, u, v, w, d, angle=0.0):
    """A black plate for switches, with the frame of its middle."""
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    to = lambda x, y: (u + x * c - y * s, v + x * s + y * c)
    outline = [to(*q) for q in rect(-w / 2, -d / 2, w / 2, d / 2, 0.004, 1)]
    f.view.fill(outline, (0.035, 0.036, 0.038))
    k.slab(k.base, f, outline, 0.0, 0.003, "soft")
    for x in (-1, 1):
        for y in (-1, 1):
            f.view.disc(*to(x * (w / 2 - 0.006), y * (d / 2 - 0.006)), 0.0022, (0.12, 0.12, 0.12))
    return to


def paddle(k, f, u, v, name, angle=0.0):
    """A long flat lever that lies almost level."""
    pivot = f.stand(u, v, 0.0, angle)
    m = k.part(name, pivot)
    o, x, y, z = f(u, v), *[np.array(pivot.col[i][:3]) for i in range(3)]
    at = lambda a, b, c: o + x * a + y * b + z * c
    block(m, at, (-0.004, -0.004, 0.0), (0.004, 0.004, 0.026), "sw_black")
    block(m, at, (-0.008, -0.030, 0.026), (0.008, 0.045, 0.034), "sw_black")


def controls(k, f):
    g = f.view
    e = unit(np.array(FEET[1]) - FEET[0])
    angle = math.degrees(math.atan2(e[1], e[0]))
    at = lambda s, d: tuple(np.array(FEET[0]) + e * s + np.array([e[1], -e[0]]) * d)
    # Three plates in front of the radio: lights, doors, and the electricity [4]
    for (s, d), three in (((0.105, 0.070), (("switch_lamps", "bar"), ("switch_beam", "bar"), ("switch_tail", "bar"))), ((0.225, 0.070), (("switch_doors_left", "bar"), ("switch_doors_close", "ball"), ("switch_doors_right", "bar"))), ((0.265, 0.155), (("switch_pantograph", "bar"), ("switch_main", "ball"), ("switch_heating", "bar")))):
        to = plate(k, f, *at(s, d), 0.108, 0.070, angle)
        for i, (name, shape) in enumerate(three):
            toggle(k, f, *to(0.034 * (i - 1), 0.009), name, shape, angle)
            q = g.at(*to(0.034 * (i - 1), -0.021), angle)
            if "lamps" in name or "beam" in name or "tail" in name:
                lamp_sign(q, 3 if "lamps" in name else 2, "tail" in name)
            elif "doors" in name:
                q.arrow(0, 0, {"left": 180, "right": 0, "close": 90}[name.split("_")[-1]], 0.010)
            elif "panto" in name:
                pantograph(q)
            else:
                q.text("I" if "main" in name else "Z", 0, -0.003, 0.0075)
    # Direction: a flat lever, bent forwards [4]
    u, v = 0.215, 11.505
    to = plate(k, f, u, v, 0.070, 0.120, 20)
    for y, s in ((0.044, "V"), (0.0, "0"), (-0.044, "R")):
        g.at(*to(-0.024, y), 20).text(s, 0, -0.003, 0.0080)
    m = k.part("lever_reverser", f.stand(u, v, 0.0, 20))
    pv = f.stand(u, v, 0.0, 20)
    o, x, y, z = f(u, v), *[np.array(pv.col[i][:3]) for i in range(3)]
    q = lambda a, b, c: o + x * a + y * b + z * c
    m.lathe([(0.020, 0.003), (0.019, 0.010), (0.012, 0.014), (0, 0.014)], "sw_black", o, z, 16, 40)
    m.tube([q(0, 0, 0.010), q(0, 0, 0.030), q(0, 0.012, 0.045), q(0, 0.030, 0.050), q(0, 0.046, 0.044)], [0.0070, 0.0070, 0.0085, 0.0105, 0.0085], "sw_black", 10)
    # Speed for the automatic drive: a flat knob to turn [4]
    u, v = 0.305, 11.645
    g.disc(u, v, 0.034, (0.035, 0.036, 0.038))
    k.slab(k.base, f, circle(u, v, 0.034, 24), 0, 0.003, "soft")
    for i in range(6):
        a = math.radians(220 - 52 * i)
        g.stroke([(u + 0.0265 * math.cos(a), v + 0.0265 * math.sin(a)), (u + 0.0315 * math.cos(a), v + 0.0315 * math.sin(a))], 0.0012)
    m = k.part("knob_afb", f.stand(u, v))
    m.lathe([(0.025, 0.003), (0.0245, 0.014), (0.0215, 0.018), (0.010, 0.020), (0, 0.020)], "sw_black", f(u, v), f.out, 24, 35)
    block(m, lambda a, b, h: f(u + a, v + b, h), (-0.0010, 0.006, 0.0190), (0.0010, 0.022, 0.0199), "sw_white")
    # Traction [4]
    u, v = 0.405, 11.525
    lever(k, f, u, v, "lever_power", 0.085, "ball", 0.036, 0.074)
    g.stroke([(u - 0.026, v - 0.045), (u - 0.026, v + 0.050), (u - 0.033, v + 0.050)], 0.0009, closed=True)
    g.text("0", u - 0.029, v - 0.060, 0.0075)
    # Below the lamps: sand and parking brake, train protection, horn
    to = plate(k, f, 0.500, 11.790, 0.105, 0.050, 8)
    toggle(k, f, *to(-0.030, 0), "switch_sand", "ball", 8)
    paddle(k, f, *to(0.018, 0), "switch_parking", 8)
    g.at(*to(0.040, 0.012), 8).text("P", 0, -0.003, 0.0090)
    to = plate(k, f, 0.665, 11.768, 0.170, 0.050, -9)
    for i, (name, shape, colour) in enumerate((("switch_pzb_order", "bar", "black"), ("switch_pzb_free", "bar", "black"), ("switch_pzb_watchful", "bar", "black"))):
        toggle(k, f, *to(-0.062 + 0.036 * i, 0.006), name, shape, -9, colour)
        signal(g.at(*to(-0.062 + 0.036 * i, -0.0175), -9, 0.62))
    paddle(k, f, *to(0.060, 0), "switch_horn", -9)
    to = plate(k, f, 0.865, 11.690, 0.140, 0.050, -32)
    for i, name in enumerate(("switch_wipers", "switch_instruments", "switch_light")):
        toggle(k, f, *to(-0.045 + 0.045 * i, 0.006), name, "bar", -32)
        g.at(*to(-0.045 + 0.045 * i, -0.0175), -32).text("WIL"[i], 0, -0.003, 0.0070)
    # Two levers on the right: electric brake and the brake of the train [4]
    for u, v, name, top in ((0.980, 11.485, "lever_brake", "ball"), (1.075, 11.455, "lever_electric", "ball")):
        lever(k, f, u, v, name, 0.115, top, 0.044, 0.088)
    u, v = 0.980, 11.485
    for i, s in enumerate((">5", "0", "1", "2", "3", "4", "5", "6", "!")):
        y = v + 0.070 - 0.0175 * i
        g.stroke([(u - 0.026, y), (u - 0.020, y)], 0.0008)
        g.text(s, u - 0.029, y - 0.0026, 0.0070, align=1)
    u, v = 1.075, 11.455
    g.stroke([(u + 0.021, v + 0.055), (u + 0.021, v - 0.055), (u + 0.030, v - 0.055)], 0.0009, closed=True)
    g.text("E", u + 0.033, v + 0.048, 0.0085, align=0)
    # Lock and key
    u, v = 1.205, 11.40
    m = k.part("lock_key", f.stand(u, v))
    m.lathe([(0.0165, 0), (0.0155, 0.004), (0.0110, 0.0045), (0.0110, 0.006), (0.0, 0.006)], "sw_steel", f(u, v), f.out, 18, 30)
    b = lambda a, c, h: f(u + a, v + c, h)
    block(m, b, (-0.0011, -0.0065, 0.0055), (0.0011, 0.0065, 0.0064), "sw_dark")
    m = k.part("switch_key", f.stand(u, v))
    block(m, b, (-0.0009, -0.0045, 0.006), (0.0009, 0.0045, 0.020), "sw_steel")
    for p, q in (((-0.0022, -0.0115, 0.019), (0.0022, 0.0115, 0.034)), ((-0.0022, -0.0085, 0.034), (0.0022, 0.0085, 0.0385))):
        block(m, b, p, q, "sw_soft")
    # A cup holder without a cup, and papers on the other table
    k.base.lathe([(0.030, 0.0005), (0.030, 0.0025), (0.024, 0.003), (0.024, 0.0008), (0, 0.0008)], "sw_soft", f(1.25, 11.30), f.out, 20, 40)


def papers(m):
    """The folder with the papers on the table at the left [4]."""
    o, a = np.array([-0.78, 11.72]), math.radians(4)
    c, s = math.cos(a), math.sin(a)
    f = lambda x, y, h: P(*(o + (x * c - y * s, x * s + y * c)), DESK + h)
    for x0, x1, h in ((-0.215, 0.215, 0.004), (-0.205, 0.205, 0.022)):
        d = 0.150 if h < 0.01 else 0.140
        block(m, f, (x0, -d, 0.0 if h < 0.01 else 0.004), (x1, d, h), "sw_grey" if h < 0.01 else "sw_white")
    for x in (-0.12, -0.04, 0.04, 0.12):
        m.tube([f(x, 0.150, 0.012), f(x, 0.145, 0.034), f(x, 0.120, 0.034), f(x, 0.112, 0.020)], 0.0025, "sw_steel", 6)


def body(k, f, top):
    """What is below, beside and behind the panels."""
    m = k.base
    z1 = PANEL_TOP + 0.020
    foot, head = np.array(FEET), np.array(top)
    # The cover: level, with an edge along the panels, up to the windscreen
    lip = [tuple(h + 0.016 * unit(a - h)) for a, h in zip(foot, head)]
    line = lip + [(1.345, 11.52)]
    # Along the windscreen, but only as far as it is behind the panels
    window = [(u, front_v(u, z1) - 0.004) for u in np.linspace(1.10, -0.40, 11)]
    corner = [(1.345, 11.66)]
    cover = line + corner + window + [(-0.455, 11.56)]
    level(m, cover, z1, "hood")
    level(m, cover, PANEL_TOP - 0.006, "kick", False)
    c = ccw(cover)
    upright(m, c, PANEL_TOP - 0.006, z1, "hood", True)
    for a, b in zip(window, window[1:]):
        up_quad(m, [P(*a, PANEL_TOP), P(*b, PANEL_TOP), P(*b, DESK), P(*a, DESK)], "kick", (0, -1, 0))
    # The end at the left
    a, b, c2, d = P(*FEET[0], DESK), P(*top[0], PANEL_TOP), P(-0.445, 11.555, PANEL_TOP), P(-0.44, 11.50, DESK)
    up_quad(m, [a, b, c2, d], "navy", (0.6, 0.8, 0))
    e, g = P(-0.44, 12.02, DESK), P(-0.445, 12.02, PANEL_TOP)
    up_quad(m, [d, c2, g, e], "navy", (1, 0, 0))
    # On the right a slope runs from the cover down to the desk [4]
    A = [P(*FEET[-1], DESK), P(1.345, 11.12, DESK)]
    B = [P(*lip[-1], PANEL_TOP), P(1.345, 11.52, PANEL_TOP)]
    n = 6
    rows = np.array([[A[0] + (A[1] - A[0]) * t + (B[0] + (B[1] - B[0]) * t - A[0] - (A[1] - A[0]) * t) * s for s in (0, 0.5, 1)] for t in np.linspace(0, 1, n)])
    m.grid(rows, "desk", flip=np.cross(rows[1][0] - rows[0][0], rows[0][1] - rows[0][0]) @ V(0.3, 1, 0.6) < 0)
    # Direct brake: a stick with a ball on a round foot, and the reading lamp on its bent neck [4]
    s = Frame((0, 0, z1), (-1, 0, 0), (0, -1, 0))
    u, v = 1.265, 11.590
    m.lathe([(0.033, 0), (0.033, 0.006), (0.026, 0.012), (0, 0.012)], "sw_steel", s(u, v), s.out, 20, 40)
    p = k.part("lever_direct", s.stand(u, v))
    p.lathe([(0.015, 0.010), (0.012, 0.022), (0.006, 0.028)], "sw_black", s(u, v), s.out, 14, 30)
    p.cyl(s(u, v, 0.02), s(u, v, 0.105), 0.0052, "sw_steel", 10, caps=False)
    ball(p, s(u, v, 0.115), 0.0175, s.out, "sw_black", 14)
    m.lathe([(0.030, 0), (0.030, 0.008), (0.012, 0.014), (0.010, 0.03)], "sw_black", s(1.165, 11.690), s.out, 16, 40)
    neck = spline([s(1.165, 11.690, 0.02), s(1.160, 11.700, 0.09), s(1.08, 11.73, 0.150), s(0.96, 11.78, 0.150), s(0.86, 11.83, 0.115)])
    m.tube([neck(t) for t in np.linspace(0, 1, 17)], 0.0060, "sw_black", 8)
    a, b = neck(0.97), neck(1.0)
    m.cyl(a, b + unit(b - a) * 0.045, 0.0105, "sw_black", 12)
    # The house of the third headlamp in the windscreen, with a small grey box of switches [4]
    y = -front_v(0, 2.50)
    m.prism([(-0.215, PANEL_TOP), (0.215, PANEL_TOP), (0.145, 2.615), (-0.145, 2.615)], "kick", (0, y - 0.02, 0), (1, 0, 0), (0, 0, 1), 0.07)
    b = Frame((0.02, y + 0.075, z1), (-1, 0, 0), (0, 0.12, 1))
    block(m, b, (-0.085, 0.0, -0.05), (0.085, 0.115, 0.0), "sw_silver")
    for i in range(3):
        block(m, b, (-0.050 + 0.036 * i, 0.055, 0.0), (-0.024 + 0.036 * i, 0.085, 0.0025), "sw_black")
        block(m, b, (-0.046 + 0.036 * i, 0.070, 0.0025), (-0.028 + 0.036 * i, 0.083, 0.0060), "sw_soft")
    papers(m)


def under(k):
    """The cabinet left of the knees with its switches and the telephone, the place for the feet, and the wall below the other table [4]."""
    m = k.base
    low = DESK - 0.131
    foot = [(-0.300, 12.10), (-0.300, 11.275), (0.235, 11.250), (0.300, 11.40), (0.300, 12.10)]
    upright(m, foot, CAB_FLOOR, low, "navy")
    a, b = P(*foot[1], CAB_FLOOR + 0.08), P(*foot[2], CAB_FLOOR + 0.08)
    f = Frame(a, b - a, (0, 0, 1), k.sheet.region(2810, 460, 0, 0, 0.536, 0.52))
    g = f.view
    outline = rect(0.030, 0.03, 0.505, 0.505, 0.004, 1)
    g.fill(outline, (0.115, 0.150, 0.205))
    k.slab(m, f, outline, 0, 0.004, "bezel")
    screws(f, outline, 0.012, 0.3)
    g.box(0.225, 0.470, 0.110, 0.022, (0.62, 0.60, 0.52))
    g.box(0.225, 0.470, 0.080, 0.004, (0.35, 0.10, 0.08))
    # Seven switches to turn
    for i, (u, v) in enumerate(((0.115, 0.285), (0.195, 0.290), (0.275, 0.295), (0.115, 0.205), (0.195, 0.210), (0.275, 0.215), (0.275, 0.135))):
        o = rect(u - 0.026, v - 0.026, u + 0.026, v + 0.026, 0.003, 1)
        g.fill(o, (0.62, 0.63, 0.64))
        for t in (45, 135):
            c, s = 0.0205 * math.cos(math.radians(t)), 0.0205 * math.sin(math.radians(t))
            g.text("0" if t > 90 else "I", u + c, v + s - 0.003, 0.0070, (0.08, 0.08, 0.08))
        k.slab(m, f, o, 0.004, 0.007, "silver")
        p = k.part(f"switch_cabinet_{i + 1}", f.stand(u, v, 0.007))
        p.lathe([(0.0155, 0), (0.0145, 0.010), (0, 0.010)], "sw_black", f(u, v, 0.007), f.out, 16, 30)
        block(p, lambda x, y, h, u=u, v=v: f(u + x, v + y, 0.007 + h), (-0.0035, -0.0150, 0.010), (0.0035, 0.0150, 0.022), "sw_black")
        block(p, lambda x, y, h, u=u, v=v: f(u + x, v + y, 0.007 + h), (-0.0009, 0.0030, 0.0221), (0.0009, 0.0145, 0.0224), "sw_white")
    block(m, f, (0.165, 0.345, 0.004), (0.215, 0.395, 0.012), "sw_black")
    block(m, f, (0.180, 0.355, 0.012), (0.200, 0.385, 0.018), "sw_dark")
    button(k, f, 0.275, 0.372, "button_buzzer", "white", r=0.0125)
    # The telephone in its hollow
    g.box(0.410, 0.250, 0.120, 0.420, (0.012, 0.012, 0.014))
    block(m, f, (0.350, 0.040, 0.004), (0.358, 0.460, 0.020), "sw_grey")
    block(m, f, (0.462, 0.040, 0.004), (0.470, 0.460, 0.020), "sw_grey")
    m.tube([f(0.410, 0.405, 0.020), f(0.410, 0.375, 0.036), f(0.410, 0.300, 0.042), f(0.410, 0.225, 0.036), f(0.410, 0.195, 0.020)], [0.022, 0.021, 0.016, 0.021, 0.022], "sw_black", 10)
    coil = spline([f(0.410, 0.185, 0.020), f(0.420, 0.10, 0.030), f(0.400, 0.05, 0.030), f(0.385, 0.11, 0.020)])
    turns, path = 20, []
    for i in range(turns * 6 + 1):
        t = i / (turns * 6)
        c, d = coil(t), unit(coil(min(t + 0.01, 1)) - coil(max(t - 0.01, 0)))
        x = unit(np.cross(d, V(1, 0.2, 0.1)))
        w = 2 * math.pi * i / 6
        path.append(c + (x * math.cos(w) + np.cross(d, x) * math.sin(w)) * 0.0070)
    m.tube(path, 0.0021, "sw_black", 4, caps=False)
    # The place for the feet: a slope of grooved metal with the pedal in its middle
    u0, u1, v0, v1, z0, z1 = 0.302, 1.085, 11.52, 11.98, CAB_FLOOR + 0.05, CAB_FLOOR + 0.30
    up_quad(m, [P(u0, v0, z0), P(u1, v0, z0), P(u1, v1, z1), P(u0, v1, z1)], "tread", (0, 0, 1))
    up_quad(m, [P(u0, v0, CAB_FLOOR), P(u1, v0, CAB_FLOOR), P(u1, v0, z0), P(u0, v0, z0)], "navy", (0, 1, 0))
    m.tube([P(u0, v0, z0), P(u1, v0, z0)], 0.009, "sw_steel", 8)
    up_quad(m, [P(u0, v1, z1), P(u1, v1, z1), P(u1, v1, low), P(u0, v1, low)], "navy", (0, 1, 0))
    s = Frame(P(u0, v0, z0), (-1, 0, 0), (0, v0 - v1, z1 - z0))
    c, d = 0.315, 0.235
    o, i = rect(c - 0.165, d - 0.080, c + 0.165, d + 0.080), rect(c - 0.140, d - 0.055, c + 0.140, d + 0.055)
    flat(m, s, o, 0.006, "sw_steel", [i])
    band(m, s, o, [(0, 0), (0, 0.006)], "sw_steel")
    flat(m, s, i, 0.0008, "sw_dark")
    p = k.part("pedal_sifa", s.stand(c, d + 0.045, 0.004))
    block(p, lambda x, y, h: s(c + x, d + y, h), (-0.130, -0.045, 0.006), (0.130, 0.045, 0.030), "sw_steel")
    # At the right the wing of the desk stands on a narrow box; the heating is in it
    upright(m, [(1.085, 12.0), (1.085, 11.16), (1.345, 11.16)], CAB_FLOOR, low, "navy")
    r = Frame(P(1.10, 11.159, CAB_FLOOR + 0.03), (-1, 0, 0), (0, 0, 1))
    block(m, r, (0.0, 0.0, 0.0), (0.23, 0.19, 0.05), "sw_silver")
    for i in range(6):
        block(m, r, (0.02, 0.030 + 0.012 * i, 0.05), (0.13, 0.035 + 0.012 * i, 0.0505), "sw_dark")
    # Below the table at the left
    upright(m, [(-1.345, 11.78), (-0.300, 11.78)], CAB_FLOOR, low, "navy")
    level(m, [(-1.345, 11.47), (-0.44, 11.44), (-0.22, 11.17), (0.17, 11.15), (0.33, 11.36), (0.90, 11.31), (1.12, 11.07), (1.345, 11.04), (1.345, 12.0), (-1.345, 12.0)], low - 0.001, "kick", False)


# ---- The room

def inner(s, phi):
    return around(s, phi) - around_normal(s, phi) * 0.06


def lining(k):
    m = k.base
    out = Mesh()
    s0 = s_of(DESK - 0.10)
    # A little larger than the glass, behind its black edge
    screen = fine(on_front([(x * 0.957, z + (0.035 if z < 2.5 else -0.042)) for x, z in SCREEN]), 2)
    ss = [float(q) for q in np.linspace(s0, S_TOP, 13)]
    m.surface(off(-0.06), [(FACE, s) for s in ss] + [(x, S_TOP) for x in np.linspace(FACE, -FACE, 13)[1:-1]] + [(-FACE, s) for s in ss[::-1]], "lining", holes=[screen], step=(0.2, 0.2), flip=True)
    # Dark rubber next to the glass
    m.rim(off(-0.012), screen, "kick", 0.030)
    m.rim(off(-0.042), screen, "lining", 0.018)
    corner = []
    for s in ss:
        w, n = row(s)[5], row(s)[4]
        p0 = math.asin((FACE / w) ** (n / 2))
        corner.append(p0 + (math.pi / 2 - p0) * np.linspace(0, 1, 7) ** 1.25)
    y_rear, z_top = CAB_WALL, 3.06
    window = rounded(CAB_WINDOW, 0.03, 2)
    for g in (-1, 1):
        G = np.array([[inner(s, g * p) for p in line] for s, line in zip(ss, corner)])
        m.grid(G, "lining", flip=np.cross(G[1][0] - G[0][0], G[0][1] - G[0][0]) @ V(0, 1, 0) < 0)
        # The flat wall, with the window
        wall = lambda y, z: V(g * CAB_IN, y, z)
        edge = [(float(r[-1][1]), float(r[-1][2])) for r in G]
        line = [(y_rear, CAB_FLOOR), (edge[0][0], CAB_FLOOR)] + edge + [(y_rear, z_top)]
        flat(m, lambda a, b, h: wall(a, b) - V(g * h, 0, 0), line, 0.0, "lining", [window])
        c = ccw(window)
        mid = np.mean(c, 0)
        for a, b in zip(c, c[1:] + c[:1]):
            q = [wall(*a), wall(*b), wall(*b) + V(g * 0.052, 0, 0), wall(*a) + V(g * 0.052, 0, 0)]
            up_quad(m, q, "lining", wall(*mid) - (wall(*a) + wall(*b)) / 2)
        # A dark frame around it, and the joints of the lining
        band(m, lambda a, b, h: wall(a, b) - V(g * h, 0, 0), inset(window, -0.030), [(0, 0), (0, 0.008), (0.004, 0.011), (0.026, 0.011), (0.030, 0.0)], "kick")
        out.extend(Mesh())
    # The header between windscreen and ceiling with a hollow for papers and small displays, and its sides
    ceil = lambda x: CAB_CEILING if abs(x) < 0.80 else CAB_CEILING - (abs(x) - 0.80) * (CAB_CEILING - z_top) / (CAB_IN - 0.80)
    head = lambda x, t: off(-0.06)(x, S_TOP) * (1 - t) + V(x, HEADER, ceil(x)) * t
    hollow = rect(-0.60, 0.14, 0.66, 0.46)
    m.surface(head, [(-FACE, 0)] + [(x, 0) for x in np.linspace(-FACE, FACE, 13)[1:-1]] + [(FACE, 0), (FACE, 1), (0.80, 1), (-0.80, 1), (-FACE, 1)], "lining", holes=[hollow], step=(0.2, 0.5), flip=True)
    m.rim(head, hollow, "lining", -0.07, inward=False)
    n = unit(np.cross(head(0.1, 0.5) - head(0, 0.5), head(0, 0.6) - head(0, 0.5)))
    flat(m, lambda x, t, h: head(x, t) + (n if n[1] < 0 else -n) * (0.07 - h), hollow, 0.0, "lining")
    for x, mat in ((-0.27, "sw_soft"), (-0.42, "sw_soft"), (0.05, "sw_black")):
        w = 0.055 if mat == "sw_soft" else 0.035
        flat(m, lambda a, t, h: head(a, t) + (n if n[1] < 0 else -n) * (0.045 - h), rect(x - w, 0.17, x + w, 0.42), 0.0, mat)
    # Joints: on both sides of the hollow, and in the walls
    inwards = n if n[1] > 0 else -n
    for x in (-0.72, 0.78):
        up_quad(m, [head(x - 0.0015, 0.0) + inwards * 0.0008, head(x + 0.0015, 0.0) + inwards * 0.0008, head(x + 0.0015, 1.0) + inwards * 0.0008, head(x - 0.0015, 1.0) + inwards * 0.0008], "sw_dark", inwards)
    for g in (-1, 1):
        for y, z0, z1 in ((-10.02, CAB_FLOOR, 3.05), (-11.05, CAB_FLOOR, 2.36)):
            x = g * (CAB_IN - 0.0008)
            up_quad(m, [V(x, y - 0.0015, z0), V(x, y + 0.0015, z0), V(x, y + 0.0015, z1), V(x, y - 0.0015, z1)], "sw_dark", (-g, 0, 0))
    for g in (-1, 1):
        A = [inner(S_TOP, g * p) for p in corner[-1]]
        B = [V(g * x, HEADER, ceil(x)) for x in np.linspace(FACE, CAB_IN, 7)]
        G = np.array([A, B])
        m.grid(G, "lining", flip=np.cross(G[1][0] - G[0][0], G[0][3] - G[0][0]) @ V(0, 0.5, -1) < 0)
        # The wall goes on behind the edge of the front, up to the header
        up_quad(m, [A[-1], B[-1], V(g * CAB_IN, y_rear, z_top), V(g * CAB_IN, HEADER, 3.0)], "lining", (-g, 0, 0))
    xs = [-CAB_IN, -0.80, 0.80, CAB_IN]
    for a, b in zip(xs, xs[1:]):
        up_quad(m, [V(a, HEADER, ceil(a)), V(b, HEADER, ceil(b)), V(b, y_rear, ceil(b)), V(a, y_rear, ceil(a))], "lining", (0, 0, -1))
    # Joints in the ceiling, and the lamp
    for x in (-0.80, 0.80):
        m.box((x - 0.002, HEADER, CAB_CEILING - 0.0012), (x + 0.002, y_rear, CAB_CEILING), "sw_dark", skip="+z")
    m.box((-0.62, -10.35, CAB_CEILING - 0.022), (0.62, -10.20, CAB_CEILING), "sw_silver", 0.006, skip="+z")
    m.box((-0.58, -10.33, CAB_CEILING - 0.0235), (0.58, -10.22, CAB_CEILING - 0.0221), "sw_white", skip="+z")
    # Floor
    m.add([V(-CAB_IN, y_rear, CAB_FLOOR), V(-CAB_IN, -12.05, CAB_FLOOR), V(CAB_IN, -12.05, CAB_FLOOR), V(CAB_IN, y_rear, CAB_FLOOR)], "floor")


def rear(k):
    """Cupboards in both corners and the glass door between them [4]. Returns the panes."""
    m, glass = k.base, Mesh()
    w, top = CAB_DOOR
    y = CAB_WALL - 0.02
    # Above the door
    up_quad(m, [V(-w, y, top), V(w, y, top), V(w, y, CAB_CEILING), V(-w, y, CAB_CEILING)], "lining", (0, -1, 0))
    for g in (-1, 1):
        x0, front = g * (w + 0.04), y - 0.42
        up_quad(m, [V(x0, front, CAB_FLOOR), V(g * CAB_IN, front, CAB_FLOOR), V(g * CAB_IN, front, 3.05), V(x0, front, CAB_CEILING)], "lining", (0, -1, 0))
        up_quad(m, [V(x0, front, CAB_FLOOR), V(x0, y, CAB_FLOOR), V(x0, y, CAB_CEILING), V(x0, front, CAB_CEILING)], "lining", (-g, 0, 0))
        up_quad(m, [V(x0, y, CAB_FLOOR), V(g * w, y, CAB_FLOOR), V(g * w, y, CAB_CEILING), V(x0, y, CAB_CEILING)], "lining", (0, -1, 0))
        # Doors of the cupboard with their locks
        f = Frame(V(x0, front, CAB_FLOOR), (g, 0, 0), (0, 0, 1)) if g < 0 else Frame(V(CAB_IN, front, CAB_FLOOR), (-1, 0, 0), (0, 0, 1))
        wide = CAB_IN - w - 0.04
        for z0, z1 in ((0.06, 0.92), (0.94, 1.56)):
            leaf(m, f, rect(0.02, z0, wide - 0.02, z1, 0.006, 2), 0.008, "lining", 0.003)
            for z in (z0 + 0.12, z1 - 0.12):
                m.lathe([(0.013, 0.008), (0.012, 0.011), (0, 0.011)], "sw_steel", f(0.055 if g < 0 else wide - 0.055, z), f.out, 14)
    # The panel with the fuses, on the side of the cupboard behind the driver, towards the middle [4]
    f = Frame(V(-(w + 0.04), y - 0.40, 2.42), (0, 1, 0), (0, 0, 1), k.sheet.region(3010, 1340, 0, 0, 0.38, 0.40))
    g = f.view
    outline = rect(0.02, 0.01, 0.36, 0.39, 0.004, 1)
    g.fill(outline, (0.52, 0.53, 0.54))
    k.slab(m, f, outline, 0, 0.004, "silver")
    for r in range(2):
        v = 0.300 - 0.115 * r
        g.box(0.19, v, 0.300, 0.075, (0.06, 0.06, 0.065))
        for i in range(12):
            u = 0.0585 + 0.0239 * i
            g.box(u, v, 0.0215, 0.066, (0.80, 0.80, 0.77))
            g.box(u, v - 0.022, 0.014, 0.006, (0.30, 0.30, 0.30))
            block(m, f, (u - 0.0045, v - 0.004, 0.004), (u + 0.0045, v + 0.016, 0.014), "sw_black")
    for i, (u, name) in enumerate(((0.08, "switch_lzb"), (0.16, "switch_pzb"), (0.24, "switch_sifa"), (0.32, "switch_battery"))):
        g.text(("LZB", "PZB", "SIFA", "BATT")[i], u, 0.092, 0.0095, (0.06, 0.06, 0.06))
        toggle(k, f, u, 0.055, name, "knob")
    # Two leaves of glass that slide apart, in frames of metal
    a, b, z0, z1, t = CAB_WALL - 0.030, CAB_WALL + 0.030, CAB_FLOOR + 0.004, top, 0.024
    for x0, x1, yy in ((-w, 0.02, a), (-0.02, w, b)):
        for p, q in (((x0, z0), (x0 + 0.045, z1)), ((x1 - 0.045, z0), (x1, z1)), ((x0 + 0.045, z0), (x1 - 0.045, z0 + 0.06)), ((x0 + 0.045, z1 - 0.05), (x1 - 0.045, z1))):
            m.box((p[0], yy - t / 2, p[1]), (q[0], yy + t / 2, q[1]), "sw_silver", 0.0)
        r = [V(x0 + 0.045, yy, z0 + 0.06), V(x1 - 0.045, yy, z0 + 0.06), V(x1 - 0.045, yy, z1 - 0.05), V(x0 + 0.045, yy, z1 - 0.05)]
        glass.add([p - V(0, 0.002, 0) for p in r], "clear")
        glass.add([p + V(0, 0.002, 0) for p in r][::-1], "clear")
    m.box((w - 0.075, a - 0.045, CAB_FLOOR + 0.93), (w - 0.020, a + 0.012, CAB_FLOOR + 1.16), "sw_silver", 0.010)
    m.box((-w, CAB_WALL - 0.05, CAB_FLOOR - 0.004), (w, CAB_WALL + 0.05, CAB_FLOOR + 0.004), "sw_steel")
    return glass


def pillar_panel(k):
    """On the lining between windscreen and side window: light, and a lever [4]."""
    s, phi = s_of(2.72, 1.2), -math.radians(63)
    n, o = -around_normal(s, phi), inner(s, phi)
    up = inner(s_of(2.90, 1.2), phi) - o
    up = up - n * (up @ n)
    right = np.cross(up, n)
    f = Frame(o + n * 0.010, right, up, k.sheet.region(2810, 1340, -0.055, -0.145, 0.11, 0.29))
    block(k.base, f, (-0.058, -0.150, -0.05), (0.058, 0.150, -0.0005), "sw_grey")
    outline = rect(-0.050, -0.140, 0.050, 0.140, 0.004, 1)
    f.view.fill(outline, (0.20, 0.25, 0.33))
    k.slab(k.base, f, outline, 0, 0.003, "bezel")
    for v, h in ((0.085, 0.085), (0.002, 0.060), (-0.075, 0.075)):
        f.view.box(0, v, 0.080, h, (0.03, 0.03, 0.032))
    toggle(k, f, -0.018, 0.095, "switch_pillar_light", "knob")
    button(k, f, 0.020, 0.075, "button_pillar_test", "white", r=0.0105)
    toggle(k, f, 0.0, 0.002, "switch_pillar_heat", "knob")
    toggle(k, f, -0.008, -0.075, "switch_pillar_horn", "ball", -60)


def seat(m, x, y, turn=0.0):
    """On a sprung foot, with a high back whose head stands on two bent rods [4]."""
    s = Mesh()
    up = lambda a, b, h: V(a, b, h)
    leaf(s, up, rect(-0.17, -0.17, 0.17, 0.17, 0.01, 2), 0.012, "sw_black", 0.003)
    for a in (-0.135, 0.135):
        for b in (-0.135, 0.135):
            bolt(s, lambda u, v, h=0.0: V(u, v, 0.012 + h), a, b, 0.012)
    s.box((-0.055, -0.075, 0.012), (0.055, 0.075, 0.20), "sw_black", 0.008)
    # The scissors that carry the seat
    for a in (-0.13, 0.13):
        for d in (-1, 1):
            s.tube([(a, -0.16 * d, 0.185), (a, 0.16 * d, 0.300)], 0.012, "sw_soft", 6)
    s.box((-0.17, -0.19, 0.165), (0.17, 0.19, 0.195), "sw_black", 0.006)
    s.box((-0.205, -0.215, 0.295), (0.205, 0.205, 0.330), "sw_black", 0.012)
    for a, b in ((-1, -0.10), (1, 0.02)):
        s.tube([(a * 0.19, b, 0.31), (a * 0.25, b, 0.31), (a * 0.265, b - 0.02, 0.305), (a * 0.265, b - 0.10, 0.295)], 0.007, "sw_black", 8)
        ball(s, V(a * 0.265, b - 0.11, 0.294), 0.014, V(0, 0, 1), "sw_black", 8)
    cushion = rounded([(-0.255, -0.27), (0.255, -0.27), (0.245, 0.22), (-0.245, 0.22)], [0.10, 0.10, 0.05, 0.05], 5)
    dish = lambda a, b, h: V(a, b, 0.330 + h + (0.020 * smooth(0.08, 0.22, abs(a)) - 0.012 * smooth(-0.15, -0.27, b)) * smooth(0.05, 0.12, h))
    pillow(s, dish, cushion, soft(0.120))
    lean = unit(V(0, 0.17, 1))
    side = np.cross(V(1, 0, 0), lean)
    o = V(0, 0.285, 0.41)
    back = lambda a, b, h: o + V(1, 0, 0) * a + lean * b + side * (h + (0.022 * smooth(0.09, 0.21, abs(a)) + 0.014 * smooth(0.30, 0.05, b)) * smooth(0.05, 0.10, h))
    spine = rounded([(-0.225, 0.0), (0.225, 0.0), (0.255, 0.34), (0.215, 0.545), (-0.215, 0.545), (-0.255, 0.34)], [0.06, 0.06, 0.12, 0.10, 0.10, 0.12], 5)
    pillow(s, back, spine, soft(0.110))
    shell = lambda a, b, h: o + V(1, 0, 0) * a + lean * b - side * h
    pillow(s, shell, inset(spine, 0.006), [(1.0, -0.03), (1.0, 0.012), (0.97, 0.032), (0.88, 0.045), (0.4, 0.050)], "sw_black")
    head = rounded(rect(-0.155, 0.0, 0.155, 0.205), 0.075, 6)
    top = o + lean * 0.655 + side * 0.020
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b + side * h, head, soft(0.060, 0.72), "sw_soft")
    pillow(s, lambda a, b, h: top + V(1, 0, 0) * a + lean * b - side * h, head, [(0.90, 0.0), (0.99, 0.008), (0.98, 0.030), (0.90, 0.050), (0.4, 0.056)], "sw_soft")
    for a in (-0.085, 0.085):
        s.tube([o + V(a * 1.25, 0, 0) + lean * 0.46 - side * 0.055, o + V(a * 1.2, 0, 0) + lean * 0.55 - side * 0.058, o + V(a, 0, 0) + lean * 0.62 - side * 0.045, o + V(a, 0, 0) + lean * 0.72 + side * 0.0], 0.0075, "sw_steel", 8, caps=False)
    for a in (-1, 1):
        arm = rounded(rect(-0.036, -0.17, 0.036, 0.16), 0.026, 4)
        pillow(s, lambda p, q, h, a=a: V(a * 0.300 + p, 0.035 + q, 0.600 + h), arm, [(0.90, 0.0), (0.99, 0.006), (1.0, 0.030), (0.97, 0.048), (0.88, 0.058), (0.5, 0.061)], "sw_soft")
        flat(s, lambda p, q, h, a=a: V(a * 0.300 + p, 0.035 + q, 0.600 - h), inset(arm, 0.003), 0.0, "sw_black")
        s.tube([(a * 0.230, 0.31, 0.56), (a * 0.285, 0.28, 0.57), (a * 0.300, 0.22, 0.585), (a * 0.300, 0.15, 0.600)], 0.014, "sw_black", 8)
    m.extend(s, Matrix.Translation((x, y, CAB_FLOOR)) @ Matrix.Rotation(math.radians(turn), 4, "Z"))


def build():
    """What stands still, the parts as (name, shape, place), the picture of the panels, its flat faces, and the glass."""
    k = Kit()
    frames, top = panels(k)
    for draw, f in zip((left_panel, display_panel, main_panel, pressure_panel), frames):
        draw(k, f)
    f = desk_top(k)
    controls(k, f)
    body(k, f, top)
    under(k)
    lining(k)
    glass = rear(k)
    pillar_panel(k)
    seat(k.base, EYE[0], EYE[1] + 0.12, 4)
    seat(k.base, 0.78, EYE[1] + 0.10, -8)
    base, parts = k.finish()
    return base, parts, k.sheet, k.flat, glass
